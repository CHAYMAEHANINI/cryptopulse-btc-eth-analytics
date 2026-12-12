# Architecture

```mermaid
flowchart LR
    A[Yahoo Finance<br/>via yfinance] -->|1h candles, last 30 days| B[Extract<br/>fetch&#40;&#41;]
    B --> C[Transform<br/>add_indicators&#40;&#41;<br/>RSI · MACD]
    C -->|to_sql| D[(stg_crypto<br/>staging table)]
    D -->|MERGE upsert| E[(dbo.crypto_prices<br/>SQL Server · CryptoDB)]
    E -->|Import / DirectQuery| F[Power BI dashboard]
    S[schedule<br/>every hour at :01] -.-> B
```

## Components

| Layer | Technology | File |
|---|---|---|
| Source | Yahoo Finance (`yfinance`) | – |
| ETL | Python, pandas, SQLAlchemy, pyodbc | `src/etl_crypto_pipeline.py` |
| Storage | Microsoft SQL Server (`CryptoDB`) | `sql/` |
| Orchestration | `schedule` library (in-process loop) | `src/etl_crypto_pipeline.py` |
| Visualisation | Power BI Desktop | `dashboard/CryptoPulse_BTC_ETH_Technical_Dashboard.pbix` |

## Pipeline steps in detail

### 1. Extract — `fetch(symbol)`
- Downloads **30 days of hourly candles** (`PERIOD="30d"`, `INTERVAL="1h"`) for each symbol in `SYMBOLS` (`BTC-USD`, `ETH-USD`).
- 30 days (~720 candles) is enough warm-up for RSI(14) and MACD(12, 26, 9).
- `auto_adjust=False` keeps raw prices.
- Handles the multi-level column index returned by recent `yfinance` versions.
- Normalises column names to `symbol, date, open, high, low, close, volume`.
- Converts timestamps to **timezone-naive UTC** so SQL Server `DATETIME2` accepts them.

### 2. Transform — `add_indicators(df)`
- Sorts by date, then computes (see [indicators.md](indicators.md)):
  - **RSI (14)** with Wilder smoothing (`ewm(alpha=1/14)`).
  - **MACD (12, 26, 9)**: line, signal line, histogram.

### 3. Load — `load_to_sql(df)`
- Drops rows without a `close` price.
- Writes the batch to a staging table `stg_crypto` (`if_exists="replace"`).
- Runs a **`MERGE`** on the key `(symbol, date)`: existing candles are **updated** (the latest candle is still forming and indicators shift), new candles are **inserted**.
- Drops the staging table. Everything runs in **one transaction** (`engine.begin()`), so a failure leaves the target table untouched.
- `fast_executemany=True` speeds up bulk inserts.

### 4. Orchestration — `job()`
- Runs once at start-up, then every hour at minute `:01` (just after each candle closes).
- Errors are caught and printed, so a temporary network failure does not stop the scheduler.

## Why this design
- **Idempotent**: re-running the job never creates duplicates (MERGE on a primary key).
- **Self-healing**: each run re-fetches 30 days, so missed runs are back-filled automatically.
- **Indicators computed once, stored in the database**: Power BI only visualises; no heavy logic duplicated in DAX.
