-- Target table loaded by src/etl_crypto_pipeline.py (MERGE / UPSERT)
-- One row = one hourly candle of one symbol + its technical indicators.
USE CryptoDB;
GO

IF OBJECT_ID(N'dbo.crypto_prices', N'U') IS NULL
CREATE TABLE dbo.crypto_prices (
    symbol       VARCHAR(20)   NOT NULL,   -- e.g. BTC-USD, ETH-USD
    [date]       DATETIME2(0)  NOT NULL,   -- candle open time, UTC (timezone removed)
    [open]       FLOAT         NULL,
    high         FLOAT         NULL,
    low          FLOAT         NULL,
    [close]      FLOAT         NOT NULL,
    volume       FLOAT         NULL,
    rsi          FLOAT         NULL,       -- RSI(14), Wilder smoothing
    macd         FLOAT         NULL,       -- EMA12 - EMA26
    macd_signal  FLOAT         NULL,       -- EMA9 of MACD
    macd_hist    FLOAT         NULL,       -- MACD - signal
    CONSTRAINT PK_crypto_prices PRIMARY KEY (symbol, [date])
);
GO
