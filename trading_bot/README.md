# Trading Bot — Binance Futures Testnet (USDT-M)

A small, structured Python CLI app that places MARKET and LIMIT orders on
Binance Futures Testnet, with input validation, logging, and clean
error handling.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py         # Binance client wrapper (API layer)
    orders.py          # order placement + response printing
    validators.py       # input validation
    logging_config.py   # logging setup
  cli.py                # CLI entry point (command layer)
  requirements.txt
  README.md
  trading_bot.log       # created on first run
```

## Setup

1. **Create a Binance Futures Testnet account** at
   https://testnet.binancefuture.com and generate an API key + secret
   from the testnet dashboard.

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set your testnet credentials as environment variables** (never
   hardcode these or commit them):
   ```bash
   export BINANCE_TESTNET_API_KEY="your_testnet_api_key"
   export BINANCE_TESTNET_API_SECRET="your_testnet_api_secret"
   ```
   On Windows (PowerShell):
   ```powershell
   $env:BINANCE_TESTNET_API_KEY="your_testnet_api_key"
   $env:BINANCE_TESTNET_API_SECRET="your_testnet_api_secret"
   ```

## How to Run

**Market order:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Limit order:**
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
```

On success, the CLI prints the order request summary, the API response
(order ID, status, executed quantity, average price if available), and a
`[SUCCESS]` message. On failure (bad input, API rejection, network
issue), it prints a `[FAILED]` message with the reason and exits with a
non-zero status code.

All requests, responses, and errors are also written to `trading_bot.log`
in the project root (rotates at 2MB, keeps 3 backups).

## Assumptions

- Only USDT-M Futures Testnet is targeted (not Coin-M or Spot).
- `python-binance`'s `Client(..., testnet=True)` is used, with
  `FUTURES_URL` explicitly pinned to the testnet host as an extra
  safeguard against accidentally hitting the live endpoint.
- Quantity/price are validated as positive decimal numbers; exchange-side
  rules (lot size, tick size, min notional) are enforced by Binance and
  surfaced back to the user as API error messages rather than
  re-implemented client-side, to avoid drift from the exchange's live
  filters.
- Credentials are read only from environment variables, never from
  CLI args or hardcoded values, to avoid leaking secrets in shell
  history or version control.

## Bonus Ideas Not Implemented

Left out to keep the core submission focused and testable; happy to add
a Stop-Limit order type or a richer interactive CLI menu on request.
