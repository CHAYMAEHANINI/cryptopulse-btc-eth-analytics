import pandas as pd

from . import config


def fetch(symbol: str) -> pd.DataFrame:
    """Download hourly OHLCV candles for one symbol from Yahoo Finance."""
    import yfinance as yf  # imported lazily to keep DAG parsing fast

    df = yf.download(symbol, period=config.PERIOD, interval=config.INTERVAL,
                     auto_adjust=False, progress=False)
    if isinstance(df.columns, pd.MultiIndex):       # recent yfinance versions
        df.columns = df.columns.get_level_values(0)
    df = df.reset_index()
    df = df.rename(columns={"Datetime": "date", "Date": "date",
                            "Open": "open", "High": "high", "Low": "low",
                            "Close": "close", "Volume": "volume"})
    df["date"] = pd.to_datetime(df["date"]).dt.tz_localize(None)  # UTC, timezone removed
    df["symbol"] = symbol
    return df[["symbol", "date", "open", "high", "low", "close", "volume"]]
