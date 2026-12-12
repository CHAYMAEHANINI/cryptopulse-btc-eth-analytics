"""Standalone runner (no Airflow): runs the ETL once, then every hour at minute :01.

For production-style orchestration use the Airflow DAG in dags/cryptopulse_hourly_dag.py.
"""
import time

import pandas as pd
import schedule

from cryptopulse.pipeline import run_once


def job():
    print(f"[{pd.Timestamp.now()}] Updating...")
    try:
        n = run_once()
        print(f"OK - {n} rows upserted")
    except Exception as e:
        print("Error:", e)


if __name__ == "__main__":
    job()                                    # run once at startup
    schedule.every().hour.at(":01").do(job)  # then every hour
    while True:
        schedule.run_pending()
        time.sleep(30)
