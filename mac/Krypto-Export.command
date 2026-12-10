#!/bin/bash
# Krypto-Export für macOS: lädt Spot-Trades, Futures-Ergebnisse und Ein-/Auszahlungen über die Börsen-API
# und speichert sie als CSV im Download-Ordner. Die Dialoge kommen von hier, die Arbeit macht
# krypto_api_export.py, das im selben Ordner liegen muss. Nur Schlüssel mit Leserechten verwenden.
# Gespeichert wird nichts.

HERE="$(cd "$(dirname "$0")" && pwd)"
SCRIPT="$HERE/krypto_api_export.py"
[ -f "$SCRIPT" ] || SCRIPT="$HERE/../krypto_api_export.py"
T="Krypto-Export"
case "${LANG:-$(defaults read -g AppleLocale 2>/dev/null)}" in de*) DE=1;; *) DE=0;; esac
L() { if [ "$DE" = 1 ]; then printf '%s' "$1"; else printf '%s' "$2"; fi; }
CANCEL=$(L "Abbrechen" "Cancel"); NEXT=$(L "Weiter" "Next")
ask() { osascript -e "text returned of (display dialog \"$1\" default answer \"$2\" $3 with title \"$T\" buttons {\"$CANCEL\",\"$NEXT\"} default button \"$NEXT\" cancel button \"$CANCEL\")" 2>/dev/null; }
msg() { osascript -e "display dialog \"$1\" with title \"$T\" buttons {\"OK\"} default button \"OK\" $2" >/dev/null 2>&1; }
# fragt so lange nach, bis etwas eingegeben wurde
need() { local v=""; while [ -z "$(echo "$v" | tr -d '[:space:]')" ]; do v=$(ask "$1" "" "$2") || return 1; [ -z "$(echo "$v" | tr -d '[:space:]')" ] && msg "$(L 'Das Feld war leer. Bitte erneut eingeben (Cmd+V zum Einfügen).' 'The field was empty. Please enter it again (Cmd+V to paste).')" "with icon caution"; done; printf '%s' "$v"; }

if [ ! -f "$SCRIPT" ]; then
  msg "$(L 'krypto_api_export.py fehlt. Bitte die ganze ZIP-Datei entpacken und Krypto-Export.command im entpackten Ordner starten.' 'krypto_api_export.py is missing. Please unzip the whole ZIP file and start Krypto-Export.command in the unzipped folder.')" "with icon stop"; exit 1
fi
PY=$(command -v python3)
if [ -z "$PY" ] || ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
  msg "$(L 'Python 3.9 oder neuer fehlt. Installiere es von python.org und starte dann diese Datei erneut.' 'Python 3.9 or newer is missing. Install it from python.org and start this file again.')" "with icon stop"; exit 1
fi

# ccxt: vorhandenes Python, sonst eigene Umgebung (Homebrew-Python verbietet pip install --user, PEP 668)
CCXT_VER=4.5.97   # getestete Version, bewusst fest (keine ungeprüften Updates, während API-Schlüssel im Spiel sind)
CHK='import ccxt; ccxt.bitget().privateUtaGetV3TradeFills'
VENV="$HOME/Library/Application Support/Krypto-Export/venv"
RUN=""
if "$PY" -c "$CHK" 2>/dev/null; then RUN="$PY"
elif [ -x "$VENV/bin/python" ] && "$VENV/bin/python" -c "$CHK" 2>/dev/null; then RUN="$VENV/bin/python"
else
  echo "$(L 'Installiere bzw. aktualisiere ccxt (einmalig, etwa eine Minute) ...' 'Installing or updating ccxt (one time, about a minute) ...')"
  if { [ -x "$VENV/bin/python" ] || "$PY" -m venv "$VENV" >/dev/null 2>&1; } \
     && "$VENV/bin/python" -m pip install --quiet --disable-pip-version-check "ccxt==$CCXT_VER" \
     && "$VENV/bin/python" -c "$CHK" 2>/dev/null; then
    RUN="$VENV/bin/python"
  else
    rm -rf "$VENV"
    "$PY" -m pip install --user --quiet --disable-pip-version-check "ccxt==$CCXT_VER" 2>/dev/null && "$PY" -c "$CHK" 2>/dev/null && RUN="$PY"
  fi
fi
if [ -z "$RUN" ]; then msg "$(L 'Die Installation von ccxt ist fehlgeschlagen. Details im Terminal-Fenster.' 'Installing ccxt failed. Details in the Terminal window.')" "with icon stop"; exit 1; fi
echo "Krypto-Export Version $("$RUN" "$SCRIPT" --version)"
echo "ccxt $("$RUN" -c 'import ccxt; print(ccxt.__version__)' 2>/dev/null), Python $("$RUN" -c 'import platform; print(platform.python_version())')"

EX=$(osascript -e "choose from list {\"Bybit\",\"OKX\",\"Bitget\",\"Binance (Beta)\",\"Kraken (Beta)\",\"KuCoin (Beta)\",\"Gate (Beta)\"} with prompt \"$(L 'Von welcher Börse laden?' 'Which exchange?')\" with title \"$T\" default items {\"Bybit\"}" 2>/dev/null)
[ -z "$EX" ] || [ "$EX" = "false" ] && exit 0
EX="${EX% (Beta)}"
KEY=$(need "$(L "API-Key von $EX (nur Leserechte):" "API key for $EX (read-only):")" "") || exit 0
SEC=$(need "API-Secret:" "with hidden answer") || exit 0
PW=""
case "$EX" in OKX|Bitget|KuCoin) PW=$(need "$(L "API-Passphrase von $EX:\n\nDas ist das Passwort, das du beim Anlegen des API-Schlüssels selbst festgelegt hast. Nicht dein Login-Passwort." "API passphrase for $EX:\n\nThe password you set when creating the API key. Not your login password.")" "with hidden answer") || exit 0;; esac
Y=$(date +%Y)
TK=""; TS=""; TP=""
if [ "$EX" = "Bitget" ]; then
  ONLY=$(L "Nur 90 Tage" "Only 90 days"); WITH=$(L "Mit Tax-Schlüssel" "With tax key")
  B=$(osascript -e "button returned of (display dialog \"$(L 'Bitget gibt über den normalen Schlüssel nur 90 Tage Trades heraus.\n\nMit einem Tax-API-Schlüssel (Typ TAX, angelegt unter bitget.com/taxes-api) kommen 12 Monate. Dafür brauchst du Key, Secret und Passphrase dieses Schlüssels.' 'With a normal key Bitget only returns 90 days of trades.\n\nA tax API key (type TAX, created at bitget.com/taxes-api) gives 12 months. You need key, secret and passphrase of that key.')\" with title \"$T\" buttons {\"$ONLY\",\"$WITH\"} default button \"$WITH\")" 2>/dev/null)
  if [ "$B" = "$WITH" ]; then
    TK=$(need "$(L 'Tax-API-Key (Typ TAX):' 'Tax API key (type TAX):')" "") || exit 0
    TS=$(need "Tax-API-Secret:" "with hidden answer") || exit 0
    TP=$(need "Tax-API-Passphrase:" "with hidden answer") || exit 0
  fi
fi
SYM=""
if [ "$EX" = "Binance" ]; then SYM=$(ask "$(L 'Binance gibt Trades nur je Handelspaar heraus. Paare aus Guthaben und Ein-/Auszahlungen werden automatisch geprüft.\n\nZusätzliche Paare (optional, z. B. PEPE/USDT,SOL/USDC):' 'Binance returns trades per trading pair only. Pairs from balances and deposits/withdrawals are checked automatically.\n\nMore pairs (optional, e.g. PEPE/USDT,SOL/USDC):')" "") || exit 0; fi
while true; do
  SINCE=$(ask "$(L 'Ab welchem Datum laden? (JJJJ-MM-TT)\n\nSo früh wählen, dass auch die Käufe deiner heutigen Bestände dabei sind.' 'Load from which date? (YYYY-MM-DD)\n\nEarly enough to include the purchases of your current holdings.')" "$((Y-1))-01-01") || exit 0
  "$RUN" -c 'import datetime,sys; sys.exit(0 if datetime.date.fromisoformat(sys.argv[1]) <= datetime.date.today() else 1)' "$SINCE" 2>/dev/null && break
  msg "$(L 'Bitte ein gültiges Datum als JJJJ-MM-TT eingeben, nicht in der Zukunft, z. B. 2025-01-01.' 'Please enter a valid date as YYYY-MM-DD, not in the future, e.g. 2025-01-01.')" "with icon caution"
done

OUT="$HOME/Downloads/Krypto-Export-$EX-$(date +%Y-%m-%d)"
EXID=$(echo "$EX" | tr '[:upper:]' '[:lower:]')
echo "$(L "Lade Daten von $EX seit $SINCE. Bei langen Zeiträumen dauert das einige Minuten ..." "Loading data from $EX since $SINCE. Long periods take a few minutes ...")"
RES=$(SYMBOLS="$SYM" TAX_KEY="$TK" TAX_SECRET="$TS" TAX_PASSWORD="$TP" EXID="$EXID" API_KEY="$KEY" API_SECRET="$SEC" API_PASSWORD="$PW" SINCE="$SINCE" OUTDIR="$OUT" "$RUN" "$SCRIPT" --env | tee /dev/stderr)
KEY=""; SEC=""; PW=""; TK=""; TS=""; TP=""
case "$RES" in
  *AUTHFAIL*) M=$(echo "$RES" | grep AUTHFAIL | sed 's/^AUTHFAIL //' | tr -d '"\\')
              msg "$(L "$EX hat den Zugriff abgelehnt.\n\nMeldung der Börse:\n$M" "$EX rejected the access.\n\nMessage from the exchange:\n$M")" "with icon stop"; exit 1;;
  *NETFAIL*)  msg "$(L "Verbindung zu $EX fehlgeschlagen. Details im Terminal-Fenster." "Connection to $EX failed. Details in the Terminal window.")" "with icon stop"; exit 1;;
  *TOTAL*)    N=$(echo "$RES" | grep TOTAL | awk '{print $2}'); F=$(echo "$RES" | grep TOTAL | awk '{print $3}')
              W=""; echo "$RES" | grep -q TAXFAIL && W="\n\n$(L 'Die Steuer-Schnittstelle hat nicht funktioniert, Spot und Futures enthalten nur 90 Tage. Details im Terminal-Fenster.' 'The tax interface did not work, spot and futures only cover 90 days. Details in the Terminal window.')"
              PF=$(echo "$RES" | grep '^PARTFAIL' | awk '{print $2" ("$3")"}' | tr '\n' ' ')
              [ "$F" != "3" ] && W="$W\n\n$(L "Achtung: $((3-F)) von 3 Teilen fehlen: $PF. Details im Terminal-Fenster." "Warning: $((3-F)) of 3 parts are missing: $PF. Details in the Terminal window.")"
              echo "$RES" | grep -q '^INCOMPLETE' && W="$W\n\n$(L 'Achtung: Einige Zeitfenster wurden nicht vollständig geladen, die Dateien sind unvollständig. Später erneut versuchen. Details im Terminal-Fenster.' 'Warning: some time windows were not loaded completely, the files are incomplete. Try again later. Details in the Terminal window.')"
              open "$OUT"
              msg "$(L "Fertig: $N Zeilen gespeichert in\n$OUT$W\n\nZieh die CSV-Dateien jetzt in den Steuerrechner." "Done: $N rows saved in\n$OUT$W\n\nNow drag the CSV files into the tax calculator.")" "";;
  *)          msg "$(L 'Unerwarteter Fehler. Details im Terminal-Fenster.' 'Unexpected error. Details in the Terminal window.')" "with icon stop"; exit 1;;
esac
