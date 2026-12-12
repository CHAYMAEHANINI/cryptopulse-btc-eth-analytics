USE CryptoDB;
GO

-- Latest candle per symbol
SELECT TOP (2) WITH TIES *
FROM dbo.crypto_prices
ORDER BY ROW_NUMBER() OVER (PARTITION BY symbol ORDER BY [date] DESC);

-- Row count and freshness per symbol
SELECT symbol, COUNT(*) AS nb_rows, MIN([date]) AS first_candle, MAX([date]) AS last_candle
FROM dbo.crypto_prices
GROUP BY symbol;

-- Overbought / oversold candles
SELECT symbol, [date], [close], rsi
FROM dbo.crypto_prices
WHERE rsi >= 70 OR rsi <= 30
ORDER BY [date] DESC;

-- Duplicate check (must return 0 rows thanks to the primary key)
SELECT symbol, [date], COUNT(*) FROM dbo.crypto_prices
GROUP BY symbol, [date] HAVING COUNT(*) > 1;
