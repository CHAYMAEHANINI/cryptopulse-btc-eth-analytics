"""Central configuration, read from environment variables (or a local .env file)."""
import os
import tempfile
import urllib.parse

try:  # optional: load a local .env when running outside Docker
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass

# ---------- Data ----------
SYMBOLS = [s.strip() for s in os.getenv("CRYPTO_SYMBOLS", "BTC-USD,ETH-USD").split(",") if s.strip()]
PERIOD = os.getenv("CRYPTO_PERIOD", "30d")      # enough history to compute RSI and MACD
INTERVAL = os.getenv("CRYPTO_INTERVAL", "1h")   # hourly candles

# ---------- SQL Server ----------
SERVER = os.getenv("DB_SERVER", "localhost")
DATABASE = os.getenv("DB_NAME", "CryptoDB")
DRIVER = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
DB_USER = os.getenv("DB_USER", "")              # empty -> Windows authentication
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

# ---------- Pipeline ----------
STAGING_DIR = os.getenv("STAGING_DIR", os.path.join(tempfile.gettempdir(), "cryptopulse"))
FRESHNESS_HOURS = float(os.getenv("FRESHNESS_HOURS", "3"))


def odbc_connection_string() -> str:
    parts = [
        f"DRIVER={{{DRIVER}}}",
        f"SERVER={SERVER}",
        f"DATABASE={DATABASE}",
        "TrustServerCertificate=yes",
    ]
    if DB_USER:  # SQL authentication (required from Docker / Linux)
        pwd = DB_PASSWORD.replace("}", "}}")
        parts += [f"UID={DB_USER}", f"PWD={{{pwd}}}"]
    else:        # Windows authentication (local run on Windows)
        parts.append("Trusted_Connection=yes")
    return ";".join(parts) + ";"


def get_engine():
    """Create the SQLAlchemy engine lazily so importing this module never touches the database."""
    from sqlalchemy import create_engine

    params = urllib.parse.quote_plus(odbc_connection_string())
    return create_engine(f"mssql+pyodbc:///?odbc_connect={params}", fast_executemany=True)
