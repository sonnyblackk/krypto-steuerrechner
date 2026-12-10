#!/usr/bin/env python3
"""
Krypto-API-Export für den Krypto-Steuerrechner (Österreich/Deutschland)

Lädt über die Börsen-API (Bybit, OKX, Bitget) herunter:
  1. Spot-Trades                      -> <Börse>_spot.csv
  2. Futures-Ergebnisse je Position   -> <Börse>_futures_pnl.csv
  3. Ein- und Auszahlungen            -> <Börse>_deposits_withdrawals.csv
Die Dateien ziehst du danach einfach in den Steuerrechner.

Sicherheit:
  - Nur einen API-Schlüssel mit LESERECHTEN anlegen (kein Handel, keine Auszahlung).
  - Der Schlüssel wird nirgends gespeichert. Das Skript läuft nur auf deinem Rechner
    und spricht direkt mit der Börse.

Installation:
  pip install ccxt
  Skript und den Rechner (index.html) in denselben Ordner legen.

Variante A, Rechner mit API-Feld (empfohlen):
  python3 krypto_api_export.py
  Der Steuerrechner öffnet sich im Browser unter http://127.0.0.1:8765 mit dem Feld
  "Direkt per API laden". Börse wählen, Schlüssel eingeben, laden. Die Daten landen
  sofort im Rechner. Der Server ist nur auf deinem Rechner erreichbar.

Variante B, nur CSV-Dateien schreiben:
  python3 krypto_api_export.py --exchange bybit --since 2025-01-01
  Bitget mit Steuer-Schnittstelle (12 Monate):
  python3 krypto_api_export.py --exchange bitget --since 2025-01-01 --tax
  (API-Key und Secret werden abgefragt; bei OKX und Bitget zusätzlich die Passphrase.
   Alternativ als Umgebungsvariablen: API_KEY, API_SECRET, API_PASSWORD)

Variante C, geführter Assistent im Terminal (das machen die Starter für Windows und Linux):
  python3 krypto_api_export.py --assistent
  Fragt Börse, Schlüssel und Startdatum ab und speichert die CSV-Dateien im Download-Ordner.

Optionen:
  --until 2026-12-31      Ende des Zeitraums (Standard: heute)
  --symbols MON/USDT,BTC/USDT
                          Spot-Paare, falls die Börse Trades nur je Paar liefert (Bitget).
                          Ohne Angabe nimmt das Skript alle Coins aus deinem Guthaben gegen USDT.
  --out ordner            Zielordner (Standard: aktueller Ordner)
"""
import argparse
import csv
import datetime as dt
import getpass
import io
import os
import re
import time
import sys

try:
    import ccxt
except ImportError:
    sys.exit("Bitte zuerst installieren:  pip install ccxt")

DAY = 86_400_000
NAMES = {"bybit": "Bybit", "okx": "OKX", "bitget": "Bitget", "binance": "Binance", "kraken": "Kraken", "kucoin": "KuCoin", "gate": "Gate"}
BETA = {"binance", "kraken", "kucoin", "gate"}   # mit ccxt umgesetzt, noch nicht mit echten Konten geprüft
SPOT_WIN = {"bybit": 7, "okx": 30, "kraken": 30, "kucoin": 7, "gate": 29}
# Börsenspezifisches Feld für den Netto-PnL (nach Gebühren und Funding)
PNL_FIELDS = {"bybit": ["closedPnl"], "okx": ["realizedPnl", "pnl"], "bitget": ["netProfit", "pnl", "achievedProfits"]}


def ms(date_str):
    return int(dt.datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp() * 1000)


def iso(ts):
    return dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def windows(since, until, days):
    t = since
    while t < until:
        yield t, min(t + days * DAY, until)
        t += days * DAY


PROBLEMS = []        # nicht geladene Zeitfenster und volle Seiten des letzten Exports
PART_FAIL = {}       # Teil -> Grund, wenn ein ganzer Teil fehlt


def _key(r):
    info = r.get("info") or {}
    return (r.get("id") or info.get("orderId") or info.get("posId") or info.get("positionId"),
            r.get("timestamp"), r.get("lastUpdateTimestamp"), r.get("symbol"),
            r.get("amount"), r.get("contracts"), r.get("realizedPnl"))


def fetch_windowed(call, since, until, days, limit=100, extra=None, label="", log=print, page=None,
                   window_filter=True):
    """Ruft call(since, limit, params) je Zeitfenster ab. Ist eine Seite voll, wird das Fenster
    halbiert, bis alles erfasst ist. Funktioniert unabhängig davon, wie die Börse sortiert.
    page: tatsächliche Seitengröße der Börse, falls sie kleiner als limit ist (Bybit Ein-/Auszahlungen, Kraken).
    window_filter=False: Zeilen nicht nach Fenster filtern (Positionen: Zeitstempel = Eröffnung,
    die Börse filtert aber nach Schließung); doppelte Zeilen fallen über den Schlüssel heraus."""
    out, seen, errs = [], set(), {}
    full_at = page or limit
    netrow = [0]          # aufeinanderfolgende Netzwerkausfälle: nach 3 Fenstern abbrechen statt lange zu warten

    def get(start, end, depth=0):
        params = dict(extra or {})
        params["until"] = end
        rows = None
        for attempt in range(4):          # Netzwerkfehler und Rate-Limits: bis zu 3 Wiederholungen mit Wartezeit
            try:
                rows = call(start, limit, params) or []
                break
            except ccxt.AuthenticationError:
                raise
            except ccxt.NetworkError as e:
                if attempt < 3:
                    time.sleep((2, 5, 10)[attempt])
                    continue
                err = e
            except ccxt.BaseError as e:
                err = e
                break
        if rows is None:
            m = re.search(r'"code":"?(\w+)', str(err))
            code = m.group(1) if m else type(err).__name__
            if code not in errs:
                log(f"  Hinweis ({label}): {type(err).__name__}: {str(err)[:160]}")
            errs[code] = errs.get(code, 0) + 1
            PROBLEMS.append((label, start, end, f"{type(err).__name__} {code}", isinstance(err, ccxt.NetworkError)))
            if isinstance(err, ccxt.NetworkError):
                netrow[0] += 1
                if netrow[0] >= 3:
                    raise ccxt.NetworkError(f"{label}: drei Zeitfenster hintereinander ohne Antwort ({str(err)[:120]})")
            return
        netrow[0] = 0
        full = len(rows) >= full_at          # vor dem Filtern prüfen, sonst bricht die Halbierung zu früh ab
        if window_filter:
            rows = [r for r in rows if r.get("timestamp") is None or start <= r["timestamp"] < end]
        if full and end - start > 60_000 and depth < 30:
            mid = (start + end) // 2
            get(start, mid, depth + 1)
            get(mid, end, depth + 1)
            return
        if full:
            PROBLEMS.append((label, start, end, "volle Seite im kleinsten Zeitfenster, evtl. fehlen Zeilen", False))
        for r in rows:
            key = _key(r)
            if key not in seen:
                seen.add(key)
                out.append(r)

    for start, end in windows(since, min(until, int(time.time() * 1000)), days):
        get(start, end)
    for code, n in errs.items():
        if n > 1:
            log(f"  ({label}: Fehler {code} insgesamt {n}-mal)")
    return out


def bitget_uta_spot_fills(ex, since, limit, params):
    """Bitget Unified Account: Spot-Trades direkt über /api/v3/trade/fills (ccxt verlangt sonst ein Handelspaar)."""
    req = {"category": "SPOT", "startTime": since, "endTime": params["until"], "limit": limit}
    res = ex.privateUtaGetV3TradeFills(req)
    data = res.get("data") or {}
    fills = (data.get("list") if isinstance(data, dict) else data) or []
    out = []
    for f in fills:
        market = ex.safe_market(f.get("symbol"), None, None, "spot")
        out.append(ex.parse_trade(f, market))
    return out


def spot_trades(ex, since, until, symbols, log=print):
    log("Spot-Trades ...")
    trades = []
    uta = ex.id == "bitget" and ex.options.get("uta") is True
    if uta:
        limit90 = int(time.time() * 1000) - 89 * DAY
        if since < limit90:
            log("  Bitget gibt Spot-Trades im Unified Account per API nur für die letzten 90 Tage heraus.")
            log(f"  Lade ab {iso(limit90)[:10]}. Ältere Trades bitte als CSV-Export von der Bitget-Webseite ergänzen.")
            since = limit90
    if ex.id == "okx" and since < int(time.time() * 1000) - 90 * DAY:
        log("  Hinweis: OKX gibt Spot-Trades per API nur für die letzten 3 Monate heraus.")
        log("  Ältere Trades bitte mit dem Steuer-Center-Export von OKX ergänzen (in den Rechner ziehen).")
    if ex.id in SPOT_WIN or uta:
        call = (lambda s, l, p: bitget_uta_spot_fills(ex, s, l, p)) if uta else \
            (lambda s, l, p: ex.fetch_my_trades(None, s, l, p))
        trades = fetch_windowed(call, since, until, SPOT_WIN.get(ex.id, 7),
                                extra=None if (uta or ex.id == "kraken") else {"type": "spot"}, label="Spot", log=log,
                                page=50 if ex.id == "kraken" else None)
    if ex.id == "binance":
        trades = binance_spot(ex, since, until, symbols, log)
    elif not trades:
        if not symbols:
            bal = ex.fetch_balance()
            coins = [c for c, v in (bal.get("total") or {}).items() if v and c not in ("USDT", "USDC", "EUR")]
            symbols = [f"{c}/USDT" for c in coins if f"{c}/USDT" in ex.markets]
            log(f"  Paare aus dem Guthaben: {', '.join(symbols) or 'keine'}")
        for sym in symbols:
            trades += fetch_windowed(lambda s, l, p, sym=sym: ex.fetch_my_trades(sym, s, l, p), since, until,
                                     30, label=sym, log=log)
    trades = [t for t in trades if t.get("symbol") and ":" not in t["symbol"]]
    rows = []
    for t in sorted(trades, key=lambda x: x["timestamp"]):
        fee = t.get("fee") or {}
        rows.append([iso(t["timestamp"]), t["symbol"], t["side"], t["price"], t["amount"],
                     t.get("cost") if t.get("cost") is not None else t["price"] * t["amount"],
                     fee.get("cost") or 0, fee.get("currency") or ""])
    return ["Timestamp (UTC)", "Spot Pairs", "Direction", "Filled Price", "Filled Quantity", "Filled Value",
            "Fees", "Fee Currency"], rows


def binance_spot(ex, since, until, symbols, log=print):
    """Binance liefert Trades nur je Handelspaar. Paare aus Guthaben und Ein-/Auszahlungen ableiten,
    je Paar vollständig über fromId blättern."""
    if not symbols:
        coins = set()
        try:
            coins |= {c for c, v in (ex.fetch_balance().get("total") or {}).items() if v}
        except ccxt.AuthenticationError:
            raise
        except ccxt.BaseError:
            pass
        for call in (ex.fetch_deposits, ex.fetch_withdrawals):
            for s0, e0 in windows(since, min(until, int(time.time() * 1000)), 89):
                try:
                    coins |= {d.get("currency") for d in (call(None, s0, 1000, {"until": e0}) or []) if d.get("currency")}
                except ccxt.AuthenticationError:
                    raise
                except ccxt.BaseError:
                    break
        quotes = ("USDT", "USDC", "FDUSD", "EUR", "BTC", "BNB", "ETH")
        symbols = sorted({f"{c}/{q}" for c in coins for q in quotes if c != q and f"{c}/{q}" in ex.markets})
        log(f"  Binance liefert Trades nur je Handelspaar. Geprüft werden {len(symbols)} Paare aus Guthaben "
            "und Ein-/Auszahlungen. Paare, die dort nicht vorkommen, mit --symbols ergänzen.")
    out = []
    for sym in symbols:
        fid = 0
        for _ in range(1000):
            try:
                rows = ex.fetch_my_trades(sym, None, 1000, {"fromId": fid}) or []
            except ccxt.AuthenticationError:
                raise
            except ccxt.BaseError as e:
                log(f"  Hinweis ({sym}): {type(e).__name__}: {str(e)[:120]}")
                break
            out += [t for t in rows if since <= (t.get("timestamp") or 0) < until]
            if len(rows) < 1000:
                break
            fid = int(rows[-1]["id"]) + 1
    return out


def binance_futures(ex, since, until, log=print):
    """Binance USDⓈ-M und COIN-M: Einkommenshistorie (realisierter PnL, Funding, Gebühren) je Tag und Kontrakt."""
    keep = {"REALIZED_PNL", "FUNDING_FEE", "COMMISSION", "INSURANCE_CLEAR", "DELIVERED_SETTELMENT", "DELIVERED_SETTLEMENT"}
    day = {}
    for sub in ("linear", "inverse"):
        items = fetch_windowed(lambda s, l, p: ex.fetch_ledger(None, s, l, p), since, until, 7, limit=1000,
                               extra={"type": "swap", "subType": sub}, label=f"Futures {sub}", log=log)
        for it in items:
            info = it.get("info") or {}
            if info.get("incomeType") not in keep:
                continue
            k = (iso(it["timestamp"])[:10], info.get("symbol") or "Futures", it.get("currency"))
            a0, t0 = day.get(k, (0.0, 0))
            day[k] = (a0 + float(info.get("income") or it.get("amount") or 0), max(t0, it["timestamp"]))
    return [[f"{sym} Tagessaldo", round(a, 8), iso(t), cur] for (d, sym, cur), (a, t) in sorted(day.items()) if abs(a) > 1e-12]


def positions_call(ex):
    """Abruf geschlossener Positionen. ccxt filtert sonst nach dem Eröffnungszeitpunkt (timestamp) und verwirft
    Positionen, die vor dem Fenster eröffnet und darin geschlossen wurden. OKX braucht before/after."""
    def nofilter(fn):
        ex.filter_by_since_limit = lambda array, since=None, limit=None, key="timestamp", tail=False: array
        try:
            return fn()
        finally:
            del ex.filter_by_since_limit

    def call(s, l, p):
        p = dict(p)
        if ex.id == "okx":
            e = p.pop("until", None)
            p["before"], p["after"] = str(s - 1), str(e)
            return nofilter(lambda: ex.fetch_positions_history(None, None, l, p))
        return nofilter(lambda: ex.fetch_positions_history(None, s, l, p))
    return call


def futures_pnl(ex, since, until, log=print):
    log("Futures-Ergebnisse ...")
    if ex.id == "binance":
        return ["Contracts", "Closed P&L", "Trade Time", "Margin Coin"], binance_futures(ex, since, until, log)
    if ex.id == "kraken":
        log("  Kraken-Futures laufen über eine eigene Plattform und sind hier nicht enthalten.")
        return ["Contracts", "Closed P&L", "Trade Time", "Margin Coin"], []
    call = positions_call(ex)
    if ex.id == "bitget":
        if ex.options.get("uta") is True:
            limit90 = int(time.time() * 1000) - 89 * DAY
            if since < limit90:
                log("  Bitget gibt Futures-Positionen im Unified Account per API nur für die letzten 90 Tage heraus.")
                log(f"  Lade ab {iso(limit90)[:10]}. Davor: Datenexport der Webseite oder Tax-Schlüssel.")
                since = limit90
        pos = []
        for pt in ("USDT-FUTURES", "USDC-FUTURES", "COIN-FUTURES"):
            pos += fetch_windowed(call, since, until, 30, extra={"productType": pt}, label=f"Futures {pt}", log=log,
                                  window_filter=False)
    else:
        pos = fetch_windowed(call, since, until, 7 if ex.id == "bybit" else 30, label="Futures", log=log,
                             window_filter=False)
    uniq = {}
    for p in pos:
        uniq.setdefault(_key(p), p)
    rows = []
    for p in sorted(uniq.values(), key=lambda x: x.get("lastUpdateTimestamp") or x.get("timestamp") or 0):
        info = p.get("info") or {}
        pnl = None
        for f in PNL_FIELDS.get(ex.id, []):
            if info.get(f) not in (None, ""):
                pnl = float(info[f])
                break
        if pnl is None:
            pnl = p.get("realizedPnl")
        ts = p.get("lastUpdateTimestamp") or p.get("timestamp")
        if pnl is None or ts is None or not (since <= ts < until):   # maßgeblich ist der Schließzeitpunkt
            continue
        market = ex.markets.get(p.get("symbol"), {})
        rows.append([p.get("symbol"), pnl, iso(ts), market.get("settle") or "USDT"])
    return ["Contracts", "Closed P&L", "Trade Time", "Margin Coin"], rows


def deposits_withdrawals(ex, since, until, log=print):
    log("Ein- und Auszahlungen ...")
    rows = []
    for kind, call in (("Deposit", ex.fetch_deposits), ("Withdrawal", ex.fetch_withdrawals)):
        lim = 50 if ex.id == "bybit" else 100
        items = fetch_windowed(lambda s, l, p, call=call: call(None, s, l, p), since, until, 29, limit=lim,
                               label=kind, log=log)
        for it in items:
            if it.get("status") not in (None, "ok"):
                continue
            fee = it.get("fee") or {}
            fc = fee.get("cost") or 0
            amt = it.get("amount") or 0
            # Auszahlung: Bruttobetrag (inkl. Gebühr), damit der Bestand vollständig abgeht
            if kind == "Withdrawal" and fc and (fee.get("currency") in (None, it.get("currency"))):
                amt = float(amt) + float(fc)
            rows.append([iso(it["timestamp"]), it.get("currency"), kind, amt, fc, it.get("txid") or ""])
    rows.sort(key=lambda r: r[0])
    return ["Time", "Coin", "Type", "Amount", "Fee", "TxID"], rows


def csv_text(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def make_exchange(exchange_id, key, secret, password=""):
    key, secret, password = (key or "").strip(), (secret or "").strip(), (password or "").strip()
    return getattr(ccxt, exchange_id)({"apiKey": key, "secret": secret, "password": password,
                                       "enableRateLimit": True})


def export(ex, since_str, until_str, symbols=(), log=print):
    """Liefert [(dateiname, csv_text, zeilen)] für Spot, Futures und Ein-/Auszahlungen."""
    ex.load_markets()
    def to_uta():
        if not hasattr(ex, "privateUtaGetV3TradeFills"):
            raise ccxt.NotSupported("Deine ccxt-Version ist zu alt für das Bitget Unified Account. "
                                    "Im Terminal ausführen: python3 -m pip install --user --upgrade ccxt")
        ex.options["uta"] = True
        log("  Bitget Unified Account erkannt, nutze die UTA-Schnittstelle.")

    if ex.id == "bitget" and ex.options.get("uta") is not True:
        try:
            ex.fetch_balance()
        except ccxt.AuthenticationError as e:
            if "40085" not in str(e):
                raise
            to_uta()
    since, until = ms(since_str), ms(until_str) + DAY
    name = NAMES.get(ex.id, ex.id)
    out, denied, netfail = [], None, 0
    PROBLEMS.clear()
    PART_FAIL.clear()
    for fn, part in ((lambda: spot_trades(ex, since, until, list(symbols), log), "spot"),
                     (lambda: futures_pnl(ex, since, until, log), "futures_pnl"),
                     (lambda: deposits_withdrawals(ex, since, until, log), "deposits_withdrawals")):
        try:
            try:
                header, rows = fn()
            except ccxt.AuthenticationError as e:
                if ex.id != "bitget" or "40085" not in str(e) or ex.options.get("uta") is True:
                    raise
                to_uta()
                header, rows = fn()
        except ccxt.PermissionDenied as e:
            log(f"  Keine Berechtigung für {part}: {str(e)[:200]}")
            denied = e
            PART_FAIL[part] = "Leserechte"
            continue
        except ccxt.AuthenticationError:
            raise
        except ccxt.NetworkError as e:
            log(f"  Verbindung fehlgeschlagen ({part}): {type(e).__name__}: {str(e)[:200]}")
            PART_FAIL[part] = "Netzwerk"
            netfail += 1
            continue
        except Exception as e:  # noqa: BLE001
            log(f"  Übersprungen ({part}): {type(e).__name__}: {str(e)[:200]}")
            PART_FAIL[part] = "Fehler"
            continue
        out.append((f"{name}_{part}.csv", csv_text(header, rows), len(rows)))
        log(f"  -> {name}_{part}.csv ({len(rows)} Zeilen)")
    if not out and denied is not None:
        raise denied
    if not out and netfail:
        raise ccxt.NetworkError(f"{name} nicht erreichbar")
    net_windows = [p for p in PROBLEMS if p[4]]
    if not any(r for _, _, r in out) and PROBLEMS and len(net_windows) == len(PROBLEMS):
        raise ccxt.NetworkError(f"{name} nicht erreichbar ({len(PROBLEMS)} Zeitfenster ohne Antwort)")
    if PROBLEMS:
        log(f"ACHTUNG: {len(PROBLEMS)} Zeitfenster nicht vollständig geladen, die CSV-Dateien sind unvollständig:")
        for label, a, b, why, _ in PROBLEMS[:10]:
            log(f"  {label}: {iso(a)[:10]} bis {iso(b)[:10]} ({why})")
        log("  Später erneut versuchen oder den Datenexport der Börse ergänzen.")
    return out


# ---------- Bitget Steuer-Schnittstelle (Tax-Key, 366 Tage) ----------

TAX_QUOTES = ["EUR", "USD", "USDT", "USDC", "FDUSD", "BTC", "ETH", "BGB"]
TAX_SKIP = ("TRANSFER", "DEPOSIT", "WITHDRAW")
# Margin-Umbuchungen innerhalb des Futures-Kontos sind kein Ergebnis (sonst Scheingewinne über den Jahreswechsel)
TAX_MARGIN = re.compile(r"(APPEND|ADD|REDUCE|ADJUST|AUTO|ISOLATED)_?MARGIN|MARGIN_?(APPEND|ADD|REDUCE|ADJUST|INCREASE|DECREASE|LOCK|UNLOCK|IN$|OUT$)")


def bitget_tax_records(tex, since, until, log=print, biz_types=("SPOT", "USDT-FUTURES", "USDC-FUTURES", "COIN-FUTURES")):
    """Lädt /api/v3/tax/records in 7-Tage-Fenstern (max. 366 Tage zurück, 1 Anfrage pro Sekunde)."""
    now = int(time.time() * 1000)
    since = max(since, now - 365 * DAY)
    until = min(until, now)
    recs, seen = [], set()
    total = len(biz_types) * (len(list(windows(since, until, 7))))
    log(f"  Steuer-Schnittstelle: {total} Abfragen, etwa {total // 60 + 1} Minuten ...")
    done = 0
    for biz in biz_types:
        for start, end in windows(since, until, 7):
            cursor = None
            for _ in range(100):
                params = {"bizType": biz, "startTime": str(start), "endTime": str(end - 1), "limit": "500"}
                if cursor:
                    params["cursor"] = cursor
                time.sleep(1.05)
                res = tex.request("v3/tax/records", ["private", "uta"], "GET", params)
                rows = (res or {}).get("data") or []
                if isinstance(rows, dict):
                    rows = rows.get("list") or []
                for r in rows:
                    if r.get("id") not in seen:
                        seen.add(r.get("id"))
                        r["bizType"] = biz
                        recs.append(r)
                if len(rows) < 500:
                    break
                cursor = rows[-1].get("id")
            done += 1
            if done % 25 == 0:
                log(f"  ... {done}/{total}")
    return recs


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def _signed(r):
    """Betrag mit Richtung: Vorzeichen aus der Antwort, sonst aus dem Typ (..._OUT / ..._IN)."""
    a = _f(r.get("amount"))
    toks = set((r.get("type") or "").upper().replace("-", "_").split("_"))
    if "OUT" in toks and a > 0:
        return -a
    if "IN" in toks and a < 0:
        return -a
    return a


def tax_to_files(recs, name="Bitget"):
    """Setzt Buchungen zu Spot-Trades und Futures-Ergebnissen zusammen.
    Liefert (spot_rows, fut_rows, sonstige_rows)."""
    spot_rows, fut_rows, other = [], [], []
    spot = sorted([r for r in recs if r["bizType"] == "SPOT"], key=lambda r: int(r.get("ts") or 0))
    # Futures: PnL, Funding und Gebühren je Tag saldiert; Ein-/Auszahlungen, Umbuchungen und Margin-Umbuchungen ausgenommen.
    fut_day = {}
    for r in recs:
        if r["bizType"] == "SPOT":
            continue
        t = (r.get("type") or "").upper()
        if any(k in t for k in TAX_SKIP) or TAX_MARGIN.search(t):
            continue
        amt = _signed(r)
        if "FEE" in t and amt > 0:
            amt = -amt
        if amt:
            k = (iso(int(r["ts"]))[:10], r["bizType"], r.get("coin"))
            a0, t0 = fut_day.get(k, (0.0, 0))
            fut_day[k] = (a0 + amt, max(t0, int(r["ts"])))   # Zeitpunkt der letzten Buchung des Tages
    for (day, biz, coin), (amt, last) in sorted(fut_day.items()):
        if abs(amt) > 1e-12:
            fut_rows.append([f"{biz} Tagessaldo", round(amt, 8), iso(last), coin])
    # Spot: Buchungen mit (fast) gleichem Zeitstempel bilden einen Trade
    groups, cur = [], []
    for r in spot:
        t = (r.get("type") or "").upper()
        if any(k in t for k in TAX_SKIP):
            continue
        if cur and int(r["ts"]) != int(cur[-1]["ts"]):
            groups.append(cur)
            cur = []
        cur.append(r)
    if cur:
        groups.append(cur)

    def one_pair(g):
        ins, outs = set(), set()
        for r in g:
            if "FEE" not in (r.get("type") or "").upper():
                (ins if _signed(r) > 0 else outs).add(r["coin"])
        return len(ins) == 1 and len(outs) == 1
    i = 0
    while i < len(groups) - 1:     # Buchungen eines Trades mit leicht versetztem Zeitstempel zusammenführen
        a, b = groups[i], groups[i + 1]
        fee_only = lambda g: all("FEE" in (r.get("type") or "").upper() for r in g)
        if (int(b[0]["ts"]) - int(a[-1]["ts"]) <= 1000 and one_pair(a + b)
                and (not one_pair(a) or fee_only(b)) and (not one_pair(b) or fee_only(a))):
            groups[i:i + 2] = [a + b]
        else:
            i += 1
    for g in groups:
        fees = [r for r in g if "FEE" in (r.get("type") or "").upper()]
        main = [r for r in g if r not in fees]
        ins, outs = {}, {}
        for r in main:
            a = _signed(r)
            (ins if a > 0 else outs)[r["coin"]] = (ins if a > 0 else outs).get(r["coin"], 0) + abs(a)
        if len(ins) == 1 and len(outs) == 1:
            (cin, qin), = ins.items()
            (cout, qout), = outs.items()
            if qin and qout:
                rank = lambda c: TAX_QUOTES.index(c) if c in TAX_QUOTES else 99
                if rank(cout) <= rank(cin):     # Quote ausgegeben -> Kauf von cin
                    base, quote, side, qb, qq = cin, cout, "buy", qin, qout
                else:
                    base, quote, side, qb, qq = cout, cin, "sell", qout, qin
                fee_amt, fee_cur = 0.0, ""
                if fees:
                    fee_amt = sum(abs(_f(r.get("amount"))) or abs(_f(r.get("fee"))) for r in fees)
                    fee_cur = fees[0]["coin"]
                else:
                    fr = [r for r in main if _f(r.get("fee"))]
                    if fr:
                        fee_amt, fee_cur = sum(abs(_f(r.get("fee"))) for r in fr), fr[0]["coin"]
                spot_rows.append([iso(int(g[0]["ts"])), f"{base}/{quote}", side, qq / qb, qb, qq, fee_amt, fee_cur])
                continue
        for r in g:
            other.append([iso(int(r["ts"])), r.get("coin"), r.get("type"), r.get("amount"), r.get("fee"), r.get("bizType")])
    return spot_rows, fut_rows, other


def bitget_tax_export(key, secret, password, since_str, until_str, log=print, factory=None):
    tex = (factory or make_exchange)("bitget", key, secret, password)
    recs = bitget_tax_records(tex, ms(since_str), ms(until_str) + DAY, log)
    spot_rows, fut_rows, other = tax_to_files(recs)
    raw = csv_text(["id", "ts", "Time", "bizType", "coin", "type", "amount", "fee", "balance"],
                   [[r.get("id"), r.get("ts"), iso(int(r.get("ts") or 0)), r.get("bizType"), r.get("coin"), r.get("type"),
                     r.get("amount"), r.get("fee"), r.get("balance")] for r in sorted(recs, key=lambda r: int(r.get("ts") or 0))])
    log(f"  Steuer-Schnittstelle: {len(recs)} Buchungen -> {len(spot_rows)} Spot-Trades, "
        f"{len(fut_rows)} Futures-Buchungen, {len(other)} sonstige")
    return spot_rows, fut_rows, other, raw


# ---------- Modus 1: lokaler Server, API-Feld direkt im Rechner ----------

HTML_NAMES = ("index.html", "krypto-steuer-at.html")


def serve(port=8765, open_browser=True, factory=make_exchange):
    import http.server
    import json
    import threading
    import webbrowser

    folder = os.path.dirname(os.path.abspath(__file__))
    html_path = next((os.path.join(folder, n) for n in HTML_NAMES if os.path.exists(os.path.join(folder, n))),
                     os.path.join(folder, HTML_NAMES[0]))

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _local(self):
            host = (self.headers.get("Host") or "").split(":")[0]
            origin = self.headers.get("Origin") or ""
            ok_origin = origin == "" or origin.startswith(("http://127.0.0.1:", "http://localhost:"))
            return host in ("127.0.0.1", "localhost") and ok_origin

        def _send(self, code, body, ctype="application/json; charset=utf-8"):
            data = body if isinstance(body, bytes) else body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if not self._local():
                return self._send(403, "{}")
            if self.path in ("/", "/index.html"):
                if not os.path.exists(html_path):
                    return self._send(404, f"{HTML_NAMES[0]} nicht gefunden. Lege die Datei in denselben Ordner wie das Skript.",
                                      "text/plain; charset=utf-8")
                with open(html_path, "rb") as fh:
                    return self._send(200, fh.read(), "text/html; charset=utf-8")
            if self.path == "/api/ping":
                return self._send(200, '{"ok":true}')
            self._send(404, "{}")

        def do_POST(self):
            if not self._local() or self.path != "/api/export":
                return self._send(403, "{}")
            log = []
            try:
                req = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                exid = req.get("exchange")
                if exid not in NAMES:
                    raise ValueError("Unbekannte Börse")
                ex = factory(exid, req.get("key", ""), req.get("secret", ""), req.get("password", ""))
                syms = [s.strip() for s in (req.get("symbols") or "").split(",") if s.strip()]
                files = export(ex, req.get("since") or f"{dt.date.today().year}-01-01",
                               req.get("until") or dt.date.today().isoformat(), syms, log.append)
                self._send(200, json.dumps({"ok": True, "log": log,
                                            "files": [{"name": n, "text": t, "rows": r} for n, t, r in files]}))
            except ccxt.AuthenticationError:
                self._send(401, json.dumps({"ok": False, "log": log,
                                            "error": "API-Schlüssel abgelehnt. Key, Secret, Passphrase und Leserechte prüfen."}))
            except Exception as e:  # noqa: BLE001
                self._send(500, json.dumps({"ok": False, "log": log, "error": f"{type(e).__name__}: {str(e)[:300]}"}))
            finally:
                req = None  # Schlüssel nicht länger als nötig im Speicher halten

    for p in range(port, port + 20):
        try:
            srv = http.server.ThreadingHTTPServer(("127.0.0.1", p), H)
            break
        except OSError:
            continue
    else:
        sys.exit("Kein freier Port gefunden.")
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"Steuerrechner läuft auf {url}  (nur auf diesem Rechner erreichbar, Beenden mit Strg+C)")
    if open_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nBeendet.")
    return srv


# ---------- Bitget-Steuer-Schnittstelle: ersetzt Spot und Futures durch 12-Monats-Daten ----------

def apply_bitget_tax(files, out, tk, ts, tp, since, until, log=print, factory=None):
    try:
        sp, fu, oth, raw = bitget_tax_export(tk, ts, tp, since, until, log, factory)
    except Exception as e:  # noqa: BLE001
        log(f"  Steuer-Schnittstelle fehlgeschlagen, es bleiben die 90-Tage-Daten: {type(e).__name__}: "
            + re.sub(r'[^\w .,:;()/-]', ' ', str(e))[:200])
        return files, False
    files = [f for f in files if not f[0].endswith(("_spot.csv", "_futures_pnl.csv"))]
    files.append(("Bitget_spot.csv", csv_text(["Timestamp (UTC)", "Spot Pairs", "Direction", "Filled Price",
                  "Filled Quantity", "Filled Value", "Fees", "Fee Currency"], sp), len(sp)))
    files.append(("Bitget_futures_pnl.csv", csv_text(["Contracts", "Closed P&L", "Trade Time", "Margin Coin"], fu), len(fu)))
    ctl = os.path.join(out, "Zur Kontrolle (nicht importieren)")
    os.makedirs(ctl, exist_ok=True)
    with open(os.path.join(ctl, "Bitget_Steuer_Rohdaten.csv"), "w", encoding="utf-8") as fh:
        fh.write(raw)
    with open(os.path.join(ctl, "Bitget_sonstige_Buchungen.csv"), "w", encoding="utf-8") as fh:
        fh.write(csv_text(["Time", "Coin", "Type", "Amount", "Fee", "bizType"], oth))
    log(f"  Spot und Futures stammen jetzt aus der Steuer-Schnittstelle. {len(oth)} Buchungen ohne Zuordnung "
        "liegen im Ordner 'Zur Kontrolle'.")
    return files, True


# ---------- Modus 3: Assistent im Terminal (Starter für Windows und Linux) ----------

VERSION = "2026-12-10l"

_TXT = {
    "de": {
        "title": "Krypto-Export {v}: lädt deine Börsendaten als CSV für den Krypto-Steuerrechner.",
        "safe": "Nur einen API-Schlüssel mit LESERECHTEN verwenden. Gespeichert wird nichts.",
        "which": "Von welcher Börse laden? Nummer eingeben",
        "bad": "Bitte eine Zahl von 1 bis {n} eingeben.",
        "empty": "Das Feld war leer, bitte erneut eingeben.",
        "key": "API-Key von {ex}: ", "sec": "API-Secret (Eingabe bleibt unsichtbar, auch beim Einfügen): ",
        "pw": "API-Passphrase (die du beim Anlegen des Schlüssels festgelegt hast, nicht dein Login-Passwort): ",
        "taxq": "Bitget gibt mit dem normalen Schlüssel nur 90 Tage Trades heraus. Mit einem Tax-Schlüssel "
                "(bitget.com/taxes-api) sind es 12 Monate. Tax-Schlüssel verwenden? [j/N] ",
        "yes": ("j", "ja", "y", "yes"),
        "tk": "Tax-API-Key: ", "ts": "Tax-API-Secret: ", "tp": "Tax-API-Passphrase: ",
        "sym": "Binance liefert Trades nur je Handelspaar. Paare aus Guthaben und Ein-/Auszahlungen werden "
               "automatisch geprüft. Weitere Paare, z. B. PEPE/USDT,SOL/USDC (Enter = keine): ",
        "since": "Ab welchem Datum laden? JJJJ-MM-TT, so früh, dass die Käufe deiner heutigen Bestände dabei sind [{d}]: ",
        "date": "Datum bitte als gültiges JJJJ-MM-TT, nicht in der Zukunft, z. B. 2025-01-01.",
        "beta": "Hinweis: {ex} ist neu und noch nicht mit echten Konten geprüft. Bitte den Bestandsabgleich im Rechner machen.",
        "load": "Lade Daten von {ex} seit {d}. Bei langen Zeiträumen dauert das einige Minuten ...",
        "auth": "{ex} hat den Zugriff abgelehnt. Key, Secret, Passphrase und Leserechte prüfen. Meldung: {m}",
        "net": "Verbindung zu {ex} fehlgeschlagen: {m}",
        "taxfail": "Die Steuer-Schnittstelle hat nicht funktioniert, Spot und Futures enthalten nur 90 Tage.",
        "miss": "Achtung: {k} von 3 Teilen fehlen: {p}.",
        "inc": "Achtung: {n} Zeitfenster wurden nicht vollständig geladen (Details oben). Die Dateien sind unvollständig, später erneut versuchen.",
        "why": {"Leserechte": "fehlende Leserechte", "Netzwerk": "Verbindung fehlgeschlagen", "Fehler": "Fehler der Börse"},
        "done": "Fertig: {n} Zeilen gespeichert in\n  {o}\nZieh die CSV-Dateien jetzt in den Steuerrechner und gleiche die Bestände ab.",
    },
    "en": {
        "title": "Krypto-Export {v}: downloads your exchange data as CSV for the crypto tax calculator.",
        "safe": "Use an API key with READ-ONLY permissions. Nothing is stored.",
        "which": "Which exchange? Enter the number",
        "bad": "Please enter a number from 1 to {n}.",
        "empty": "The field was empty, please enter it again.",
        "key": "API key for {ex}: ", "sec": "API secret (input stays invisible, also when pasting): ",
        "pw": "API passphrase (the one you set when creating the key, not your login password): ",
        "taxq": "With a normal key Bitget only returns 90 days of trades. A tax key (bitget.com/taxes-api) "
                "gives 12 months. Use a tax key? [y/N] ",
        "yes": ("y", "yes", "j", "ja"),
        "tk": "Tax API key: ", "ts": "Tax API secret: ", "tp": "Tax API passphrase: ",
        "sym": "Binance returns trades per trading pair only. Pairs from balances and deposits/withdrawals are "
               "checked automatically. More pairs, e.g. PEPE/USDT,SOL/USDC (Enter = none): ",
        "since": "Load from which date? YYYY-MM-DD, early enough to include the purchases of your current holdings [{d}]: ",
        "date": "Please enter a valid date as YYYY-MM-DD, not in the future, e.g. 2025-01-01.",
        "beta": "Note: {ex} support is new and not yet tested with real accounts. Please reconcile holdings in the calculator.",
        "load": "Loading data from {ex} since {d}. Long periods take a few minutes ...",
        "auth": "{ex} rejected the access. Check key, secret, passphrase and read permissions. Message: {m}",
        "net": "Connection to {ex} failed: {m}",
        "taxfail": "The tax interface did not work, spot and futures only cover 90 days.",
        "miss": "Warning: {k} of 3 parts are missing: {p}.",
        "inc": "Warning: {n} time windows were not loaded completely (details above). The files are incomplete, try again later.",
        "why": {"Leserechte": "missing read permissions", "Netzwerk": "connection failed", "Fehler": "exchange error"},
        "done": "Done: {n} rows saved in\n  {o}\nNow drag the CSV files into the tax calculator and reconcile your holdings.",
    },
}


def ui_lang():
    v = os.environ.get("KRYPTO_LANG") or os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or ""
    if not v and os.name == "nt":
        try:
            import ctypes
            import locale
            v = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(), "")
        except Exception:  # noqa: BLE001
            v = ""
    return "de" if v.lower().startswith("de") else "en"


def downloads_dir():
    home = os.path.expanduser("~")
    cands = []
    if os.name == "nt":
        cands.append(os.path.join(os.environ.get("USERPROFILE", home), "Downloads"))
    else:
        try:
            import subprocess
            r = subprocess.run(["xdg-user-dir", "DOWNLOAD"], capture_output=True, text=True, timeout=3)
            if r.stdout.strip() and r.stdout.strip() != home:
                cands.append(r.stdout.strip())
        except Exception:  # noqa: BLE001
            pass
        cands.append(os.path.join(home, "storage", "downloads"))   # Android/Termux nach termux-setup-storage
    cands += [os.path.join(home, "Downloads"), os.path.join(home, "Download")]
    return next((c for c in cands if os.path.isdir(c)), home)


def open_folder(path):
    try:
        if os.name == "nt":
            os.startfile(path)  # noqa: S606
        else:
            import subprocess
            cmd = "open" if sys.platform == "darwin" else "xdg-open"
            subprocess.Popen([cmd, path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:  # noqa: BLE001
        pass


def wizard(factory=make_exchange, inp=input, secret_inp=getpass.getpass, today=None, out_base=None):
    t = _TXT[ui_lang()]
    today = today or dt.date.today()

    def need(prompt, hidden=False):
        while True:
            v = (secret_inp if hidden else inp)(prompt).strip()
            if v:
                return v
            print(t["empty"])

    print(t["title"].format(v=VERSION))
    print(t["safe"])
    print()
    ids = list(NAMES)
    for i, e in enumerate(ids, 1):
        print(f"  {i}  {NAMES[e]}{' (Beta)' if e in BETA else ''}")
    while True:
        c = inp(f"{t['which']} [1-{len(ids)}]: ").strip()
        if c.isdigit() and 1 <= int(c) <= len(ids):
            exid = ids[int(c) - 1]
            break
        print(t["bad"].format(n=len(ids)))
    name = NAMES[exid]
    key = need(t["key"].format(ex=name))
    sec = need(t["sec"], True)
    pw = need(t["pw"], True) if exid in ("okx", "bitget", "kucoin") else ""
    tax = None
    if exid == "bitget" and inp(t["taxq"]).strip().lower() in t["yes"]:
        tax = (need(t["tk"]), need(t["ts"], True), need(t["tp"], True))
    syms = [x.strip() for x in inp(t["sym"]).split(",") if x.strip()] if exid == "binance" else []
    dflt = f"{today.year - 1}-01-01"
    while True:
        since = inp(t["since"].format(d=dflt)).strip() or dflt
        try:
            if dt.date.fromisoformat(since) <= today:
                break
        except ValueError:
            pass
        print(t["date"])
    out = os.path.join(out_base or downloads_dir(), f"Krypto-Export-{name}-{today.isoformat()}")
    if exid in BETA:
        print(t["beta"].format(ex=name))
    print(t["load"].format(ex=name, d=since))
    try:
        ex = factory(exid, key, sec, pw)
        key = sec = pw = None
        files = export(ex, since, today.isoformat(), syms)
    except ccxt.AuthenticationError as e:
        print(t["auth"].format(ex=name, m=re.sub(r'[^\w .,:;()/-]', ' ', str(e))[:220]))
        return 3
    except ccxt.BaseError as e:
        print(t["net"].format(ex=name, m=f"{type(e).__name__}: {str(e)[:200]}"))
        return 4
    os.makedirs(out, exist_ok=True)
    warn = []
    if tax:
        print("Bitget Steuer-Schnittstelle (12 Monate) ...")
        files, ok = apply_bitget_tax(files, out, *tax, since, today.isoformat(), factory=factory)
        tax = None
        if not ok:
            warn.append(t["taxfail"])
    for n, txt, _ in files:
        with open(os.path.join(out, n), "w", encoding="utf-8", newline="") as fh:
            fh.write(txt)
    if len(files) < 3:
        parts = ", ".join(f"{k} ({t['why'].get(v, v)})" for k, v in PART_FAIL.items()) or "?"
        warn.append(t["miss"].format(k=3 - len(files), p=parts))
    if PROBLEMS:
        warn.append(t["inc"].format(n=len(PROBLEMS)))
    print()
    for w in warn:
        print(w)
    print(t["done"].format(n=sum(r for _, _, r in files), o=out))
    open_folder(out)
    return 5 if (PROBLEMS or len(files) < 3) else 0



# ---------- Modus 4: Umgebungsvariablen (für den Mac-Starter mit Dialogfenstern) ----------

def env_run():
    """Liest EXID, API_KEY, API_SECRET, API_PASSWORD, SINCE, OUTDIR, SYMBOLS und TAX_* aus der Umgebung.
    Meldet AUTHFAIL, NETFAIL, TAXFAIL und TOTAL als eigene Zeilen, die der Starter auswertet."""
    env = os.environ
    out = env["OUTDIR"]
    today = dt.date.today().isoformat()
    try:
        ex = make_exchange(env["EXID"], env.get("API_KEY", ""), env.get("API_SECRET", ""), env.get("API_PASSWORD", ""))
        for k in ("API_KEY", "API_SECRET", "API_PASSWORD"):
            env.pop(k, None)
        if ex.id in BETA:
            print(f"Hinweis: {NAMES.get(ex.id)} ist neu und noch nicht mit echten Konten geprüft. "
                  "Bitte Bestandsabgleich im Rechner machen.")
        syms = [x.strip() for x in env.get("SYMBOLS", "").split(",") if x.strip()]
        files = export(ex, env["SINCE"], today, syms)
    except ccxt.AuthenticationError as e:
        print("AUTHFAIL " + re.sub(r'[^\w .,:;()/-]', ' ', str(e))[:220])
        return 3
    except ccxt.BaseError as e:
        print(f"NETFAIL {type(e).__name__}: {str(e)[:200]}")
        return 4
    os.makedirs(out, exist_ok=True)          # Ordner erst anlegen, wenn der Abruf geklappt hat
    tk = env.pop("TAX_KEY", "")
    if tk:
        print("Bitget Steuer-Schnittstelle (12 Monate) ...")
        files, ok = apply_bitget_tax(files, out, tk, env.pop("TAX_SECRET", ""), env.pop("TAX_PASSWORD", ""),
                                     env["SINCE"], today)
        if not ok:
            print("TAXFAIL")
    for n, txt, _ in files:
        with open(os.path.join(out, n), "w", encoding="utf-8", newline="") as fh:
            fh.write(txt)
    if PROBLEMS:
        print("INCOMPLETE", len(PROBLEMS))
    for part, why in PART_FAIL.items():
        print("PARTFAIL", part, why)
    print("TOTAL", sum(r for _, _, r in files), len(files))
    return 0


# ---------- Modus 2: Kommandozeile, schreibt CSV-Dateien ----------

def main(argv=None, exchange=None):
    ap = argparse.ArgumentParser(description="Börsen-Export für den Krypto-Steuerrechner. "
                                             "Ohne --exchange startet der Rechner im Browser mit API-Feld.")
    ap.add_argument("--exchange", choices=sorted(NAMES))
    ap.add_argument("--since", default=f"{dt.date.today().year}-01-01")
    ap.add_argument("--until", default=dt.date.today().isoformat())
    ap.add_argument("--symbols", default="")
    ap.add_argument("--out", default=".")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--tax", action="store_true",
                    help="Nur Bitget: zusätzlich die Steuer-Schnittstelle mit Tax-Schlüssel nutzen (12 statt 90 Tage)")
    ap.add_argument("--assistent", "--wizard", action="store_true",
                    help="Geführte Abfrage im Terminal, speichert die CSV-Dateien im Download-Ordner")
    ap.add_argument("--env", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--version", action="store_true", help="Version anzeigen")
    a = ap.parse_args(argv)
    if a.version:
        print(VERSION)
        return 0
    if a.env:
        return env_run()
    if a.assistent:
        return wizard()
    if exchange is None and not a.exchange:
        return serve(a.port)
    if exchange is None:
        key = os.environ.get("API_KEY") or getpass.getpass("API-Key (nur Lesen): ")
        secret = os.environ.get("API_SECRET") or getpass.getpass("API-Secret: ")
        password = os.environ.get("API_PASSWORD") or (
            getpass.getpass("API-Passphrase: ") if a.exchange in ("okx", "bitget", "kucoin") else "")
        exchange = make_exchange(a.exchange, key, secret, password)
    os.makedirs(a.out, exist_ok=True)
    symbols = [s.strip() for s in a.symbols.split(",") if s.strip()]
    try:
        files = export(exchange, a.since, a.until, symbols)
    except ccxt.AuthenticationError:
        sys.exit("API-Schlüssel abgelehnt. Prüfe Key, Secret, Passphrase und die Leserechte.")
    if a.tax and a.exchange == "bitget":
        print("Bitget Steuer-Schnittstelle (12 Monate) ...")
        files, _ = apply_bitget_tax(
            files, a.out,
            os.environ.get("TAX_KEY") or getpass.getpass("Tax-API-Key (Typ TAX): "),
            os.environ.get("TAX_SECRET") or getpass.getpass("Tax-API-Secret: "),
            os.environ.get("TAX_PASSWORD") or getpass.getpass("Tax-API-Passphrase: "), a.since, a.until)
    for name, text, _ in files:
        with open(os.path.join(a.out, name), "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
    print("Fertig. Die CSV-Dateien jetzt in den Steuerrechner ziehen und die Bestände abgleichen.")


if __name__ == "__main__":
    r = main()
    sys.exit(r if isinstance(r, int) else 0)
