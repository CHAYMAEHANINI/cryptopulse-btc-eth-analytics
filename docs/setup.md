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
Edit the configuration block at the top of `src/etl_crypto_pipeline.py`:
```python
SYMBOLS  = ["BTC-USD", "ETH-USD"]
PERIOD   = "30d"
INTERVAL = "1h"
SERVER   = r"YOUR_SERVER_NAME"      # e.g. localhost\SQLEXPRESS
DATABASE = "CryptoDB"
DRIVER   = "ODBC Driver 17 for SQL Server"
```
Authentication is Windows (`Trusted_Connection=yes`).

## 4. Run the pipeline
```bash
python src/etl_crypto_pipeline.py
```
It loads once immediately, then every hour at minute :01. Keep the terminal open (or run it with Windows Task Scheduler / a service).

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
