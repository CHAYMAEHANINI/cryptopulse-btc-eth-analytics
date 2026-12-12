# Setup & usage

## Prerequisites
- Python 3.9+
- Microsoft SQL Server (Express is fine) reachable from your machine
- [ODBC Driver 17 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server)
- Power BI Desktop (Windows)

## 1. Create the database and table
Run in SSMS or `sqlcmd`, in order:
```
sql/01_create_database.sql
sql/02_create_table_crypto_prices.sql
```

## 2. Install Python dependencies
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

## 3. Configure the connection
Copy `.env.example` to `.env` and set at least:
```
DB_SERVER=YOUR_SERVER_NAME        # e.g. localhost\SQLEXPRESS
DB_NAME=CryptoDB
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_USER=                          # empty = Windows authentication
DB_PASSWORD=
```
Other optional settings: `CRYPTO_SYMBOLS`, `CRYPTO_PERIOD`, `CRYPTO_INTERVAL`.

## 4. Run the pipeline
**Option A – standalone** (simple, no Docker):
```bash
python src/etl_crypto_pipeline.py
```
It loads once immediately, then every hour at minute :01. Keep the terminal open.

**Option B – Apache Airflow in Docker** (recommended): see [airflow.md](airflow.md).

**Run the tests:**
```bash
pip install -r requirements-dev.txt
pytest
```

## 5. Open the dashboard
Open `dashboard/CryptoPulse_BTC_ETH_Technical_Dashboard.pbix`, then
*Transform data → Data source settings* and point it to your SQL Server instance, then *Refresh*.

## Troubleshooting
| Symptom | Fix |
|---|---|
| `Data source name not found` | Install ODBC Driver 17 or change `DRIVER` |
| Login failed | Your Windows user needs rights on `CryptoDB` |
| Empty dataframe | Yahoo rate limit / network issue; retry later |
| Power BI shows old data | Click *Refresh* (Import mode) |
