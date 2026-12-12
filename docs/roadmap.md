# Roadmap / possible improvements

Done: environment-based configuration, Docker, Airflow orchestration with retries, data quality task, unit tests.

Next:
- Replace `print` by the `logging` module in the package.
- Alerting on DAG failure (email or Slack/Teams webhook via `on_failure_callback`).
- CI with GitHub Actions: run `pytest` and `airflow dags list-import-errors` on every push.
- Raw → clean → serving layers (keep raw Yahoo payloads, build views/marts for Power BI).
- Add symbols (SOL, BNB, XRP) and more indicators (Bollinger Bands, SMA/EMA 50/200, ATR).
- Run SQL Server itself in Docker so the whole stack starts with one command.
- Integration test of the load step against a disposable SQL Server container.
- Publish the report to Power BI Service with scheduled refresh through a gateway.
