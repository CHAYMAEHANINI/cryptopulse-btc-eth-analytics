"""CryptoPulse hourly pipeline.

extract_transform[BTC-USD] ─┐
                            ├─> load_to_warehouse ─> check_quality
extract_transform[ETH-USD] ─┘

One extract/transform task is created per symbol (dynamic task mapping), so a failure on one
coin is retried independently. Data is handed over between tasks as CSV files in STAGING_DIR
(never through XCom, which is meant for small values only).
"""
from __future__ import annotations

import os
from datetime import timedelta

import pandas as pd
import pendulum
from airflow.decorators import dag, task

from cryptopulse import config, extract, load, quality, transform


@dag(
    dag_id="cryptopulse_hourly",
    description="Hourly BTC/ETH candles -> RSI/MACD -> SQL Server (MERGE) -> quality checks",
    schedule="1 * * * *",                      # minute 1 of every hour
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,                             # each run re-fetches 30 days, so no backfill needed
    max_active_runs=1,                         # staging files are shared between tasks of a run
    default_args={
        "owner": "data-engineering",
        "retries": 3,
        "retry_delay": timedelta(minutes=2),
        "retry_exponential_backoff": True,
        "max_retry_delay": timedelta(minutes=15),
    },
    tags=["crypto", "etl", "sql-server"],
)
def cryptopulse_hourly():
    @task
    def extract_transform(symbol: str) -> str:
        """Download candles for one symbol, compute RSI/MACD, write a CSV, return its path."""
        df = transform.add_indicators(extract.fetch(symbol))
        if df.empty:
            raise ValueError(f"No data returned for {symbol}")
        os.makedirs(config.STAGING_DIR, exist_ok=True)
        path = os.path.join(config.STAGING_DIR, f"{symbol}.csv")
        df.to_csv(path, index=False)
        return path

    @task
    def load_to_warehouse(paths: list[str]) -> int:
        """Concatenate the per-symbol files and upsert them into SQL Server."""
        frames = [pd.read_csv(p, parse_dates=["date"]) for p in paths]
        return load.load_to_sql(pd.concat(frames, ignore_index=True))

    @task
    def check_quality(rows_loaded: int) -> None:
        """Fail the run if data is missing, stale or invalid."""
        print(f"{rows_loaded} rows upserted; running quality checks")
        quality.run_checks(config.get_engine(), config.SYMBOLS, config.FRESHNESS_HOURS)

    staged = extract_transform.expand(symbol=config.SYMBOLS)
    loaded = load_to_warehouse(staged)
    check_quality(loaded)


cryptopulse_hourly()
