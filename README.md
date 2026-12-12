<div align="center">

# CryptoPulse — BTC & ETH Technical Analysis Pipeline

> An end-to-end data project: hourly crypto prices are extracted with **Python**, enriched with **RSI & MACD**, loaded idempotently into **SQL Server**, orchestrated by **Apache Airflow** (Docker) and visualised in an interactive **Power BI** dashboard.

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Airflow](https://img.shields.io/badge/Airflow-2.10-017CEE?logo=apacheairflow&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-CC2927?logo=microsoftsqlserver&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?logo=powerbi&logoColor=black)
![License](https://img.shields.io/badge/license-MIT-green)
</div>
<p align="center">
  <img src="assets/screenshots/dashboard.png" alt="Dashboard" width="900">
</p>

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
Crypto markets never close, so monitoring them needs fresh data and reliable indicators. This project automates the whole chain:

1. **Extract** 30 days of hourly OHLCV candles for BTC-USD and ETH-USD from Yahoo Finance.
2. **Transform**: compute RSI(14) and MACD(12, 26, 9) per symbol.
3. **Load** into SQL Server with a staging table + `MERGE` (upsert), so reruns never duplicate data.
4. **Validate**: automated data-quality checks (rows, freshness, NULLs, RSI range).
5. **Orchestrate**: an Airflow DAG runs everything every hour with retries and monitoring.
6. **Visualise** price, RSI, MACD and KPI cards in Power BI, filtered by coin.

## Architecture
```mermaid
flowchart LR
    Y[Yahoo Finance] --> E1
    subgraph AF["Airflow DAG · hourly"]
        E1["extract_transform<br/>BTC-USD"] --> L[load_to_warehouse]
        E2["extract_transform<br/>ETH-USD"] --> L
        L --> Q[check_quality]
    end
    Y --> E2
    L -->|MERGE| DB[(SQL Server<br/>crypto_prices)]
    DB --> PBI[Power BI]
```
Details in [docs/architecture.md](docs/architecture.md) and [docs/airflow.md](docs/airflow.md).

## Features
- Hourly candles for multiple symbols (set `CRYPTO_SYMBOLS`, no code change).
- Wilder-smoothed **RSI** and full **MACD** (line, signal, histogram).
- **Idempotent upsert** with `MERGE` inside a single transaction.
- **Airflow orchestration**: dynamic task mapping per symbol, retries with exponential back-off, quality gate task.
- Fully **containerised** (Airflow + Postgres), configuration through environment variables.
- **Unit tests** for indicators and data-quality rules.
- Power BI dashboard with symbol slicer, 5 KPI cards, price / RSI / MACD charts.

## Tech stack
| Area | Tools |
|---|---|
| Language | Python 3.9+ |
| Libraries | pandas, yfinance, SQLAlchemy, pyodbc |
| Orchestration | Apache Airflow 2.10, Docker Compose, PostgreSQL (metadata) |
| Database | Microsoft SQL Server (T-SQL) |
| BI | Power BI Desktop (DAX measures) |
| Quality | pytest |

## Repository structure
```
cryptopulse-btc-eth-analytics/
├── README.md
├── LICENSE
├── .env.example                      # configuration template (copy to .env)
├── .gitignore
├── docker-compose.yml                # Airflow + Postgres
├── docker/
│   └── Dockerfile                    # Airflow image + ODBC driver + yfinance/pyodbc
├── requirements.txt
├── requirements-dev.txt
├── requirements-airflow.txt
├── pytest.ini
├── dags/
│   └── cryptopulse_hourly_dag.py     # Airflow DAG
├── src/
│   ├── etl_crypto_pipeline.py        # standalone runner (no Airflow)
│   └── cryptopulse/
│       ├── config.py                 # env-based settings + DB connection
│       ├── extract.py                # Yahoo Finance download
│       ├── transform.py              # RSI / MACD
│       ├── load.py                   # staging + MERGE
│       ├── quality.py                # data-quality checks
│       └── pipeline.py               # single-process ETL
├── tests/
│   ├── test_transform.py
│   └── test_quality.py
├── sql/
│   ├── 01_create_database.sql
│   ├── 02_create_table_crypto_prices.sql
│   ├── 03_sample_queries.sql
│   └── 04_create_etl_login.sql       # SQL login for Docker/Airflow
├── dashboard/
│   └── CryptoPulse_BTC_ETH_Technical_Dashboard.pbix
├── docs/
│   ├── architecture.md
│   ├── airflow.md
│   ├── data-dictionary.md
│   ├── indicators.md
│   ├── dashboard.md
│   ├── setup.md
│   └── roadmap.md
├── data/                             # staging files (git-ignored)
└── assets/screenshots/               # images for the README
```

## Quick start

**Prerequisites:** SQL Server, Docker Desktop, Power BI Desktop.

```bash
git clone https://github.com/<your-username>/cryptopulse-btc-eth-analytics.git
cd cryptopulse-btc-eth-analytics

# 1. In SSMS run: sql/01, sql/02, sql/04
# 2. Configure
cp .env.example .env            # edit passwords / secret key

# 3. Start Airflow
docker compose build
docker compose up airflow-init
docker compose up -d
# -> http://localhost:8080 , trigger DAG "cryptopulse_hourly"

# 4. Open dashboard/*.pbix, point it to your SQL Server, Refresh
```

No Docker? Run the simple standalone mode instead:
```bash
pip install -r requirements.txt
python src/etl_crypto_pipeline.py
```
Full guides: [docs/setup.md](docs/setup.md) · [docs/airflow.md](docs/airflow.md).

Run the tests: `pip install -r requirements-dev.txt && pytest`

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
- [Airflow orchestration](docs/airflow.md)
- [Data dictionary](docs/data-dictionary.md)
- [Technical indicators](docs/indicators.md)
- [Dashboard](docs/dashboard.md)
- [Setup & troubleshooting](docs/setup.md)
- [Roadmap](docs/roadmap.md)

## Roadmap
Failure alerts, CI with GitHub Actions, raw/clean/serving layers, more symbols and indicators, SQL Server in Docker. See [docs/roadmap.md](docs/roadmap.md).

> **Disclaimer**: educational project. Nothing here is financial advice.

## Author
**Chaymae Hanini** — Data project (Atelier BTC).  
[LinkedIn](https://www.linkedin.com/) · [GitHub](https://github.com/)

## License
Released under the [MIT License](LICENSE).
