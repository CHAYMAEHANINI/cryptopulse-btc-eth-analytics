import pandas as pd

from . import config


def load_to_sql(df: pd.DataFrame, engine=None) -> int:
    """Upsert candles into dbo.crypto_prices through a staging table (single transaction)."""
    from sqlalchemy import text

    engine = engine or config.get_engine()
    df = df.dropna(subset=["close"])
    with engine.begin() as conn:
        df.to_sql("stg_crypto", conn, if_exists="replace", index=False)
        conn.execute(text("""
            MERGE dbo.crypto_prices AS t
            USING dbo.stg_crypto AS s
              ON t.symbol = s.symbol AND t.[date] = s.[date]
            WHEN MATCHED THEN UPDATE SET
                [open]=s.[open], high=s.high, low=s.low, [close]=s.[close],
                volume=s.volume, rsi=s.rsi, macd=s.macd,
                macd_signal=s.macd_signal, macd_hist=s.macd_hist
            WHEN NOT MATCHED THEN INSERT
                (symbol,[date],[open],high,low,[close],volume,rsi,macd,macd_signal,macd_hist)
                VALUES (s.symbol,s.[date],s.[open],s.high,s.low,s.[close],
                        s.volume,s.rsi,s.macd,s.macd_signal,s.macd_hist);
        """))
        conn.execute(text("DROP TABLE dbo.stg_crypto"))
    return len(df)
