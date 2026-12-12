import numpy as np
import pandas as pd

from cryptopulse.transform import add_indicators


def _prices(values):
    return pd.DataFrame({"date": pd.date_range("2026-01-01", periods=len(values), freq="h"),
                         "close": values})


def test_rsi_is_nan_during_warmup_then_defined():
    out = add_indicators(_prices(np.linspace(100, 200, 60)))
    assert out["rsi"].iloc[:14].isna().all()
    assert out["rsi"].iloc[14:].notna().all()


def test_rsi_is_100_on_a_pure_uptrend():
    out = add_indicators(_prices(np.linspace(100, 200, 60)))
    assert out["rsi"].iloc[-1] == 100


def test_rsi_stays_within_bounds_on_random_walk():
    rng = np.random.default_rng(0)
    out = add_indicators(_prices(100 + rng.normal(0, 1, 300).cumsum()))
    rsi = out["rsi"].dropna()
    assert ((rsi >= 0) & (rsi <= 100)).all()


def test_macd_histogram_is_macd_minus_signal():
    rng = np.random.default_rng(1)
    out = add_indicators(_prices(100 + rng.normal(0, 1, 100).cumsum()))
    assert np.allclose(out["macd_hist"], out["macd"] - out["macd_signal"])


def test_input_is_sorted_by_date_and_not_mutated():
    df = _prices(np.linspace(1, 50, 40)).iloc[::-1]
    out = add_indicators(df)
    assert out["date"].is_monotonic_increasing
    assert "rsi" not in df.columns
