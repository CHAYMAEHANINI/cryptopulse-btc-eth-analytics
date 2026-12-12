# Power BI dashboard

File: `dashboard/CryptoPulse_BTC_ETH_Technical_Dashboard.pbix`  
Source table: `crypto_prices` (SQL Server, database `CryptoDB`). Canvas: 1920 × 1080, one page.

## Layout

| Zone | Visual | Field(s) |
|---|---|---|
| Header | Title text box "Crypto Dashboard — BTC & ETH" | – |
| Top right | **Slicer** (dropdown, single select, default `BTC-USD`) | `symbol` |
| KPI row | Card — **Dernier Prix** (last price) | measure |
| KPI row | Card — **Variation 24h %** | measure |
| KPI row | Card — **Signal RSI** (overbought / oversold / neutral) | measure |
| KPI row | Card — **Nombre de lignes** (row count) | measure |
| KPI row | Card — **Dernière mise à jour** (last refresh) | measure |
| Middle left | Line chart — **Price** | `date` × average of `close` |
| Middle right | Line chart — **RSI** | `date` × average of `rsi` |
| Bottom | Combo chart (columns + lines) — **MACD** | `date` × `macd_hist` (columns), `macd` and `macd_signal` (lines) |

## Measures
The five KPI measures live in the `crypto_prices` table of the data model.
Their DAX definitions are compressed inside the `.pbix`; copy them here from
Power BI Desktop (Model view → select measure → formula bar) to complete this page.

## Refresh
- **Import mode**: *Home → Refresh* after the ETL has loaded new data.
- Because the ETL updates every hour, schedule a refresh through an on-premises data gateway when publishing to Power BI Service.
