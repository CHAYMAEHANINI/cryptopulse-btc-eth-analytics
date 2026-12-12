# CryptoPulse — BTC & ETH Technical Analysis Pipeline

> An end-to-end data project: hourly crypto prices are extracted with **Python**, enriched with **RSI & MACD** indicators, loaded idempotently into **SQL Server**, and visualised in an interactive **Power BI** dashboard.

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-CC2927?logo=microsoftsqlserver&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?logo=powerbi&logoColor=black)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

![Dashboard preview](assets/screenshots/dashboard.png)
<!-- Add a screenshot of the dashboard at assets/screenshots/dashboard.png -->

## Table of contents
1. [Project overview](#project-overview)
2. [Architecture](#architecture)
3. [Features](#features)
4. [Tech stack](#tech-stack)
5. [Repository structure](#repository-structure)
6. [Quick start](#quick-start)
7. [Technical indicators](#technical-indicators)
8. [Dashboard](#dashboard)
9. [Documentation](#documentation)
10. [Roadmap](#roadmap)
11. [Author](#author)

## Project overview
Crypto markets never close, so monitoring them requires fresh data and reliable indicators. This project automates the whole chain:

1. **Extract** 30 days of hourly OHLCV candles for BTC-USD and ETH-USD from Yahoo Finance.
2. **Transform**: compute RSI(14) and MACD(12, 26, 9) per symbol.
3. **Load** into SQL Server with a staging table + `MERGE` (upsert), so reruns never duplicate data.
4. **Visualise** price, RSI, MACD and KPI cards in Power BI, filtered by coin.
5. **Automate**: the pipeline refreshes itself every hour.

## Architecture
```mermaid
flowchart LR
    A[Yahoo Finance] --> B[Extract<br/>yfinance]
    B --> C[Transform<br/>RSI · MACD]
    C --> D[(stg_crypto)]
    D -->|MERGE| E[(SQL Server<br/>crypto_prices)]
    E --> F[Power BI]
    S[schedule · hourly] -.-> B
```
Details in [docs/architecture.md](docs/architecture.md).

## Features
- Hourly candles for multiple symbols (easily extendable).
- Wilder-smoothed **RSI** and full **MACD** (line, signal, histogram).
- **Idempotent upsert** with `MERGE` inside a single transaction.
- Automatic hourly scheduling with error handling.
- Dashboard with symbol slicer, 5 KPI cards, price / RSI / MACD charts.

## Tech stack
| Area | Tools |
|---|---|
| Language | Python 3.9+ |
| Libraries | pandas, yfinance, SQLAlchemy, pyodbc, schedule |
| Database | Microsoft SQL Server (T-SQL) |
| BI | Power BI Desktop (DAX measures) |

## Repository structure
```
cryptopulse-btc-eth-analytics/
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── src/
│   └── etl_crypto_pipeline.py        # Extract → Transform → Load + scheduler
├── sql/
│   ├── 01_create_database.sql
│   ├── 02_create_table_crypto_prices.sql
│   └── 03_sample_queries.sql
├── dashboard/
│   └── CryptoPulse_BTC_ETH_Technical_Dashboard.pbix
├── docs/
│   ├── architecture.md
│   ├── data-dictionary.md
│   ├── indicators.md
│   ├── dashboard.md
│   ├── setup.md
│   └── roadmap.md
└── assets/
    └── screenshots/                  # dashboard screenshots for the README
```

## Quick start
```bash
git clone https://github.com/<your-username>/cryptopulse-btc-eth-analytics.git
cd cryptopulse-btc-eth-analytics

python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt

# 1. Run sql/01 and sql/02 in SSMS
# 2. Set SERVER in src/etl_crypto_pipeline.py
python src/etl_crypto_pipeline.py
# 3. Open dashboard/*.pbix, point it to your server, Refresh
```
Full guide: [docs/setup.md](docs/setup.md).

## Technical indicators
| Indicator | Parameters | Use |
|---|---|---|
| RSI | 14, Wilder | ≥ 70 overbought, ≤ 30 oversold |
| MACD | 12, 26, 9 | Signal-line crossovers show momentum shifts |

Formulas in [docs/indicators.md](docs/indicators.md).

## Dashboard
One 1920×1080 page: coin slicer, KPIs (**Dernier Prix**, **Variation 24h %**, **Signal RSI**, **Nombre de lignes**, **Dernière mise à jour**), a price line chart, an RSI line chart and a MACD combo chart. See [docs/dashboard.md](docs/dashboard.md).

## Documentation
- [Architecture](docs/architecture.md)
- [Data dictionary](docs/data-dictionary.md)
- [Technical indicators](docs/indicators.md)
- [Dashboard](docs/dashboard.md)
- [Setup & troubleshooting](docs/setup.md)
- [Roadmap](docs/roadmap.md)

## Roadmap
More symbols, Bollinger Bands/moving averages, `.env` configuration, logging, Docker, Power BI Service scheduled refresh. See [docs/roadmap.md](docs/roadmap.md).

> **Disclaimer**: educational project. Nothing here is financial advice.

## Author
**Chaymae Hanini** — Data / BI project (Atelier BTC).  
Connect with me on [LinkedIn](https://www.linkedin.com/) · [GitHub](https://github.com/).

## License
Released under the [MIT License](LICENSE).
