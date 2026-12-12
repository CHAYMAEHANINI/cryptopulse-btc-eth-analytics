"""Post-load data quality checks. `evaluate` is pure (testable); `run_checks` queries SQL Server."""
from datetime import datetime, timezone


def evaluate(rows: list[dict], symbols: list[str], now: datetime, max_age_hours: float) -> list[str]:
    """Return a list of human-readable failures (empty list = all good)."""
    failures = []
    by_symbol = {r["symbol"]: r for r in rows}
    for sym in symbols:
        r = by_symbol.get(sym)
        if r is None or r["n"] == 0:
            failures.append(f"{sym}: no rows in dbo.crypto_prices")
            continue
        age_h = (now - r["last_candle"]).total_seconds() / 3600
        if age_h > max_age_hours:
            failures.append(f"{sym}: last candle is {age_h:.1f}h old (max {max_age_hours}h)")
        if r["null_close"]:
            failures.append(f"{sym}: {r['null_close']} rows with NULL close")
        if r["bad_rsi"]:
            failures.append(f"{sym}: {r['bad_rsi']} rows with RSI outside [0, 100]")
    return failures


def run_checks(engine, symbols: list[str], max_age_hours: float) -> None:
    from sqlalchemy import bindparam, text

    query = text("""
        SELECT symbol,
               MAX([date]) AS last_candle,
               COUNT(*)    AS n,
               SUM(CASE WHEN [close] IS NULL THEN 1 ELSE 0 END)       AS null_close,
               SUM(CASE WHEN rsi < 0 OR rsi > 100 THEN 1 ELSE 0 END)  AS bad_rsi
        FROM dbo.crypto_prices
        WHERE symbol IN :symbols
        GROUP BY symbol
    """).bindparams(bindparam("symbols", expanding=True))
    with engine.connect() as conn:
        rows = [dict(r._mapping) for r in conn.execute(query, {"symbols": symbols})]
    failures = evaluate(rows, symbols, datetime.now(timezone.utc).replace(tzinfo=None), max_age_hours)
    if failures:
        raise ValueError("Data quality checks failed:\n- " + "\n- ".join(failures))
