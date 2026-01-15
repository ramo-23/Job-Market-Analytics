-- Create the database
IF EXISTS (SELECT name FROM sys.databases WHERE name = 'JobMarketAnalytics')
BEGIN 
	DROP DATABASE JobMarketAnalytics;
END
GO

CREATE DATABASE JobMarketAnalytics;
GO

USE JobMarketAnalytics;
GO