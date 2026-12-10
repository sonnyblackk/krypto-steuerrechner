# Fehlerbehebung

Die Fehlermeldungen der Börsen stehen im Terminal-Fenster und in der Abschlussmeldung. Such hier nach dem Code oder dem Text.

## Anmeldung und Berechtigungen

| Meldung | Ursache | Lösung |
|---|---|---|
| `requires "password" credential` | Die Passphrase ist leer angekommen | Passphrase erneut eingeben. Zur Kontrolle vorher sichtbar in TextEdit tippen, kopieren, mit Cmd + V einfügen. |
| `40012` | Passphrase falsch | Es ist die Passphrase des API-Schlüssels, nicht das Login-Passwort. Vergessen: neuen Schlüssel anlegen. |
| `40009` (Signatur) | Secret falsch oder unvollständig kopiert | Secret neu kopieren. Ist es nicht mehr sichtbar: neuen Schlüssel anlegen. |
| `40006`, `40037` | Key unbekannt oder gelöscht | Key prüfen |
| `40018` | IP-Adresse nicht erlaubt | Der Schlüssel ist an eine andere IP gebunden. IP-Bindung entfernen oder neuen Schlüssel ohne Bindung anlegen. |
| `40014 … need UTA trade read` | Dem Schlüssel fehlt „Unified trading account trading“ | Neuen Schlüssel mit dieser Berechtigung (Read-only) anlegen. Oder du hast versehentlich den Tax-Schlüssel als normalen Schlüssel eingegeben. |
| `40014 … need UTA manage read` | Dem Schlüssel fehlt „Unified trading account management“ | wie oben |
| `40085 … Unified Account mode` | Dein Bitget-Konto ist ein Unified Account | Ab Version 2026-12-10d wird das automatisch erkannt. Erscheint die Meldung trotzdem, läuft eine alte Version: Versionszeile prüfen. |
| „x von 3 Teilen fehlen“ | Ein Teil (Spot, Futures oder Wallet) hatte keine Leserechte | Im Terminal steht, welcher Teil. Berechtigung ergänzen. |

## Zeitgrenzen der Börsen

| Meldung | Ursache | Lösung |
|---|---|---|
| `25200 … time range illegal` | Bitget gibt im Unified Account nur 90 Tage über den normalen Schlüssel heraus | Das Programm begrenzt Spot automatisch auf 90 Tage. Für 12 Monate den [Tax-Schlüssel](01-api-schluessel.md#zusätzlich-tax-schlüssel-für-12-monate-historie) nutzen. Alles davor per CSV-Export von der Webseite. |
| „Fehler 25200 insgesamt 21-mal“ bei Futures | gleiche Grenze bei der Positionshistorie | wie oben |
| Spot-Datei hat 0 Zeilen, obwohl du gehandelt hast | Trades liegen vor der Zeitgrenze der API | Tax-Schlüssel oder Webexport |
| Futures-Datei hat 0 Zeilen | Im Zeitraum wurde keine Position **geschlossen**. Offene Positionen erscheinen erst nach dem Schließen. | kein Fehler |

## Steuer-Schnittstelle (Bitget Tax-Schlüssel)

| Meldung | Ursache | Lösung |
|---|---|---|
| „Tax-Schlüssel abgelehnt, nutze die 90-Tage-Daten“ | Key, Secret oder Passphrase des Tax-Schlüssels falsch | neu eingeben oder neuen Tax-Schlüssel anlegen |
| Viele Einträge in `Bitget_sonstige_Buchungen.csv` | Buchungen, die keinem Trade zugeordnet werden konnten, etwa Airdrops, Belohnungen, Kleinbetrags-Umwandlungen | Im Rechner in Schritt 3 unter „Einnahmen“ erfassen, falls steuerlich relevant |
| Futures-Summe passt nicht zum PnL in der Bitget-App | Die Zuordnung der Buchungstypen ist ohne echte Konten nicht vollständig geprüft | Als Issue melden, mit der Liste der Buchungstypen aus `Bitget_Steuer_Rohdaten.csv`, Spalte `type` (ohne Beträge reicht) |

## Bestand stimmt nicht

| Situation | Ursache | Lösung |
|---|---|---|
| Kleine Reste genau in Höhe der Netzwerkgebühren | Auszahlungen ohne Gebühr erfasst (Export vor Version 2026-12-10h) | Mit aktueller Version neu exportieren |
| Sehr hoher Gewinn, Coins mit auffällig niedrigen Anschaffungskosten | Coins gingen an die eigene Wallet und kamen später zurück, die Rückkehr zählte mit 0 € | Ab dieser Version automatisch erkannt, wenn exakt derselbe Betrag binnen 120 Tagen zurückkommt. Sonst unter „Einzahlungen ohne Herkunft“ die Kosten eintragen. |
| Reste in Höhe eines Kaufs kurz vor einer Auszahlung | Dateien in verschiedenen Zeitzonen gemischt | Bei Webexporten „Zeitzone der Datei“ einstellen, siehe [Rechner bedienen](04-rechner-bedienen.md) |

## Programm und Installation

| Meldung | Lösung |
|---|---|
| „Apple konnte nicht überprüfen …“ | [Mac: erster Start](02-mac-erster-start.md) |
| `ccxt fehlt` oder `NotSupported … ccxt-Version ist zu alt` | `python3 -m pip install --user --upgrade ccxt` |
| „Verbindung fehlgeschlagen“ | Internetverbindung prüfen, Börse eventuell in Wartung. Später erneut versuchen. |
| „Unerwarteter Fehler“ | Terminal-Ausgabe als Issue melden. **Schlüssel vorher entfernen.** |

## Fehler melden

Ein Issue hilft nur mit diesen Angaben:

1. Versionszeile (`Krypto-Export Version …`) und die Zeile mit der ccxt-Version
2. Börse und Kontoart (bei Bitget: Unified oder klassisch)
3. Die komplette Terminal-Ausgabe

**Niemals Key, Secret oder Passphrase posten.** Das Programm gibt sie nie aus. Wenn sie in deinem Text stehen, hast du sie selbst hineinkopiert.
