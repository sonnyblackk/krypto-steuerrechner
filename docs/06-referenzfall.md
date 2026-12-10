# Referenzfall: Ergebnisse selbst nachprüfen

Im Ordner [`referenzfall/`](../referenzfall) liegt ein erfundener Datensatz mit fünf CSV-Dateien. Das Ergebnis wurde vorher von Hand ausgerechnet. So prüfst du den Rechner selbst:

1. Rechner öffnen, Land wählen, Steuerjahr **2026**
2. Die fünf **CSV-Dateien** aus `referenzfall/` gleichzeitig hineinziehen, **ohne** `BingX_Beispiel_fiktiv.zip` (das ist nur ein Beispiel für die BingX-Erkennung und würde die Sollwerte verändern)
3. Ergebnis mit den Sollwerten unten vergleichen

Die Einstellungen bleiben auf Standard: Bestände je Börse getrennt, EZB-Monatskurse, Futures-Ergebnisse fließen in den Stablecoin-Bestand.

## Die Vorgänge

| Datum | Börse | Vorgang | Prüft |
|---|---|---|---|
| 10.03.2025 | Bybit | Kauf 1 BTC zu 60.000 €, Gebühr 60 € | Gebühr erhöht Anschaffungskosten |
| 15.01.2026 | Bybit | Kauf 10 ETH zu 3.000 €, Gebühr 30 € | |
| 20.02.2026 | Bybit | Kauf 5 ETH zu 2.400 €, Gebühr 12 € | Durchschnittspreis bzw. FIFO-Lose |
| 01.03.2026 | Bybit → OKX | Transfer 2 ETH, Netzwerkgebühr 0,005 ETH, kommen 1,995 an | Transfer-Erkennung, Kosten wandern mit |
| 10.04.2026 | Bybit | Verkauf 6 ETH zu 3.500 €, Gebühr 21 € | Gebühr mindert Erlös |
| 04.05.2026 | OKX | Verkauf 1,995 ETH zu 3.200 € | Verkauf nach Transfer |
| 15.05.2026 | Bybit | Futures-Gewinn +500 USDT | Futures, Gewinn landet im USDT-Bestand |
| 01.06.2026 | Bybit | Verkauf 0,5 BTC zu 90.000 €, Gebühr 45 € | DE: Haltedauer über 1 Jahr |
| 01.07.2026 | Bybit | Tausch 4 ETH gegen 12.000 USDT | AT steuerneutral, DE Verkauf |
| 03.08.2026 | Bybit | Verkauf 12.000 USDT zu 0,86 € | Stablecoin gegen Euro |
| 15.09.2026 | Bybit | Futures-Verlust −200 USDT | |

Euro-Kurse: EZB-Monatsdurchschnitte 2026, die der Rechner vorausfüllt (Mai 1,16732; Juli 1,14175; September 1,15132 USD je Euro).

## Rechenweg Österreich (gleitender Durchschnittspreis)

| Schritt | Rechnung | Ergebnis |
|---|---|---|
| ETH-Bestand Bybit nach beiden Käufen | (30.030 + 12.012) € / 15 ETH | 2.802,80 € je ETH |
| Transfer 2 ETH zu OKX | Kosten 2 × 2.802,80 € wandern mit, 1,995 ETH kommen an | OKX: 5.605,60 € |
| Verkauf 6 ETH | 20.979 € − 6 × 2.802,80 € | **+4.162,20 €** |
| Verkauf OKX | 6.384 € − 5.605,60 € | **+778,40 €** |
| Verkauf 0,5 BTC | 44.955 € − 30.030 € | **+14.925,00 €** |
| Futures +500 USDT | 500 / 1,16732, zugleich Anschaffungskosten der 500 USDT | 428,33 € |
| Tausch 4 ETH gegen USDT | steuerneutral, Kosten 4 × 2.802,80 € gehen auf USDT über | 11.211,20 € |
| Verkauf 12.000 USDT | Bestand 12.500 USDT mit Kosten 11.639,53 €; 10.320 € − 12.000/12.500 × 11.639,53 € | **−853,95 €** |

**Sollwerte Österreich**

| Feld | Wert |
|---|---|
| Kennzahl 174, Gewinne Krypto | 19.865,60 € |
| Kennzahl 176, Verluste Krypto | 853,95 € |
| Netto 27,5 %-Topf | 19.011,65 €, Steuer 5.228,20 € |
| Kennzahl 857, Futures netto | 428,33 € − 173,71 € = 254,62 €, bei 40 % Grenzsteuersatz 101,85 € |

## Rechenweg Deutschland (FIFO je Börse)

| Schritt | Rechnung | Ergebnis |
|---|---|---|
| ETH-Lose Bybit | Los A: 10 ETH zu 3.003 €, Los B: 5 ETH zu 2.402,40 € | |
| Transfer 2 ETH | aus Los A, Kosten 6.006 € und Datum wandern mit | |
| Verkauf 6 ETH | 20.979 € − 6 × 3.003 € | **+2.961,00 €** |
| Verkauf OKX | 6.384 € − 6.006 € | **+378,00 €** |
| Verkauf 0,5 BTC | Haltedauer über 1 Jahr | steuerfrei 14.925,00 € |
| Tausch 4 ETH gegen USDT | Erlös 12.000 / 1,14175 = 10.510,18 €; Kosten 2 × 3.003 + 2 × 2.402,40 = 10.810,80 € | **−300,62 €** |
| Verkauf 12.000 USDT | FIFO: zuerst 500 USDT aus Mai (428,33 €), dann 11.500 aus Juli (10.072,25 €) | **−180,59 €** |

**Sollwerte Deutschland**

| Feld | Wert |
|---|---|
| § 23 kurzfristig | 3.339,00 € Gewinne, 481,21 € Verluste, netto **2.857,79 €**, über Freigrenze 1.000 €, voll steuerpflichtig |
| § 23 steuerfrei (Info) | 14.925,00 € |
| Anlage SO Veräußerungspreis / Anschaffungskosten | 48.193,18 € / 45.335,39 € |
| § 20 Termingeschäfte | 428,33 € Gewinne, 173,71 € Verluste, netto 254,62 €, unter Sparer-Pauschbetrag, 0 € Steuer |

## Was der Referenzfall prüft und was nicht

Geprüft wird die **Rechenlogik**: Durchschnittspreis, FIFO, Haltefrist, Freigrenze, Transfers, Tausch, Gebühren, Stablecoins, Futures, Euro-Umrechnung.

Nicht geprüft wird, ob die **Exporte deiner Börse vollständig** sind. Das ist in der Praxis die größte Fehlerquelle. Dafür gibt es den [Bestandsabgleich](04-rechner-bedienen.md#bestandsabgleich).

Bei der Erstellung dieses Falls wich die erste Handrechnung beim USDT-Verkauf vom Rechner ab: um 37,25 € (AT) bzw. 9,59 € (DE). Ursache war ein Fehler in der Handrechnung. Sie hatte übersehen, dass der Futures-Gewinn von 500 USDT als USDT-Bestand zählt, mit dem versteuerten Wert als Anschaffungskosten. Mit dieser Korrektur stimmen alle Werte auf den Cent.
