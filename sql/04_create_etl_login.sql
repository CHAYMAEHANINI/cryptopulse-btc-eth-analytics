-- SQL login for the ETL when it runs in Docker (containers cannot use Windows authentication).
-- Prerequisites on the SQL Server host:
--   * Authentication mode = "SQL Server and Windows Authentication" (restart the service after changing it)
--   * TCP/IP enabled on port 1433 (SQL Server Configuration Manager) + firewall rule for 1433
USE master;
GO
IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name = N'airflow_etl')
    CREATE LOGIN airflow_etl WITH PASSWORD = N'ChangeMe_Str0ng!', CHECK_POLICY = ON;
GO
USE CryptoDB;
GO
IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'airflow_etl')
    CREATE USER airflow_etl FOR LOGIN airflow_etl;
-- Needs: MERGE into crypto_prices (read/write) and create/drop the staging table (ddladmin)
ALTER ROLE db_datareader ADD MEMBER airflow_etl;
ALTER ROLE db_datawriter ADD MEMBER airflow_etl;
ALTER ROLE db_ddladmin   ADD MEMBER airflow_etl;
GO
