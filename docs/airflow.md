# Orchestration with Apache Airflow

The hourly job is orchestrated by the DAG `cryptopulse_hourly`
([dags/cryptopulse_hourly_dag.py](../dags/cryptopulse_hourly_dag.py)).

```mermaid
flowchart LR
    A["extract_transform<br/>BTC-USD"] --> C[load_to_warehouse]
    B["extract_transform<br/>ETH-USD"] --> C
    C --> D[check_quality]
```

| Task | What it does |
|---|---|
| `extract_transform` (one mapped instance per symbol) | Downloads 30 days of hourly candles, computes RSI/MACD, writes `STAGING_DIR/<symbol>.csv` |
| `load_to_warehouse` | Reads the CSVs, stages them and runs the `MERGE` into `dbo.crypto_prices` |
| `check_quality` | Fails the run if a symbol has no rows, a stale last candle (> `FRESHNESS_HOURS`), NULL close prices or RSI outside 0–100 |

## Design choices
- **Schedule** `1 * * * *`: minute 1 of every hour, just after a candle closes (same as the original `schedule` loop).
- **Dynamic task mapping** (`.expand`): symbols come from `CRYPTO_SYMBOLS`; adding a coin needs no DAG change, and each coin retries independently.
- **Retries**: 3 retries with exponential back-off (2 → 15 min) to absorb Yahoo Finance / network hiccups.
- **`catchup=False`, `max_active_runs=1`**: every run re-fetches 30 days and the MERGE is idempotent, so missed runs heal themselves; staging files are never shared between concurrent runs.
- **Files, not XCom**: DataFrames are exchanged through staging files; only the file paths and a row count go through XCom.
- **Quality gate as a task**: a bad load turns the run red instead of silently feeding the dashboard.

## Run it with Docker

### 1. Prepare SQL Server (once)
Containers cannot use Windows authentication, so create a SQL login:
1. Enable *SQL Server and Windows Authentication* mode and restart the service.
2. Enable TCP/IP on port 1433 (SQL Server Configuration Manager) and allow it in the firewall.
3. Run `sql/01…`, `sql/02…` (if not done yet) and `sql/04_create_etl_login.sql`.

### 2. Configure
```bash
cp .env.example .env     # then edit passwords and the secret key
```
`DB_SERVER=host.docker.internal,1433` points the containers at SQL Server running on your machine.

### 3. Start
```bash
docker compose build
docker compose up airflow-init
docker compose up -d
```
Open <http://localhost:8080> (user/password from `.env`), un-pause `cryptopulse_hourly` if needed, and trigger it once manually.

### 4. Useful commands
```bash
docker compose logs -f airflow-scheduler
docker compose exec airflow-scheduler airflow dags test cryptopulse_hourly   # run once, no scheduler
docker compose exec airflow-scheduler airflow dags list-import-errors
docker compose down            # stop (keeps the Airflow metadata volume)
docker compose down -v         # stop and delete metadata
```

## Troubleshooting
| Symptom | Fix |
|---|---|
| `Login timeout expired` / cannot connect | SQL Server TCP/IP on 1433 not enabled, firewall, or wrong `DB_SERVER` |
| `Login failed for user 'airflow_etl'` | Mixed-mode auth not enabled or password mismatch with `.env` |
| `env file …/.env not found` | Create it first: `cp .env.example .env` (it is a hidden file) |
| `Conflicting values set for option Signed-By` during build | Use the current `docker/Dockerfile` (it no longer re-adds the Microsoft repo) |
| Slow builds / permission errors on WSL | Keep the project inside the WSL filesystem (`~/projects/...`), not under `/mnt/c/` |
| `Can't open lib 'ODBC Driver 18…'` | `DB_DRIVER` in `.env` must match the driver installed by `docker/Dockerfile` (18) |
| DAG missing in the UI | `airflow dags list-import-errors`; check `PYTHONPATH=/opt/airflow/src` |
| `check_quality` fails on freshness | Yahoo lag or outage; raise `FRESHNESS_HOURS` or retry the run |
| Permission errors on `logs/` or `data/` (Linux) | set `AIRFLOW_UID=$(id -u)` in `.env` |

## Standalone mode (no Airflow)
`python src/etl_crypto_pipeline.py` still works: same code, run once then every hour with the `schedule` library.
