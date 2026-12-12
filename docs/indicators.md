# Technical indicators

## RSI — Relative Strength Index (14)
Momentum oscillator between 0 and 100.

```
delta     = close.diff()
gain      = max(delta, 0)          loss = max(-delta, 0)
avg_gain  = EWM(gain, alpha=1/14)  avg_loss = EWM(loss, alpha=1/14)   # Wilder smoothing
RS        = avg_gain / avg_loss
RSI       = 100 - 100 / (1 + RS)
```

| RSI value | Reading |
|---|---|
| ≥ 70 | Overbought |
| ≤ 30 | Oversold |
| 30 – 70 | Neutral |

## MACD — Moving Average Convergence Divergence (12, 26, 9)
```
MACD        = EMA(close, 12) - EMA(close, 26)
Signal      = EMA(MACD, 9)
Histogram   = MACD - Signal
```
- MACD crossing **above** the signal line (histogram turns positive) → bullish momentum.
- MACD crossing **below** the signal line (histogram turns negative) → bearish momentum.

> Indicators are computed **per symbol** before concatenation, so BTC and ETH never contaminate each other.
> The first rows of each series have no RSI (`min_periods=14`) and are stored as `NULL`.
