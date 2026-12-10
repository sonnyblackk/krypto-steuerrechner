# Mac: Krypto-Export zum ersten Mal starten

`Krypto-Export-Mac.zip` entpacken. Im Ordner liegen `Krypto-Export.command`, `krypto_api_export.py` und `LIESMICH.txt`. Die beiden Programmdateien müssen im selben Ordner bleiben: `Krypto-Export.command` zeigt nur die Eingabefenster, die Arbeit macht `krypto_api_export.py`. Dieselbe Datei nutzen auch die Starter für Windows und Linux.

## Die Warnung „Apple konnte nicht überprüfen …“

Beim ersten Öffnen zeigt macOS:

> „Apple konnte nicht überprüfen, ob ‚Krypto-Export.command‘ frei von Schadsoftware ist …“

Das bedeutet nur, dass die Datei nicht von einem bei Apple bezahlt registrierten Entwickler signiert ist. Apple hat **nichts gefunden**, sondern schlicht nicht geprüft. Den Inhalt kannst du vorher selbst lesen: Rechtsklick → Öffnen mit → TextEdit.

Seit macOS 15 (Sequoia) reicht „Rechtsklick → Öffnen“ **nicht mehr**. Es gibt zwei Wege:

### Weg A: Systemeinstellungen (empfohlen)

1. Die Warnung mit **Fertig** schließen.
2. **Systemeinstellungen** → **Datenschutz & Sicherheit** öffnen.
3. Ganz nach unten scrollen. Dort steht ein Hinweis zu „Krypto-Export.command“.
4. **Dennoch öffnen** klicken und mit dem Mac-Passwort bestätigen.
5. Die Datei startet. Ab jetzt reicht ein Doppelklick.

### Weg B: Terminal

1. Terminal öffnen (Cmd + Leertaste, „Terminal“ eingeben).
2. `bash ` tippen, mit einem Leerzeichen danach.
3. `Krypto-Export.command` aus dem Finder in das Terminal-Fenster ziehen. Der Pfad wird eingefügt.
4. Enter drücken.

---

## Ablauf nach dem Start

1. Im Terminal erscheint oben die Versionszeile, zum Beispiel `Krypto-Export Version 2026-12-10l`. Vergleiche sie mit der neuesten Version auf der Release-Seite.
2. Beim allerersten Start wird die Bibliothek **ccxt** installiert, wenn nötig in eine eigene Umgebung unter `~/Library/Application Support/Krypto-Export/` (so klappt es auch mit Python aus Homebrew). Das dauert etwa eine Minute.
3. Eingabefenster erscheinen nacheinander: Börse, Key, Secret, bei OKX, Bitget und KuCoin die Passphrase, bei Bitget optional der Tax-Schlüssel, dann das Startdatum.
4. Danach öffnet sich der Ordner `Downloads/Krypto-Export-Börse-Datum` mit den CSV-Dateien.

**Einfügen in die Felder:** Cmd + V funktioniert auch in den verdeckten Feldern für Secret und Passphrase. Ein leeres Feld lässt das Programm nicht zu.

**Startdatum:** So früh wählen, dass auch die Käufe deiner heutigen Bestände dabei sind. Sonst fehlen Anschaffungskosten.

---

## Häufige Stolpersteine auf dem Mac

| Situation | Lösung |
|---|---|
| Es läuft noch eine alte Version | Beim Entpacken legt macOS neue Dateien als „Krypto-Export 2.command“ ab, wenn die alte noch da ist. Alte Dateien und ZIPs löschen, neu entpacken, Versionszeile prüfen. |
| „Python 3 fehlt“ | macOS bietet die Installation der Entwicklerwerkzeuge an. Alternativ Python von python.org installieren. |
| „Die Installation von ccxt ist fehlgeschlagen“ | Im Terminal ausführen: `python3 -m pip install --user --upgrade ccxt` |
| Datei lässt sich nicht ausführen („keine Berechtigung“) | Im Terminal: `chmod +x ` und die Datei ins Fenster ziehen, Enter. Oder Weg B oben nutzen. |
| Terminal-Fenster bleibt nach dem Ende offen | Normal. Die Ausgabe dort brauchst du für die Fehlersuche. Danach einfach schließen. |
