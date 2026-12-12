-- Creates the target database (run once, as a user allowed to create databases)
IF DB_ID(N'CryptoDB') IS NULL
    CREATE DATABASE CryptoDB;
GO
