#!/usr/bin/env bash
# Krypto-Export für Linux (auch Android mit Termux): startet den geführten Assistenten von krypto_api_export.py.
# Lädt Spot-Trades, Futures-Ergebnisse und Ein-/Auszahlungen über die Börsen-API und speichert sie als CSV
# im Download-Ordner. Nur API-Schlüssel mit Leserechten verwenden. Gespeichert wird nichts.
# Start: Doppelklick (falls der Dateimanager Skripte ausführt) oder im Terminal:  bash Krypto-Export-Linux.sh

SELF="$(readlink -f "$0" 2>/dev/null || echo "$0")"
HERE="$(cd "$(dirname "$SELF")" && pwd)"
case "${LC_ALL:-${LC_MESSAGES:-$LANG}}" in de*) DE=1;; *) DE=0;; esac
say() { if [ "$DE" = 1 ]; then echo "$1"; else echo "$2"; fi; }
pause() { echo; read -r -p "$(say 'Enter drücken zum Schließen ...' 'Press Enter to close ...')" _ || true; }

# Doppelklick ohne Terminal: in einem Terminalfenster neu starten
if [ ! -t 0 ] && [ -z "$KRYPTO_IN_TERM" ]; then
  export KRYPTO_IN_TERM=1
  for t in x-terminal-emulator gnome-terminal konsole xfce4-terminal mate-terminal tilix alacritty xterm; do
    command -v "$t" >/dev/null 2>&1 || continue
    case "$t" in
      gnome-terminal|mate-terminal|tilix) exec "$t" -- bash "$SELF";;
      xfce4-terminal) exec "$t" -x bash "$SELF";;
      *) exec "$t" -e bash "$SELF";;
    esac
  done
  command -v notify-send >/dev/null 2>&1 && notify-send "Krypto-Export" "$(say "Bitte im Terminal starten: bash $SELF" "Please run in a terminal: bash $SELF")"
  exit 1
fi

SCRIPT="$HERE/krypto_api_export.py"
[ -f "$SCRIPT" ] || SCRIPT="$HERE/../krypto_api_export.py"
if [ ! -f "$SCRIPT" ]; then
  say "krypto_api_export.py fehlt. Lege dieses Skript in denselben Ordner." "krypto_api_export.py not found. Put this script in the same folder."
  pause; exit 1
fi

PY="$(command -v python3 || command -v python)"
if [ -z "$PY" ] || ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
  say "Python 3.9 oder neuer fehlt. Installieren, z. B.:" "Python 3.9 or newer is missing. Install it, e.g.:"
  echo "  Debian/Ubuntu/Mint: sudo apt install python3 python3-venv"
  echo "  Fedora:             sudo dnf install python3"
  echo "  Arch:               sudo pacman -S python"
  echo "  Android (Termux):   pkg install python"
  pause; exit 1
fi

CCXT_VER=4.5.97   # getestete Version, bewusst fest (keine ungeprüften Updates, während API-Schlüssel im Spiel sind)
CHK='import ccxt; ccxt.bitget().privateUtaGetV3TradeFills'
VENV="${XDG_DATA_HOME:-$HOME/.local/share}/krypto-export/venv"
RUN=""
if "$PY" -c "$CHK" 2>/dev/null; then
  RUN="$PY"
elif [ -x "$VENV/bin/python" ] && "$VENV/bin/python" -c "$CHK" 2>/dev/null; then
  RUN="$VENV/bin/python"
else
  say "Installiere bzw. aktualisiere ccxt (einmalig, etwa eine Minute) ..." "Installing or updating ccxt (one time, about a minute) ..."
  # eigene Umgebung, damit nichts am System-Python geändert wird
  # Termux: Systempakete (python-cryptography) in der Umgebung sichtbar machen, sonst muss cryptography kompiliert werden
  VOPT=""; [ -n "$TERMUX_VERSION" ] && VOPT="--system-site-packages"
  if { [ -x "$VENV/bin/python" ] || "$PY" -m venv $VOPT "$VENV" >/dev/null 2>&1; } \
     && "$VENV/bin/python" -m pip install --quiet --disable-pip-version-check "ccxt==$CCXT_VER" \
     && "$VENV/bin/python" -c "$CHK" 2>/dev/null; then
    RUN="$VENV/bin/python"
  else
    rm -rf "$VENV"
    "$PY" -m pip install --user --quiet --disable-pip-version-check "ccxt==$CCXT_VER" 2>/dev/null \
      && "$PY" -c "$CHK" 2>/dev/null && RUN="$PY"
  fi
fi
if [ -z "$RUN" ]; then
  say "Die Installation von ccxt ist fehlgeschlagen." "Installing ccxt failed."
  say "Debian/Ubuntu: sudo apt install python3-venv  und dann dieses Skript erneut starten." \
      "Debian/Ubuntu: sudo apt install python3-venv  and then start this script again."
  pause; exit 1
fi

"$RUN" "$SCRIPT" --assistent
pause
