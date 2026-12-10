# Sicherheit

## Was die Programme tun und was nicht

| | Rechner (`index.html`) | Export (`krypto_api_export.py` und die Starter `Krypto-Export.command`, `Krypto-Export-Windows.bat`, `Krypto-Export-Linux.sh`) |
|---|---|---|
| Verbindet sich mit | niemandem | nur mit der Börse, die du auswählst |
| Speichert Schlüssel | nein | nein, sie leben nur während des Abrufs im Arbeitsspeicher |
| Sendet Daten an Dritte | nein | nein |
| Schreibt Dateien | nein | CSV-Dateien in den gewählten Ordner |
| Speichert im Browser | Einstellungen und deine Eingaben (Anfangsbestände, Einnahmen, Transfers, Anschaffungskosten für Einzahlungen), **Name und Steuernummer für die Berichte, Stichtag und Zeitraum**, sowie ausgeschlossene Zeilen mit ihrem Zeileninhalt. Auf einem fremden oder geteilten Computer nach dem Drucken „Zurücksetzen“ klicken oder die Felder leeren. Die importierten Dateien selbst nicht. Löschen mit „Zurücksetzen“ oder über die Browserdaten. | nichts |

Der Code ist vollständig in diesem Repository und kann mit jedem Texteditor gelesen werden.

Der Rechner verbietet sich per Content-Security-Policy selbst jede Verbindung nach außen. Erlaubt ist nur die eigene Adresse, die der lokale API-Modus braucht. Nachprüfen: Entwicklertools des Browsers öffnen (F12), Reiter „Netzwerk“, dann Dateien importieren. Es erscheint keine Anfrage an fremde Server.

Die Starter installieren die Bibliothek ccxt in einer festen, getesteten Version (4.5.97) und nicht automatisch die neueste. So kommt kein ungeprüftes Update ins Spiel, während API-Schlüssel eingegeben werden.

## Echte Datei erkennen

In Krypto-Gruppen kursieren immer wieder manipulierte „Steuertools“, die API-Schlüssel abgreifen. Deshalb:

1. **Nur von der Release-Seite dieses Repositorys herunterladen.** Keine Dateien aus Chats öffnen, auch wenn sie gleich heißen.
2. **Prüfsumme vergleichen.** Auf der Release-Seite steht die SHA-256-Prüfsumme jeder Datei. So prüfst du deine Kopie:
   - Mac: `shasum -a 256 Krypto-Export-Mac.zip`
   - Linux: `sha256sum Krypto-Export-Linux.zip`
   - Windows (PowerShell): `Get-FileHash Krypto-Export-Windows.zip`

   Stimmt die angezeigte Zahl nicht exakt mit der Release-Seite überein, die Datei löschen.
3. **Nur Leseschlüssel verwenden.** Selbst eine manipulierte Version kann mit einem Leseschlüssel kein Geld bewegen.

## Wenn ein Schlüssel offengelegt wurde

Hast du Secret oder Passphrase versehentlich irgendwo gepostet: den Schlüssel bei der Börse **sofort löschen** und einen neuen anlegen. Das dauert eine Minute.

## Sicherheitslücke melden

Bitte nicht öffentlich als Issue, sondern über „Security → Report a vulnerability“ in diesem Repository.
