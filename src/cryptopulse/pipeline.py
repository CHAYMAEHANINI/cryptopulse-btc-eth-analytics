import pandas as pd

from . import config
from .extract import fetch
from .load import load_to_sql
from .transform import add_indicators


def run_once() -> int:
    """Full ETL in one process (used by the standalone, non-Airflow runner)."""
    frames = [add_indicators(fetch(s)) for s in config.SYMBOLS]
    return load_to_sql(pd.concat(frames, ignore_index=True))
