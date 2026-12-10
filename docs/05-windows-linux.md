# API-Export unter Windows, Linux und Android

Der API-Export ist das Python-Programm `krypto_api_export.py`. Für Windows und Linux gibt es Starter, die alles Nötige erledigen. Auf dem Mac nimmst du `Krypto-Export.command` ([Mac: erster Start](02-mac-erster-start.md)).

## Windows

1. **Python 3.9 oder neuer** von python.org installieren. Im ersten Fenster des Installers unten **„Add python.exe to PATH“** anhaken.
2. `Krypto-Export-Windows.zip` aus den Releases herunterladen und **entpacken** (Rechtsklick → „Alle extrahieren“). Direkt aus der ZIP heraus starten funktioniert nicht.
3. `Krypto-Export-Windows.bat` doppelklicken.
4. Beim ersten Mal meldet Windows „Der Computer wurde durch Windows geschützt“ oder zeigt eine Sicherheitswarnung „Herausgeber konnte nicht verifiziert werden“. Das kommt bei jeder Datei aus dem Internet ohne kostenpflichtige Signatur. Auf **„Weitere Informationen“** → **„Trotzdem ausführen“** klicken bzw. auf **„Ausführen“**. Wer sichergehen will, prüft vorher die Prüfsumme ([Sicherheit](../SICHERHEIT.md)) und öffnet die .bat-Datei mit dem Editor: Sie sucht Python, installiert ccxt und startet `krypto_api_export.py --assistent`.
5. Beim ersten Start wird die Bibliothek ccxt installiert (etwa eine Minute).
6. Börse wählen (Nummer eingeben), API-Key, Secret und gegebenenfalls Passphrase einfügen. Secret und Passphrase bleiben beim Tippen und Einfügen unsichtbar, das ist Absicht. Einfügen geht mit Rechtsklick oder Strg + V.
7. Startdatum bestätigen. Am Ende öffnet sich der Ordner `Downloads\Krypto-Export-<Börse>-<Datum>`. Die CSV-Dateien darin in den Rechner ziehen, **nicht** den Unterordner „Zur Kontrolle“.

## Linux

1. Python 3.9 oder neuer ist meist schon da. Auf Debian, Ubuntu und Mint zusätzlich `sudo apt install python3-venv`.
2. `Krypto-Export-Linux.zip` herunterladen und entpacken.
3. Im Terminal in den Ordner wechseln und `bash Krypto-Export-Linux.sh` eingeben. Ein Doppelklick geht nur, wenn dein Dateimanager Skripte ausführen darf; das Skript öffnet dann selbst ein Terminalfenster.
4. Der Starter legt beim ersten Mal eine eigene Python-Umgebung unter `~/.local/share/krypto-export/` an und installiert dort ccxt. Am System-Python wird nichts geändert.
5. Weiter wie bei Windows ab Schritt 6. Die Dateien landen im Download-Ordner.

## Android (Termux), für Bastler

Nicht getestet. Auf Android läuft das Programm in der App **Termux** (aus F-Droid, nicht die veraltete Version aus dem Play Store):

```
pkg install python python-cryptography
termux-setup-storage
bash Krypto-Export-Linux.sh
```

Falls die Installation von ccxt hängt oder scheitert, fehlen Bauwerkzeuge (`pkg install clang rust`). Die CSV-Dateien landen nach `termux-setup-storage` im normalen Download-Ordner des Handys.

Für iPhone und iPad gibt es keinen Weg. Dort und für alle, denen das zu technisch ist, bleibt der **Datenexport der Börse**: ZIP herunterladen und in den Rechner ziehen, der erkennt Bitget, OKX und BingX selbst.

## Kommandozeile (alle Systeme)

Statt des Starters lässt sich das Programm auch direkt aufrufen. Vorher einmal `python -m pip install --upgrade ccxt` (Mac und Linux: `python3`).

| Befehl | Was passiert |
|---|---|
| `python krypto_api_export.py --assistent` | Geführte Abfrage wie beim Starter, CSV in den Download-Ordner |
| `python krypto_api_export.py` | Rechner öffnet sich im Browser unter `http://127.0.0.1:8765` mit dem Feld „Direkt per API laden“ (dafür muss `index.html` im selben Ordner liegen; ohne Bitget-Tax-Schlüssel) |
| `python krypto_api_export.py --exchange bybit --since 2025-01-01` | CSV in den aktuellen Ordner |
| `python krypto_api_export.py --exchange bitget --since 2025-01-01 --tax` | zusätzlich Bitget-Tax-Schlüssel (12 Monate statt 90 Tage) |
| `python krypto_api_export.py --exchange binance --since 2025-01-01 --symbols PEPE/USDT,SOL/USDC` | Binance mit zusätzlichen Handelspaaren |

Mögliche Börsen: `bybit`, `okx`, `bitget`, als Beta `binance`, `kraken`, `kucoin`, `gate`.

| Option | Bedeutung |
|---|---|
| `--until 2026-12-31` | Ende des Zeitraums, Standard heute |
| `--out ordner` | Zielordner für die CSV-Dateien |
| `--symbols MON/USDT,BTC/USDT` | Paare vorgeben, falls die Ermittlung aus dem Guthaben nicht reicht |

Statt der Abfrage können die Schlüssel als Umgebungsvariablen übergeben werden: `API_KEY`, `API_SECRET`, `API_PASSWORD`, für Bitget-Tax `TAX_KEY`, `TAX_SECRET`, `TAX_PASSWORD`. Die Sprache des Assistenten folgt dem System; erzwingen mit `KRYPTO_LANG=de` oder `KRYPTO_LANG=en`.

## Probleme

Siehe [Fehlerbehebung](03-fehlerbehebung.md). Unter Windows heißt `python3` in den dortigen Befehlen einfach `python`.

| Meldung | Lösung |
|---|---|
| „Python 3.9 oder neuer fehlt“ obwohl installiert | Python neu installieren und „Add python.exe to PATH“ anhaken, oder den Starter nach der Installation neu öffnen |
| Linux: „Die Installation von ccxt ist fehlgeschlagen“ | `sudo apt install python3-venv`, dann erneut starten |
| Fenster schließt sich sofort (Windows) | ZIP vorher entpacken; `.bat` und `krypto_api_export.py` müssen im selben Ordner liegen |
