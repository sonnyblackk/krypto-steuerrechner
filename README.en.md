# Crypto Tax Calculator for Austria and Germany

[Deutsche Version](README.md)

Free, open-source calculator for tax on crypto gains under **Austrian and German tax law**. It reads the exports of **Bybit, OKX, Bitget and BingX** (Binance, Kraken, KuCoin and Gate as beta via the API): spot trades, futures results, deposits and withdrawals. Everything runs locally on your device. There is no server, no account and no data sharing. I built this tool for myself. If you're cooking for one, you might as well set the table for more.

> **Not tax advice.** The calculator helps you prepare. Check the results and ask a tax adviser if in doubt. Use at your own risk, without warranty. See [Disclaimer](#disclaimer). It only covers Austria and Germany; other countries' rules are not implemented.

**Open the calculator:** https://sonnyblackk.github.io/krypto-steuerrechner/ (switch to English with **EN** at the top right)

**Status: beta.** Tested with test cases, not yet widely with real exchange data. Please cross-check the results, especially the holdings reconciliation in the report. Not covered: DeFi, NFTs, holdings acquired before 1 March 2021 (Austria).

## What it does

| | Austria | Germany |
|---|---|---|
| Method | moving average price per coin and exchange, optionally across all exchanges combined | FIFO per wallet |
| Crypto gains against euros | 27.5 % special rate | § 23 EStG, tax-free after 1 year holding, exemption limit 1,000 € |
| Crypto-to-crypto swap | tax-neutral | taxable, holding period restarts |
| Futures and perpetuals | progressive rate, code 857, not offset against crypto losses | forward transactions, 25 % plus solidarity surcharge and church tax if applicable |
| Staking and rewards | Staking and airdrops: acquisition cost 0 €, taxed only on sale. Lending and interest: current income, 27.5 %, code 172 | § 22 No. 3, exemption limit 256 € |
| Filling aid | Beilage E1kv codes 174, 176, 857 | Anlage SO, Anlage KAP |

Also: automatic detection of raw Bitget, OKX and BingX exports (also as ZIP), automatic transfer detection between exchanges, holdings reconciliation, holding-period tracker, sale simulator, tax report and **proof of source of funds** as PDF, plus a **holdings statement at a chosen date** with all open acquisition lots for Germany. A separate mode for the proof of source of funds only, without tax settings: [sonnyblackk.github.io/krypto-steuerrechner/#mh](https://sonnyblackk.github.io/krypto-steuerrechner/#mh).

## Quick start

1. **Data export (easiest):** request the data export from your exchange and drag the downloaded ZIP file into the calculator unchanged. The guide buttons in the calculator show where to find it for each exchange.
2. **API (Mac):** download `Krypto-Export-Mac.zip` from [Releases](../../releases/latest), unzip, open `Krypto-Export.command`.
3. **API (Windows):** install Python 3.9+ from python.org (tick "Add python.exe to PATH"), download and unzip `Krypto-Export-Windows.zip`, double-click `Krypto-Export-Windows.bat`.
4. **API (Linux):** download and unzip `Krypto-Export-Linux.zip`, run `bash Krypto-Export-Linux.sh`.

The API launchers ask in English if your system language is not German. Use an API key with **read-only permissions**. The CSV files land in your Downloads folder; drag them into the calculator.

Detailed guides are in German in [`docs/`](docs/). Browser translation works well for them.

## Security

- Read-only API keys only. Never enable trading or withdrawals.
- Never share your secret or passphrase, not even with "support".
- **No contact by direct message.** I never message anyone privately and offer no support by DM, on Telegram or anywhere else. Anyone claiming to be the developer and offering or asking for help or keys is a scammer. Report bugs only as an [issue](../../issues).
- Download only from this repository's release page and compare the SHA-256 checksum: [SICHERHEIT.md](SICHERHEIT.md).
- The code is open: every file can be read in a text editor.

## Support

The project is free. If you want to support it voluntarily: [ko-fi.com/sonnyblackk](https://ko-fi.com/sonnyblackk). A donation is a tip with nothing in return: it gives no claim to support, advice, bug fixes or new features. Questions about your own tax case belong with a tax adviser.

## Disclaimer

The Crypto Tax Calculator and the Krypto-Export program are provided free of charge and without warranty.

- **Not tax advice.** The program is a general calculation tool. It does not replace tax advice and gives no advice on individual cases. Comments in issues, discussions or chat groups are not advice on your tax case either.
- **Check it yourself.** Check results, filling aid and reports yourself before filing, or have them checked by a tax adviser. Whoever files the return is responsible for it.
- **Completeness.** The result is only as good as the imported data. Missing or duplicate exports, wrong rates or changed law can lead to wrong figures. What is not covered is listed in the calculation rules.
- **Liability.** Liability exists only for intent and gross negligence, as far as the law allows.
- **Known bugs** are published in the repository and fixed as soon as possible.

## Legal notice and privacy

Legal notice (Section 25 Austrian Media Act), disclaimer and privacy policy: [Legal notice & privacy](https://sonnyblackk.github.io/krypto-steuerrechner/offenlegung.html)

## Licence

GPL-3.0. Free to use; changes must stay open source.
