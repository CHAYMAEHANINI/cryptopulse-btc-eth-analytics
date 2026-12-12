# Architecture

```mermaid
flowchart LR
    Y[Yahoo Finance<br/>via yfinance] --> E1
    subgraph AF["Apache Airflow · DAG cryptopulse_hourly · every hour at :01"]
        E1["extract_transform<br/>BTC-USD"] --> L[load_to_warehouse]
        E2["extract_transform<br/>ETH-USD"] --> L
        L --> Q[check_quality]
    end
    Y --> E2
    L -->|stage + MERGE| DB[(SQL Server<br/>CryptoDB.dbo.crypto_prices)]
    Q -.->|reads| DB
    DB --> PBI[Power BI dashboard]
```

## Components

| Layer | Technology | Location |
|---|---|---|
| Source | Yahoo Finance (`yfinance`) | – |
| ETL code | Python package `cryptopulse` (pandas, SQLAlchemy, pyodbc) | `src/cryptopulse/` |
| Orchestration | Apache Airflow 2.10 (LocalExecutor, Postgres metadata DB) in Docker | `dags/`, `docker/`, `docker-compose.yml` |
| Storage | Microsoft SQL Server (`CryptoDB`) | `sql/` |
| Visualisation | Power BI Desktop | `dashboard/` |
| Tests | pytest | `tests/` |

## Code layout (`src/cryptopulse/`)

| Module | Responsibility |
|---|---|
| `config.py` | Settings from environment variables / `.env`; SQL connection (Windows or SQL authentication) |
| `extract.py` | `fetch(symbol)` – hourly OHLCV from Yahoo Finance |
| `transform.py` | `add_indicators(df)` – RSI(14) and MACD(12, 26, 9) |
| `load.py` | `load_to_sql(df)` – staging table + `MERGE`, one transaction |
| `quality.py` | Post-load checks (rows, freshness, NULLs, RSI range) |
| `pipeline.py` | `run_once()` – whole ETL in a single process (standalone mode) |

The DAG only wires these functions together; business logic lives in the package so it can be unit-tested and reused without Airflow.

## Pipeline steps in detail

### 1. Extract
- 30 days of hourly candles (`CRYPTO_PERIOD=30d`, `CRYPTO_INTERVAL=1h`) per symbol: enough warm-up for RSI(14) and MACD(12, 26, 9).
- Raw prices (`auto_adjust=False`), column names normalised, timestamps converted to timezone-naive UTC for `DATETIME2`.

### 2. Transform
RSI (Wilder smoothing) and MACD (line, signal, histogram), computed per symbol. See [indicators.md](indicators.md).

### 3. Load
Rows without a close price are dropped, the batch goes to `stg_crypto`, a `MERGE` on `(symbol, date)` updates existing candles (the latest one is still forming) and inserts new ones, then the staging table is dropped. All in one transaction: a failure leaves the target table untouched.

### 4. Quality checks
Run as a separate Airflow task so a bad load is visible as a failed run.

### 5. Orchestration
See [airflow.md](airflow.md).

## Why this design
- **Idempotent**: re-running never duplicates rows (MERGE on a primary key).
- **Self-healing**: each run re-fetches 30 days, so missed runs are back-filled automatically.
- **Observable**: retries, logs, task durations and failures are visible in the Airflow UI.
- **Testable**: transform and quality logic are pure functions covered by pytest.
- **Indicators stored in the database**: Power BI only visualises; no heavy logic duplicated in DAX.
