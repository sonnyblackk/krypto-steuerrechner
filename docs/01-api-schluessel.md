# API-Schlüssel anlegen

Für den automatischen Export brauchst du bei jeder Börse einen API-Schlüssel. Er besteht aus drei Teilen:

| Teil | Bedeutung |
|---|---|
| **Key** | öffentliche Kennung des Schlüssels |
| **Secret** | geheimer Teil, wird nur **einmal** beim Anlegen angezeigt, sofort kopieren |
| **Passphrase** | nur bei OKX und Bitget, **legst du selbst fest** beim Anlegen |

## Grundregeln für alle Börsen

- **Nur Leserechte** (Read-only). Handel, Transfer und Auszahlung **nie** aktivieren.
- **IP-Bindung leer lassen** oder deine eigene IP eintragen (anzeigen lassen auf ifconfig.me). Eine fremde IP führt zu Fehler 40018 bzw. „IP not allowed“.
- Die **Passphrase ist nicht dein Login-Passwort** und nicht dein Fonds-Passwort. Es ist ein eigenes Passwort nur für diesen Schlüssel. Verlorene Passphrasen lassen sich nicht anzeigen, dann einfach einen neuen Schlüssel anlegen.
- Secret und Passphrase nirgends posten, auch nicht in Screenshots.
- Nach dem Export kannst du den Schlüssel wieder löschen.

Die Menübezeichnungen der Börsen ändern sich gelegentlich. Wenn ein Punkt anders heißt, such nach „API“ im Profil- oder Kontomenü.

---

## Bitget

Bitget hat zwei Kontomodelle. Welches du hast, siehst du an den angebotenen Berechtigungen beim Anlegen.

### Unified Account (neueres Modell)

1. Profil → **API-Verwaltung** (API key management) → **Create a new API key** → Typ **HMAC** (systemgeneriert)
2. Name frei wählen, **Passphrase** festlegen und notieren
3. **Bind IP address** leer lassen
4. Berechtigungen: **Read-only** wählen, dann aktivieren:
   - **Unified trading account trading**
   - **Unified trading account management**
5. P2P und Withdraw **nicht** anwählen
6. Bestätigen, Key und Secret kopieren

Fehlen die beiden Unified-Berechtigungen, kommt Fehler 40014 mit dem Hinweis „need UTA trade read“ oder „need UTA manage read“.

### Klassisches Konto

Wie oben, aber bei den Berechtigungen für **Spot, Futures und Wallet** jeweils nur Lesen aktivieren.

### Zusätzlich: Tax-Schlüssel für 12 Monate Historie

Bitget gibt Trades im Unified Account über den normalen Schlüssel nur für die **letzten 90 Tage** heraus. Für das ganze Steuerjahr brauchst du einen zweiten Schlüssel vom Typ **TAX**:

1. Auf **bitget.com/taxes-api** einen Tax-Schlüssel anlegen (Typ TAX, „Read-only tax information“)
2. Passphrase festlegen und notieren
3. Im Mac-Programm bei der Frage „Nur 90 Tage / Mit Tax-Schlüssel“ die zweite Option wählen und die drei Teile dieses Schlüssels eingeben

Der Abruf über den Tax-Schlüssel dauert rund 4 Minuten, weil Bitget nur eine Anfrage pro Sekunde erlaubt. Er reicht maximal 366 Tage zurück.

**Den Tax-Schlüssel nicht als normalen Schlüssel eingeben.** Er hat keine Handelsdaten-Rechte und führt dort zu Fehler 40014.

---

## Bybit

1. Profil → **API** → **Neuen Schlüssel erstellen** → **Systemgeneriert**
2. Berechtigung **Read-Only**
3. Lesezugriff für Unified Trading bzw. Spot und Derivate sowie Assets/Wallet aktivieren
4. IP-Bindung: keine oder deine eigene IP
5. Key und Secret kopieren (Bybit hat keine Passphrase)

---

## OKX

1. Profil → **API** → **API-Schlüssel erstellen** (V5)
2. Berechtigung nur **Lesen** (Read)
3. **Passphrase** festlegen und notieren
4. IP-Bindung: keine oder deine eigene IP
5. Key und Secret kopieren

---

## Binance, Kraken, KuCoin, Gate (Beta)

Diese Börsen sind über ccxt angebunden, aber **noch nicht mit echten Konten geprüft**. Schlüssel immer nur mit Leserechten anlegen. KuCoin verlangt eine Passphrase. Nach dem Export unbedingt den Bestandsabgleich im Rechner machen und Abweichungen als Issue melden.

| Börse | Besonderheit |
|---|---|
| Binance | Trades gibt es nur je Handelspaar. Das Programm prüft alle Paare aus deinem Guthaben und deinen Ein-/Auszahlungen gegen USDT, USDC, FDUSD, EUR, BTC, BNB und ETH. Coins, die du gekauft und vor dem Export vollständig verkauft hast, ohne sie ein- oder auszuzahlen, findet es so nicht: diese Paare beim Start angeben (Mac-Fenster bzw. `--symbols`). Futures (USDⓈ-M und COIN-M) über die Einkommenshistorie. |
| Kraken | Spot-Trades ohne Einschränkung. Kraken-Futures laufen auf einer eigenen Plattform und sind nicht enthalten. |
| KuCoin | Spot in 7-Tage-Fenstern, Futures über die Positionshistorie |
| Gate | Spot in 29-Tage-Fenstern, Futures über die Positionshistorie |

MEXC ist nicht dabei: Die API gibt Trades nur für rund einen Monat heraus. Dort den Webexport verwenden.

## Welche Daten über die API kommen

| Börse | Spot-Trades | Futures | Ein- und Auszahlungen |
|---|---|---|---|
| Bitget, Unified Account | 90 Tage, mit Tax-Schlüssel 12 Monate | 90 Tage, mit Tax-Schlüssel 12 Monate | über den gewählten Zeitraum |
| Bitget, klassisch | je Handelspaar, Paare werden aus dem Guthaben ermittelt | ja | ja |
| Bybit | laut Bybit bis 2 Jahre | ja | ja |
| OKX | laut OKX-Doku nur die letzten 3 Monate | ja | ja |

Die Angaben zu Bybit und OKX stammen aus den Börsendokumentationen und sind nicht mit echten Konten geprüft. Alles, was über die API nicht zurückreicht, ergänzt du per CSV-Export von der Börsenwebseite. Siehe [Rechner bedienen: ältere Daten](04-rechner-bedienen.md#ältere-daten-ergänzen).
