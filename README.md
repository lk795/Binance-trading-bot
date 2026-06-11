# trading_bot

Python 3 command-line trading bot for Binance Futures Testnet.

## Setup

1. Create Binance Futures Testnet API credentials at https://testnet.binancefuture.com.
2. Install dependencies:

```powershell
cd trading_bot
pip install -r requirements.txt
```

3. Set API credentials:

```powershell
$env:BINANCE_API_KEY = "your_testnet_api_key"
$env:BINANCE_API_SECRET = "your_testnet_api_secret"
```

## Run

Market order:

```powershell
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001
```

Limit order:

```powershell
python cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 65000
```

The CLI prints an order request summary before placing the order, then prints `orderId`, `status`, `executedQty`, and `avgPrice` from the response.

Logs are written to `logs/trading_bot.log`. File logs include DEBUG messages. Console logs show INFO and higher.

## Assumptions

- This project targets Binance USDT-M Futures Testnet at `https://testnet.binancefuture.com`.
- API key and secret are read from `BINANCE_API_KEY` and `BINANCE_API_SECRET`.
- `--price` is required for LIMIT orders and not accepted for MARKET orders.
- LIMIT orders use `GTC` time in force.
- Orders request `RESULT` responses so the CLI can print execution details.

