from datetime import datetime, timedelta

from cryptopulse.quality import evaluate

NOW = datetime(2026, 12, 12, 12, 0)


def row(sym, age_h=1, n=700, null_close=0, bad_rsi=0):
    return {"symbol": sym, "last_candle": NOW - timedelta(hours=age_h), "n": n,
            "null_close": null_close, "bad_rsi": bad_rsi}


def test_all_good():
    assert evaluate([row("BTC-USD"), row("ETH-USD")], ["BTC-USD", "ETH-USD"], NOW, 3) == []


def test_missing_symbol_is_reported():
    assert "ETH-USD" in evaluate([row("BTC-USD")], ["BTC-USD", "ETH-USD"], NOW, 3)[0]


def test_stale_data_is_reported():
    assert "old" in evaluate([row("BTC-USD", age_h=10)], ["BTC-USD"], NOW, 3)[0]


def test_null_close_and_bad_rsi_are_reported():
    f = evaluate([row("BTC-USD", null_close=2, bad_rsi=1)], ["BTC-USD"], NOW, 3)
    assert len(f) == 2
