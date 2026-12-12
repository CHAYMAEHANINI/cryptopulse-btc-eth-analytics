import time
import urllib
import schedule
import pandas as pd
import yfinance as yf
from sqlalchemy import create_engine, text

# ---------- Configuration ----------
SYMBOLS  = ["BTC-USD", "ETH-USD"]
PERIOD   = "30d"      # enough to calculate rsi and macd
INTERVAL = "1h"       # hourly candles

SERVER   = r"CHAYMAE_HANINI"   
DATABASE = "CryptoDB"
DRIVER   = "ODBC Driver 17 for SQL Server"

params = urllib.parse.quote_plus(
    f"DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};"
    "Trusted_Connection=yes;TrustServerCertificate=yes;"
)
engine = create_engine(
    f"mssql+pyodbc:///?odbc_connect={params}", fast_executemany=True
)

# ---------- 1) Extraction ----------
def fetch(symbol: str) -> pd.DataFrame:
    df = yf.download(symbol, period=PERIOD, interval=INTERVAL,
                     auto_adjust=False, progress=False)
    if isinstance(df.columns, pd.MultiIndex):      # yfinance جديد
        df.columns = df.columns.get_level_values(0)
    df = df.reset_index()
    df = df.rename(columns={"Datetime": "date", "Date": "date",
                            "Open": "open", "High": "high", "Low": "low",
                            "Close": "close", "Volume": "volume"})
    df["date"] = pd.to_datetime(df["date"]).dt.tz_localize(None)  # UTC بلا timezone
    df["symbol"] = symbol
    return df[["symbol", "date", "open", "high", "low", "close", "volume"]]

# ---------- 2) Indicateurs ----------
def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values("date").copy()

    # RSI (14) - méthode Wilder
    delta = df["close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    avg_loss = loss.ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    rs = avg_gain / avg_loss
    df["rsi"] = 100 - (100 / (1 + rs))

    # MACD (12, 26, 9)
    ema12 = df["close"].ewm(span=12, adjust=False).mean()
    ema26 = df["close"].ewm(span=26, adjust=False).mean()
    df["macd"] = ema12 - ema26
    df["macd_signal"] = df["macd"].ewm(span=9, adjust=False).mean()
    df["macd_hist"] = df["macd"] - df["macd_signal"]
    return df

# ---------- 3) Chargement (UPSERT) ----------
def load_to_sql(df: pd.DataFrame):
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

# ---------- Job ----------
def job():
    print(f"[{pd.Timestamp.now()}] Mise à jour...")
    try:
        frames = [add_indicators(fetch(s)) for s in SYMBOLS]
        load_to_sql(pd.concat(frames, ignore_index=True))
        print("OK ✔")
    except Exception as e:
        print("Erreur:", e)

if __name__ == "__main__":
    job()                                   # run once at startup
    schedule.every().hour.at(":01").do(job) # every hour
    while True:
        schedule.run_pending()
        time.sleep(30)