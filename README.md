# Binance Futures Testnet Trading Bot

A Python command-line tool that places MARKET, LIMIT and STOP_MARKET orders on the Binance USDT-M Futures **testnet**.

![Python](https://img.shields.io/badge/python-3.8%2B-blue) ![Binance](https://img.shields.io/badge/Binance-Futures%20Testnet-yellow)

> **Testnet only.** The client is created with `testnet=True` and there is no flag or setting to switch to the live exchange. Orders go to Binance's futures testnet and use test funds, not real money.

## Overview

You run one command per order. The CLI checks your input, sends the order to the Binance Futures testnet through the [`python-binance`](https://github.com/sammchardy/python-binance) library, prints a summary of the API response, and writes a detailed log to `logs/logs.log`.

It is a simple order-placement tool. It does not run trading strategies, generate signals, track positions or report profit and loss.

## Features

- **Order types:** MARKET, LIMIT (sent with time-in-force `GTC`) and STOP_MARKET
- **Both sides:** BUY and SELL
- **Input validation before any API call:**
  - the symbol must be 6 to 8 letters or digits (it is converted to uppercase)
  - quantity and prices must be numbers between 0.0001 and 1,000,000
  - LIMIT orders need `--price` and STOP_MARKET orders need `--stop-price`
- **Credentials from environment:** API key and secret are read from a `.env` file with `python-dotenv`
- **Logging:** DEBUG and above go to a rotating file (`logs/logs.log`, 10 MB x 5 backups) and INFO and above go to the console
- **Error handling:** validation, API and unexpected errors are caught, printed and logged, and the process exits with code 1 (0 on success)

## Tech stack

- Python 3.8+
- [python-binance](https://pypi.org/project/python-binance/) 1.0.17 (Binance Futures API client)
- [python-dotenv](https://pypi.org/project/python-dotenv/) (loads `.env`)
- `argparse` and `logging` from the standard library

## How it works

1. `bot/cli.py` parses the arguments with `argparse`.
2. `bot/validators.py` checks the symbol, side, order type, quantity and prices.
3. `bot/client.py` loads `BINANCE_API_KEY` and `BINANCE_API_SECRET`, creates a `python-binance` `Client` with `testnet=True`, and calls `futures_create_order`.
4. `bot/orders.py` picks the right order method for the order type and formats the response (order ID, status, executed quantity, average price and so on).
5. `bot/logging_config.py` sets up the file and console loggers used by every module.

## Getting started

### Prerequisites

- Python 3.8 or newer
- A Binance Futures testnet account and API key/secret: <https://testnet.binancefuture.com>

### Install

```bash
git clone https://github.com/ISHANT57/trading-bot-binance.git
cd trading-bot-binance

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

You can also run `bash setup.sh` (Linux/macOS) or `setup.bat` (Windows). These create the virtual environment, install dependencies and copy `.env.example` to `.env`.

### Configure

Copy `.env.example` to `.env` and fill in your **testnet** credentials:

```bash
cp .env.example .env
```

| Variable | Description |
|----------|-------------|
| `BINANCE_API_KEY` | Binance Futures testnet API key |
| `BINANCE_API_SECRET` | Binance Futures testnet API secret |

`.env` is listed in `.gitignore`. Do not commit it.

### Run

Run commands from the repository root so that logs are written to `./logs/`.

```bash
python -m bot --help
```

```bash
python -m bot --symbol <SYMBOL> --side <BUY|SELL> --type <MARKET|LIMIT|STOP_MARKET> \
              --quantity <QTY> [--price <PRICE>] [--stop-price <STOP_PRICE>] [-v]
```

| Argument | Required | Description |
|----------|----------|-------------|
| `--symbol` | yes | Trading pair, e.g. `BTCUSDT` |
| `--side` | yes | `BUY` or `SELL` (uppercase) |
| `--type` | yes | `MARKET`, `LIMIT` or `STOP_MARKET` (uppercase) |
| `--quantity` | yes | Order quantity |
| `--price` | LIMIT only | Limit price |
| `--stop-price` | STOP_MARKET only | Trigger price |
| `-v`, `--verbose` | no | Accepted by the parser but not used yet |

Examples:

```bash
# Market buy
python -m bot --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

# Limit sell
python -m bot --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 2300.50

# Stop-market buy
python -m bot --symbol BNBUSDT --side BUY --type STOP_MARKET --quantity 1 --stop-price 300
```

The input checks are basic. Binance still applies each symbol's own rules (minimum quantity, tick size, minimum notional), and orders that break them are rejected with an API error.

## Logs

- `logs/logs.log` is created when the bot runs. It is git-ignored and rotates at 10 MB.
- `logs/sample_market.log`, `logs/sample_limit.log` and `logs/sample_stop_market.log` are committed example logs that show what a run looks like.

## Project structure

```
bot/
  __main__.py        # lets you run "python -m bot"
  cli.py             # argument parsing and main flow
  client.py          # python-binance wrapper (testnet)
  orders.py          # order creation and response formatting
  validators.py      # input validation
  logging_config.py  # file + console logging
logs/                # sample logs; runtime log is written here
.env.example         # template for credentials
requirements.txt
setup.sh / setup.bat # optional setup scripts
```

## Disclaimer

This is an educational project, built and tested only against the Binance Futures testnet. It is not financial advice, and nothing here suggests the code will make money. Futures trading with real funds carries a high risk of loss. If you change this code to use live API keys or endpoints, you do so at your own risk.
