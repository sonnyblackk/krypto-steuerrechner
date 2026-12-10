# Rechner bedienen

Der Rechner ist eine einzelne Webseite. Er läuft online über GitHub Pages oder offline: `index.html` herunterladen und doppelklicken. Deine Daten verlassen dabei nie den Browser.

Die Leiste unter dem Kopf springt direkt zu den Abschnitten (Import, Einstellungen, Manuelle Angaben, Bestände, Abgleich, Simulator, Vorgänge, Ausfüllhilfe, Berichte). Rechts steht immer das aktuelle Ergebnis.

## 1. Daten hineinziehen

Alle CSV- oder ZIP-Dateien gleichzeitig in das eine Feld „Exporte der Börsen“ ziehen oder über „Dateien auswählen“ öffnen. Der Rechner erkennt anhand von Dateiname und Inhalt:

| Dateiart | Erkennung |
|---|---|
| Spot-Trades | Standard |
| Futures-Ergebnisse | „pnl“, „futures“, „position“ im Namen oder in den Spalten |
| Ein- und Auszahlungen | „deposit“, „withdraw“, „einzahl“, „auszahl“ oder „dw“ im Namen, eine TxID-Spalte, oder Zeilen mit Deposit/Withdrawal ohne Preis-Spalte |

Bei jeder Datei kurz prüfen:
- Stimmt die **Art** (Spot, Futures, Ein-/Auszahlungen)?
- Stimmt die **Börse**?
- Sind die **Spalten** richtig zugeordnet (Datum, Paar, Richtung, Preis, Menge, Gebühr)? Die Zuordnung steht eingeklappt unter „Spalten prüfen · x von y zugeordnet“. Fehlt eine Pflichtspalte, ist der Bereich geöffnet und rot markiert.

Den Ordner `Zur Kontrolle (nicht importieren)` aus dem Mac-Export **nicht** hineinziehen.

## 2. Einstellungen

- **Land** und **Steuerjahr** stehen im Kopf der Seite
- „Erweiterte Annahmen“ und „EUR/USD-Kurse“ sind eingeklappt und öffnen sich per Klick
- **Bestände je Börse getrennt** (empfohlen, entspricht der Rechtslage in beiden Ländern)
- **Euro-Kurse**: Für Paare gegen USDT oder USDC braucht der Rechner den EUR/USD-Kurs. Die Monatsdurchschnitte 2024 bis 2026 sind vorausgefüllt (amtliche Umsatzsteuer-Umrechnungskurse des deutschen BMF, entsprechen den EZB-Monatsdurchschnitten). Reichen deine Daten weiter zurück, für diese Jahre Kurse eintragen, sonst rechnet der Rechner mit 1,10 und warnt. Für genauere Werte Tageskurse eintragen.
- Österreich: **Grenzsteuersatz** für Futures (Tarif)
- Deutschland: Steuersatz, Kirchensteuer, Sparer-Pauschbetrag, Verlustvorträge

## 3. Transfers zwischen Börsen

Hast du Coins von einer Börse zur anderen geschickt, braucht der Rechner die Ein- und Auszahlungen beider Börsen. Er verbindet dann automatisch:
- gleiche Coin
- Menge höchstens 0,5 % abweichend (Netzwerkgebühr) oder gleiche TxID
- Einzahlung bis 72 Stunden nach der Auszahlung

Falsch erkannte Transfers lassen sich einzeln verwerfen. Einzahlungen ohne Gegenstück (zum Beispiel von einer Wallet) erscheinen in einer eigenen Liste. Dort trägst du Anschaffungskosten und Kaufdatum ein. Transfers ohne Ein-/Auszahlungsdaten kannst du in Schritt 3 („Bestände, Einnahmen, Transfers“) auch von Hand erfassen.

## Bestandsabgleich

Der wichtigste Prüfschritt. Trag bei jedem Coin den echten Kontostand laut Börse ein. Weicht der Rechner ab, fehlen fast immer Daten:

| Rechner zeigt | Typische Ursache |
|---|---|
| weniger als die Börse | ältere Käufe fehlen, Einzahlung von außen fehlt, Belohnungen oder Airdrops fehlen |
| mehr als die Börse | Auszahlung fehlt, Gebühren in einer anderen Coin (zum Beispiel BGB oder BNB) nicht erfasst |
| negativer Bestand, Warnung „fehlende Anschaffungskosten“ | Verkauf ohne vorherigen Kauf im Datensatz |

## Ältere Daten ergänzen

Die APIs reichen nicht beliebig zurück (siehe [API-Schlüssel](01-api-schluessel.md#welche-daten-über-die-api-kommen)). Ältere Trades holst du als CSV von der Börsenwebseite, meist unter **Aufträge → Handelshistorie → Exportieren**.

### Bitget und OKX: Rohexporte direkt verwenden

Die Exporte beider Börsen kannst du **unverändert**, auch als ZIP, in den Rechner ziehen. Er erkennt das Format und meldet unter dem Upload-Feld, was er übernommen und was er übersprungen hat.

**Bitget** (Profil → Datenexport):

| Datei | Verwendung |
|---|---|
| `spot order details` | Spot-Trades, jede Teilausführung mit Gebühr |
| `Futures transactions` (USDT-M, USDC-M, Coin-M) | Futures-Ergebnis auf eigenem Geld je Tag und Kontrakt, Bonusguthaben („grants“) herausgerechnet |
| `withdrawal_records` | Ein- und Auszahlungen |
| `spot transactions` | nur die Euro-Ein- und Auszahlungen (für den Mittelherkunftsnachweis) |
| alles andere | übersprungen, zum Beispiel order history (dieselben Trades nochmals), position history (unvollständig), leere Earn-/Margin-Dateien |

Zeitzone: Bitget exportiert in der Zeitzone des Browsers. Der Rechner nimmt die aktuelle Zeitzone deines Browsers an. Bei Export in der Sommerzeit in der Dateikarte UTC+2 wählen.

**Unified Account:** Nach der Umstellung enthält der Bitget-Datenexport nur die Zeit davor. Die Zeit danach kommt über Krypto-Export (API, ideal mit Tax-Schlüssel). Beide zusammen hineinziehen. Ein- und Auszahlungen, die in beiden Quellen stehen, erkennt der Rechner an der TxID und zählt sie nur einmal.

**OKX** (Steuer-Center → Handels- und Finanzierungsverlauf): Das Buchungsjournal wird automatisch in Spot-Trades, Futures (PnL, Gebühren, Funding) und Ein-/Auszahlungen zerlegt, die Zeitzone wird aus dem Dateikopf gelesen (meist UTC+8). Beim Bestandsabgleich beachten: Kapital in offenen Futures-Positionen steht nicht im freien OKX-Guthaben.

**BingX (Beta)** (Vermögen → Transaktionshistorie → Exportieren): Die ZIP enthält Kontobuchungen je Konto (Fund, Spot, Futures, Earn) mit Zeitzone in der Kopfzeile (meist Asia/Shanghai). Der Rechner setzt Spot-Trades aus zusammengehörigen Buchungen zusammen, übernimmt Ein- und Auszahlungen aus dem Fund-Konto, bildet Futures-Tagessalden aus PnL, Gebühren und Funding und lässt Umbuchungen zwischen den Konten weg. Gebaut mit einem erfundenen Beispiel (`referenzfall/BingX_Beispiel_fiktiv.zip`), noch nicht mit einem echten Konto geprüft. Das Beispiel ergibt: 2 Spot-Trades, Futures 53,55 USDT netto (45,74 €), Endbestand 0.

**Überschneidungen vermeiden:** Der Rechner erkennt doppelte Zeilen nur innerhalb desselben Exportformats. Wählst du für Webexport und API denselben Zeitraum, zählt jeder Trade doppelt. Deshalb den Webexport nur **bis** zu dem Datum wählen, ab dem die API geladen hat. Das Programm zeigt dieses Datum im Terminal an („Lade ab …“).

## Einnahmen und Bestände vor dem Zeitraum

In Schritt 3 („Bestände, Einnahmen, Transfers“) erfasst du von Hand:
- **Anfangsbestände**, deren Käufe nicht in den Exporten sind, mit Anschaffungskosten und Datum
- **Einnahmen** wie Staking, Airdrops oder Belohnungen
- **Transfers**, für die keine Ein-/Auszahlungsdaten vorliegen

## 4. Ergebnis und Formulare

- **Ergebnis:** Gewinne, Verluste und geschätzte Steuer je Topf
- **Ausfüllhilfe Steuererklärung:** Werte für E1kv bzw. Anlage SO und KAP. Die Kennzahlen und Zeilen stammen aus den Vorjahresformularen. Am aktuellen Formular gegenprüfen.
- **Vorgänge:** jede einzelne Berechnung, als CSV kopierbar

## 5. PDF

Unten bei „Berichte als PDF“ gibt es drei PDFs:
- **Steuerbericht** als Beilage zur Einkommensteuererklärung (Querformat): Grundlagen, nummerierte Quelldateien, Ergebnis, Ausfüllhilfe, jede Veräußerung mit Uhrzeit, EUR/USD-Kurs und Quelle, in Deutschland je Anschaffungslos mit Anschaffungsdatum und Haltedauer, Futures, Bestände zu Beginn und am Ende, steuerneutrale Vorgänge, Rechenregeln. Summenzeilen unter jeder Tabelle. Dazu der Bestandsabgleich (berechnet, laut Börse, Differenz) und in der Quellenliste die SHA-256-Prüfsumme jeder importierten Datei, damit belegbar ist, welche Rohdaten zugrunde liegen.
- **Mittelherkunftsnachweis** für Bank oder Notar, für einen frei wählbaren Zeitraum („Zeitraum von“ und „bis“; ohne „von“ ab der ersten importierten Buchung, ohne „bis“ bis zum Ende des gewählten Steuerjahres). Oben eine Zusammenfassung (eingezahlt, ausgezahlt, realisiertes Ergebnis, Bestand) und eine Abstimmung: Einzahlungen minus Auszahlungen plus realisiertes Ergebnis gegenüber Bestand zu Anschaffungskosten plus rechnerischem Euro-Guthaben. Eine Differenz wird ausgewiesen und erklärt (zum Beispiel Bestände vor dem Zeitraum, Krypto-Einzahlungen, Futures, Tausch). Decken Euro-Einzahlungen und Verkaufserlöse einer Börse deren Käufe und Auszahlungen nicht, nennt ein Kasten den ungedeckten Betrag und das erste Datum. Wählst du eine **Auszahlung als Ausgangspunkt**, zeigt der Bericht ihre Herkunft Stufe für Stufe: welche Einzahlungen und Verkaufserlöse sie decken, in Deutschland weiter über die verkauften Anschaffungslose zu den Käufen und deren Euro-Einzahlungen. In Österreich (gleitender Durchschnitt) ist die Zuordnung zu einzelnen Käufen rechnerisch, der Bericht listet die Käufe davor mit einem Hinweis. Tauschvorgänge zwischen Kryptowerten beenden die Kette. Am Ende die Quelldateien mit SHA-256-Prüfsumme.
- **Bestandsnachweis** (nur Deutschland) zu einem **Stichtag** im Steuerjahr: jedes offene Anschaffungslos mit Börse, Coin, Menge, Anschaffungsdatum, Anschaffungskosten, Herkunft (Kauf, Tausch, Zufluss, Einzahlung, Anfangsbestand) und Haltedauer am Stichtag, mit dem Datum, ab dem es steuerfrei ist. Einzahlungen ohne Herkunft und Anfangsbestände ohne Datum stehen in einer eigenen Tabelle. Ist der Stichtag der 31.12., folgt der Abgleich mit den Kontoständen laut Börse.

**Nur Mittelherkunft:** Der Button „Nur Mittelherkunftsnachweis“ oben oder der Link [sonnyblackk.github.io/krypto-steuerrechner/#mh](https://sonnyblackk.github.io/krypto-steuerrechner/#mh) blendet Land, Steuersätze, Ergebnis, Ausfüllhilfe und Simulator aus. Übrig bleiben Import, Transfers, manuelle Angaben, Bestandsabgleich und der Nachweis. Für Leute, die nur der Bank die Herkunft eines Betrags belegen müssen. Ein zweiter Klick schaltet zurück, die Rechnung bleibt dieselbe.

**Name** und **Steuernummer** (optional) trägst du über den Buttons ein. Der Name erscheint in allen Berichten, die Steuernummer nur im Steuerbericht. Leer gelassen, druckt der Bericht eine Linie zum Ausfüllen von Hand. Beides bleibt nur in diesem Browser gespeichert. Vor Ende des Steuerjahres trägt der Bericht den Vermerk „Vorläufig“. Offene Warnungen, die das Ergebnis verändern, stehen als „Unvollständig“ im Kopf, ebenso ein fehlender, unvollständiger oder abweichender Bestandsabgleich.

Beim Seitenwechsel bleiben kleine Tabellen geschlossen auf einer Seite. Lange Tabellen brechen zwischen zwei Zeilen um und wiederholen die Kopfzeile, Summenzeilen bleiben bei der letzten Datenzeile.

Der Button öffnet den Druckdialog des Browsers. Dort „Als PDF sichern“ wählen. Querformat und Seitenzahlen sind in Chrome und Edge geprüft, in Firefox oder Safari im Druckdialog gegebenenfalls Querformat selbst wählen.

## Wo die Daten gespeichert sind

Einstellungen und manuelle Eingaben speichert der Browser lokal (localStorage). Die hochgeladenen CSV-Dateien werden nicht gespeichert und müssen nach einem Neuladen erneut hineingezogen werden. „Zurücksetzen“ löscht alles und braucht dafür einen zweiten Klick innerhalb von 4 Sekunden.

## Zahlen eingeben

In der deutschen Oberfläche gilt das Komma als Dezimalzeichen und der Punkt als Tausendertrennzeichen (`1.000,5` = tausend Komma fünf, `1.000` = tausend). In der englischen Oberfläche umgekehrt (`1,000.5`). Ausnahme sind Kurs- und Prozentfelder, dort ist `1.085` immer 1,085. Nach dem Verlassen eines Feldes zeigt der Rechner den gelesenen Wert an, so fallen Tippfehler sofort auf.
