# Roadmap / possible improvements

- Move connection settings to environment variables (`.env`) instead of hard-coded values.
- Replace `print` by the `logging` module and write a log file.
- Add retry with back-off on the Yahoo Finance download.
- Add more symbols (SOL, BNB, XRP) by extending `SYMBOLS`.
- Add Bollinger Bands, moving averages (SMA/EMA 50/200), ATR.
- Dockerise the ETL and run it on a schedule (Task Scheduler, cron, Airflow).
- Unit tests for `add_indicators` against a reference implementation (e.g. TA-Lib).
- Publish the report to Power BI Service with scheduled refresh through a gateway.
