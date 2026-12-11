# Krypto-Steuerrechner Österreich und Deutschland

**English:** [README in English](README.en.md). Der Rechner hat oben rechts einen Umschalter DE/EN.

Kostenloser, quelloffener Rechner für die Steuer auf Krypto-Gewinne. Er wertet die Exporte von **Bybit, OKX und Bitget** aus (Binance, Kraken, KuCoin und Gate als Beta über die API): Spot-Trades, Futures-Ergebnisse sowie Ein- und Auszahlungen. Alles läuft lokal auf deinem Gerät. Es gibt keinen Server, kein Konto und keine Datenweitergabe. Das Tool habe ich für mich gebaut. Wer für sich kocht, kann auch für mehr als einen decken.

> **Keine Steuerberatung.** Der Rechner ist eine Hilfe zur Vorbereitung. Prüfe die Ergebnisse und frag bei Unklarheiten eine Steuerberaterin oder einen Steuerberater. Nutzung auf eigene Verantwortung, ohne Gewähr. Details unter [Haftungsausschluss](#haftungsausschluss).

**Zum Rechner:** https://sonnyblackk.github.io/krypto-steuerrechner/

**Stand: Beta.** Geprüft an Testfällen, noch nicht breit mit echten Börsendaten. Ergebnisse bitte gegenprüfen, vor allem den Bestandsabgleich im Bericht. Nicht abgedeckt: DeFi, NFTs, Altbestand vor 1. März 2021 (Österreich).

---

## Was der Rechner kann

| Funktion | Österreich | Deutschland |
|---|---|---|
| Berechnungsmethode | gleitender Durchschnittspreis je Coin und Börse, wahlweise über alle Börsen gemeinsam | FIFO je Wallet |
| Krypto-Gewinne gegen Euro | 27,5 % Sondersteuersatz | § 23 EStG, steuerfrei nach 1 Jahr Haltedauer, Freigrenze 1.000 € |
| Tausch Krypto gegen Krypto | steuerneutral | steuerpflichtig, Haltefrist beginnt neu |
| Futures und Perpetuals | Tarif, Kennzahl 857, nicht mit Krypto-Verlusten verrechenbar | Termingeschäfte, 25 % plus Soli und ggf. Kirchensteuer |
| Staking und Belohnungen | Staking und Airdrops: Anschaffungskosten 0 €, Steuer erst beim Verkauf. Lending und Zinsen: laufende Einkünfte, 27,5 %, Kennzahl 172 | § 22 Nr. 3, Freigrenze 256 € |
| Ausfüllhilfe | E1kv Kennzahlen 174, 176, 857 | Anlage SO, Anlage KAP |

Außerdem:
- automatische Erkennung der Rohexporte von Bitget, OKX und BingX (Beta), auch als ZIP
- automatische Erkennung von Transfers zwischen Börsen und von Umwegen über die eigene Wallet
- Bestandsabgleich mit deinen echten Kontoständen
- Haltefrist-Tracker und Verkaufssimulator
- Steuerbericht und **Mittelherkunftsnachweis für die Bank** als PDF, in Deutschland zusätzlich ein **Bestandsnachweis zum Stichtag** mit allen offenen Anschaffungslosen
- eigener Modus nur für den Mittelherkunftsnachweis, ohne Steuereinstellungen: [sonnyblackk.github.io/krypto-steuerrechner/#mh](https://sonnyblackk.github.io/krypto-steuerrechner/#mh)
- Oberfläche, Berichte und CSV wahlweise auf Deutsch oder Englisch (Umschalter DE/EN)

---

## Schnellstart

### Weg 1: Datenexport der Börse hineinziehen (einfachster Weg)

1. Bei deiner Börse den Datenexport für das Steuerjahr anfordern. Im Rechner gibt es für **Bitget, OKX und Bybit** eine Schritt-für-Schritt-Anleitung (Buttons über dem Feld „Exporte der Börsen“).
2. Die heruntergeladene **ZIP-Datei unverändert** in den Rechner ziehen.
3. Fertig. Der Rechner erkennt Bitget- und OKX-Rohexporte selbst, rechnet Zeitzonen um, fasst Buchungszeilen zu Trades zusammen, rechnet Bonusguthaben bei Bitget-Futures heraus und überspringt Dateien, die nicht gebraucht werden. Danach den Bestandsabgleich ansehen.

Details: [Rechner bedienen](docs/04-rechner-bedienen.md)

### Weg 2: Automatisch über die Börsen-API (Mac)

1. [`Krypto-Export-Mac.zip`](../../releases/latest) herunterladen und entpacken.
2. Bei der Börse einen API-Schlüssel **nur mit Leserechten** anlegen: [Anleitung API-Schlüssel](docs/01-api-schluessel.md)
3. `Krypto-Export.command` öffnen. Beim ersten Mal blockiert macOS die Datei: [So öffnest du sie](docs/02-mac-erster-start.md)
4. Börse wählen, Schlüssel eingeben. Die CSV-Dateien landen im Download-Ordner.
5. Die CSV-Dateien in den Rechner ziehen.

### Weg 3: Automatisch über die Börsen-API (Windows, Linux)

1. **Windows:** [`Krypto-Export-Windows.zip`](../../releases/latest) herunterladen, entpacken, `Krypto-Export-Windows.bat` doppelklicken. Python 3.9+ muss installiert sein (python.org, „Add python.exe to PATH“ anhaken).
2. **Linux:** [`Krypto-Export-Linux.zip`](../../releases/latest) herunterladen, entpacken, im Terminal `bash Krypto-Export-Linux.sh`.
3. Der Starter installiert die Bibliothek ccxt selbst, fragt Börse, Schlüssel und Startdatum ab und speichert die CSV-Dateien im Download-Ordner.

Details, Kommandozeilen-Optionen und Android (Termux): [Anleitung Windows, Linux, Android](docs/05-windows-linux.md)

---

## Genauigkeit selbst prüfen

Im Ordner `referenzfall/` liegt ein erfundener Datensatz mit vorab von Hand berechnetem Ergebnis: Käufe, Verkäufe, Transfer zwischen Börsen, Tausch gegen USDT, Haltefrist, Futures. Hineinziehen und mit den Sollwerten vergleichen: [Referenzfall](docs/06-referenzfall.md). Der Rechner trifft alle Sollwerte auf den Cent.

---

## Wichtig zur Sicherheit

- **Nur Schlüssel mit Leserechten verwenden.** Handel und Auszahlung immer deaktiviert lassen. Ein Leseschlüssel kann im schlimmsten Fall deine Historie zeigen, aber kein Geld bewegen.
- **Secret und Passphrase nie weitergeben**, auch nicht in Gruppen oder an „Support“. Niemand aus diesem Projekt wird danach fragen.
- **Kein Kontakt per Direktnachricht.** Ich schreibe niemanden privat an und biete keinen Support per Direktnachricht, weder in Telegram noch anderswo. Wer sich als Entwickler ausgibt und Hilfe oder Schlüssel anbietet oder verlangt, ist ein Betrüger. Fehler bitte nur als [Issue](../../issues) melden.
- **Programm nur von dieser Seite laden.** Dateien, die in Chats weitergeleitet werden, können verändert sein. Prüfe die Prüfsumme: [Sicherheit](SICHERHEIT.md)
- Der Code ist offen. Du kannst `Krypto-Export.command`, `Krypto-Export-Windows.bat`, `Krypto-Export-Linux.sh` und `krypto_api_export.py` mit einem Texteditor öffnen und nachlesen, was sie tun: Sie sprechen nur mit der Börse, die du auswählst, und speichern CSV-Dateien in deinem Download-Ordner.

---

## Hilfe bei Problemen

| Problem | Anleitung |
|---|---|
| „Apple konnte nicht überprüfen, ob … frei von Schadsoftware ist“ | [Mac: erster Start](docs/02-mac-erster-start.md) |
| Fehlermeldung der Börse mit Code (40085, 40014, 25200 …) | [Fehlerbehebung](docs/03-fehlerbehebung.md) |
| Bitget liefert nur 90 Tage | [Fehlerbehebung: Zeitgrenzen](docs/03-fehlerbehebung.md#zeitgrenzen-der-börsen) |
| Bestände im Rechner stimmen nicht | [Rechner bedienen: Bestandsabgleich](docs/04-rechner-bedienen.md#bestandsabgleich) |

Fehler gefunden? Bitte als [Issue](../../issues) melden, mit der Ausgabe aus dem Terminal. **Schlüssel, Secret und Passphrase dabei immer entfernen.**

Support gibt es nicht. Das Projekt wird in der Freizeit gepflegt. Fragen zu deinem eigenen Steuerfall kann ich nicht beantworten, dafür ist eine Steuerberatung zuständig.

---

## Dateien in diesem Repository

| Datei | Zweck |
|---|---|
| `index.html` | der Rechner, läuft komplett im Browser, auch offline |
| `krypto_api_export.py` | das Programm für den API-Export, von allen Startern genutzt und auch direkt im Terminal aufrufbar |
| `mac/Krypto-Export.command` | Mac-Starter mit Eingabefenstern |
| `windows/Krypto-Export-Windows.bat` | Windows-Starter |
| `linux/Krypto-Export-Linux.sh` | Linux-Starter (auch Android mit Termux) |
| `README.en.md` | englische Kurzfassung |
| `docs/` | Anleitungen |
| `referenzfall/` | Testdatensatz mit bekanntem Ergebnis |

Verwendete Bibliothek: [ccxt](https://github.com/ccxt/ccxt) (MIT-Lizenz) für die Verbindung zu den Börsen.

## Unterstützen

Das Projekt ist kostenlos. Wer es freiwillig unterstützen möchte: [ko-fi.com/sonnyblackk](https://ko-fi.com/sonnyblackk) oder oben der Button **Sponsor**. Eine Spende ist ein Trinkgeld ohne Gegenleistung: Sie begründet keinen Anspruch auf Support, Beratung, Fehlerbehebung oder neue Funktionen.

## Haftungsausschluss

Der Krypto-Steuerrechner und das Programm Krypto-Export werden unentgeltlich und ohne Gewähr zur Verfügung gestellt.

- **Keine Steuerberatung.** Das Programm ist ein allgemeines Rechenwerkzeug. Es ersetzt keine Steuerberatung und berät nicht im Einzelfall. Auch Hinweise in Issues, Diskussionen oder Chatgruppen sind keine Beratung zu deinem Steuerfall.
- **Eigene Prüfung.** Ergebnisse, Ausfüllhilfe und Berichte vor dem Einreichen selbst prüfen oder von einer Steuerberatung prüfen lassen. Die Verantwortung für die Steuererklärung trägt, wer sie abgibt.
- **Vollständigkeit.** Das Ergebnis ist nur so gut wie die importierten Daten. Fehlende oder doppelte Exporte, falsche Kurse oder geänderte Rechtslage können zu falschen Werten führen. Was nicht abgebildet ist, steht in den Rechenregeln.
- **Haftung.** Eine Haftung besteht nur für Vorsatz und grobe Fahrlässigkeit, soweit gesetzlich zulässig.
- **Bekannte Fehler** werden im Repository veröffentlicht und, sobald möglich, behoben.

## Offenlegung und Datenschutz

Offenlegung gemäß § 25 Mediengesetz, Haftungsausschluss und Datenschutzerklärung: [Offenlegung & Datenschutz](https://sonnyblackk.github.io/krypto-steuerrechner/offenlegung.html)

## Lizenz

GPL-3.0, siehe [LICENSE](LICENSE). Du darfst das Programm nutzen, verändern und weitergeben. Wer eine veränderte Version weitergibt, muss deren Quellcode ebenfalls offenlegen. Es gibt keine Gewährleistung; zur Haftung siehe [Haftungsausschluss](#haftungsausschluss).
