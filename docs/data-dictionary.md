# Data dictionary — `dbo.crypto_prices`

Grain: **one row per symbol per hourly candle**. Primary key: `(symbol, date)`.

| Column | Type | Description |
|---|---|---|
| `symbol` | VARCHAR(20) | Ticker, e.g. `BTC-USD`, `ETH-USD` |
| `date` | DATETIME2(0) | Candle open time, UTC |
| `open` / `high` / `low` / `close` | FLOAT | OHLC prices in USD |
| `volume` | FLOAT | Traded volume during the candle |
| `rsi` | FLOAT | RSI(14), Wilder smoothing (NULL for the first 14 candles) |
| `macd` | FLOAT | EMA12 − EMA26 |
| `macd_signal` | FLOAT | EMA9 of `macd` |
| `macd_hist` | FLOAT | `macd` − `macd_signal` |

`stg_crypto` is a temporary staging table created and dropped at each run.
