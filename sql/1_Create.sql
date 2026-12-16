USE master;
GO

IF DB_ID(N'CentralSuperstoreDB') IS NOT NULL
BEGIN
    ALTER DATABASE CentralSuperstoreDB SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE CentralSuperstoreDB;
END;
GO

CREATE DATABASE CentralSuperstoreDB;
GO

USE CentralSuperstoreDB;
GO

SET NOCOUNT ON;
GO

DROP TABLE IF EXISTS dbo.FactSales;
DROP TABLE IF EXISTS dbo.DimOrder;
DROP TABLE IF EXISTS dbo.DimProduct;
DROP TABLE IF EXISTS dbo.DimSubCategory;
DROP TABLE IF EXISTS dbo.DimCategory;
DROP TABLE IF EXISTS dbo.DimCustomer;
DROP TABLE IF EXISTS dbo.DimLocation;
DROP TABLE IF EXISTS dbo.DimState;
DROP TABLE IF EXISTS dbo.DimShipMode;
DROP TABLE IF EXISTS dbo.DimDate;
GO

CREATE TABLE dbo.DimCategory
(
    CategoryID    INT           NOT NULL,
    CategoryName  NVARCHAR(50)  NOT NULL,
    CONSTRAINT PK_DimCategory PRIMARY KEY (CategoryID),
    CONSTRAINT UQ_DimCategory_CategoryName UNIQUE (CategoryName)
);
GO

CREATE TABLE dbo.DimSubCategory
(
    SubCategoryID    INT           NOT NULL,
    SubCategoryName  NVARCHAR(50)  NOT NULL,
    CategoryID       INT           NOT NULL,
    CONSTRAINT PK_DimSubCategory PRIMARY KEY (SubCategoryID),
    CONSTRAINT UQ_DimSubCategory_SubCategoryName UNIQUE (SubCategoryName),
    CONSTRAINT FK_DimSubCategory_DimCategory
        FOREIGN KEY (CategoryID) REFERENCES dbo.DimCategory (CategoryID)
);
GO

CREATE TABLE dbo.DimProduct
(
    ProductID      VARCHAR(15)    NOT NULL,
    ProductName    NVARCHAR(200)  NOT NULL,
    SubCategoryID  INT            NOT NULL,
    CONSTRAINT PK_DimProduct PRIMARY KEY (ProductID),
    CONSTRAINT FK_DimProduct_DimSubCategory
        FOREIGN KEY (SubCategoryID) REFERENCES dbo.DimSubCategory (SubCategoryID)
);
GO

CREATE TABLE dbo.DimCustomer
(
    CustomerID    VARCHAR(10)   NOT NULL,
    CustomerName  NVARCHAR(100) NOT NULL,
    Segment       NVARCHAR(30)  NOT NULL,
    CONSTRAINT PK_DimCustomer PRIMARY KEY (CustomerID),
    CONSTRAINT CK_DimCustomer_Segment
        CHECK (Segment IN (N'Consumer', N'Corporate', N'Home Office'))
);
GO

CREATE TABLE dbo.DimState
(
    StateID    INT           NOT NULL,
    StateName  NVARCHAR(50)  NOT NULL,
    Region     NVARCHAR(30)  NOT NULL,
    Country    NVARCHAR(50)  NOT NULL,
    CONSTRAINT PK_DimState PRIMARY KEY (StateID),
    CONSTRAINT UQ_DimState_StateName UNIQUE (StateName)
);
GO

CREATE TABLE dbo.DimLocation
(
    PostalCode  CHAR(5)       NOT NULL,
    City        NVARCHAR(60)  NOT NULL,
    StateID     INT           NOT NULL,
    CONSTRAINT PK_DimLocation PRIMARY KEY (PostalCode),
    CONSTRAINT CK_DimLocation_PostalCode CHECK (PostalCode LIKE '[0-9][0-9][0-9][0-9][0-9]'),
    CONSTRAINT FK_DimLocation_DimState
        FOREIGN KEY (StateID) REFERENCES dbo.DimState (StateID)
);
GO

CREATE TABLE dbo.DimShipMode
(
    ShipModeID    INT          NOT NULL,
    ShipModeName  VARCHAR(30)  NOT NULL,
    CONSTRAINT PK_DimShipMode PRIMARY KEY (ShipModeID),
    CONSTRAINT UQ_DimShipMode_ShipModeName UNIQUE (ShipModeName)
);
GO

CREATE TABLE dbo.DimDate
(
    DateKey     INT          NOT NULL,
    FullDate    DATE         NOT NULL,
    [Year]      SMALLINT     NOT NULL,
    Quarter     TINYINT      NOT NULL,
    [Month]     TINYINT      NOT NULL,
    MonthName   VARCHAR(12)  NOT NULL,
    DayOfMonth  TINYINT      NOT NULL,
    DayName     VARCHAR(10)  NOT NULL,
    YearMonth   CHAR(7)      NOT NULL,
    CONSTRAINT PK_DimDate PRIMARY KEY (DateKey),
    CONSTRAINT UQ_DimDate_FullDate UNIQUE (FullDate),
    CONSTRAINT CK_DimDate_Quarter CHECK (Quarter BETWEEN 1 AND 4),
    CONSTRAINT CK_DimDate_Month CHECK ([Month] BETWEEN 1 AND 12)
);
GO

CREATE TABLE dbo.DimOrder
(
    OrderID       VARCHAR(20)   NOT NULL,
    CustomerID    VARCHAR(10)   NOT NULL,
    OrderDateKey  INT           NOT NULL,
    ShipDateKey   INT           NOT NULL,
    ShipModeID    INT           NOT NULL,
    PostalCode    CHAR(5)       NOT NULL,
    CONSTRAINT PK_DimOrder PRIMARY KEY (OrderID),
    CONSTRAINT FK_DimOrder_DimCustomer
        FOREIGN KEY (CustomerID) REFERENCES dbo.DimCustomer (CustomerID),
    CONSTRAINT FK_DimOrder_DimDate_OrderDate
        FOREIGN KEY (OrderDateKey) REFERENCES dbo.DimDate (DateKey),
    CONSTRAINT FK_DimOrder_DimDate_ShipDate
        FOREIGN KEY (ShipDateKey) REFERENCES dbo.DimDate (DateKey),
    CONSTRAINT FK_DimOrder_DimShipMode
        FOREIGN KEY (ShipModeID) REFERENCES dbo.DimShipMode (ShipModeID),
    CONSTRAINT FK_DimOrder_DimLocation
        FOREIGN KEY (PostalCode) REFERENCES dbo.DimLocation (PostalCode),
    CONSTRAINT CK_DimOrder_ShipNotBeforeOrder CHECK (ShipDateKey >= OrderDateKey)
);
GO

CREATE TABLE dbo.FactSales
(
    SalesLineID   INT            NOT NULL,
    OrderID       VARCHAR(20)    NOT NULL,
    ProductID     VARCHAR(15)    NOT NULL,
    Quantity      INT            NOT NULL,
    Sales         DECIMAL(12,4)  NOT NULL,
    Discount      DECIMAL(4,3)   NOT NULL,
    Profit        DECIMAL(12,4)  NOT NULL,
    CONSTRAINT PK_FactSales PRIMARY KEY (SalesLineID),
    CONSTRAINT FK_FactSales_DimOrder
        FOREIGN KEY (OrderID) REFERENCES dbo.DimOrder (OrderID),
    CONSTRAINT FK_FactSales_DimProduct
        FOREIGN KEY (ProductID) REFERENCES dbo.DimProduct (ProductID),
    CONSTRAINT CK_FactSales_Quantity CHECK (Quantity > 0),
    CONSTRAINT CK_FactSales_Sales CHECK (Sales >= 0),
    CONSTRAINT CK_FactSales_Discount CHECK (Discount BETWEEN 0 AND 1)
);
GO

CREATE INDEX IX_FactSales_OrderID       ON dbo.FactSales (OrderID);
CREATE INDEX IX_FactSales_ProductID     ON dbo.FactSales (ProductID);
CREATE INDEX IX_DimOrder_CustomerID     ON dbo.DimOrder (CustomerID);
CREATE INDEX IX_DimOrder_OrderDateKey   ON dbo.DimOrder (OrderDateKey);
CREATE INDEX IX_DimOrder_ShipDateKey    ON dbo.DimOrder (ShipDateKey);
CREATE INDEX IX_DimOrder_ShipModeID     ON dbo.DimOrder (ShipModeID);
CREATE INDEX IX_DimOrder_PostalCode     ON dbo.DimOrder (PostalCode);
CREATE INDEX IX_DimLocation_StateID     ON dbo.DimLocation (StateID);
CREATE INDEX IX_DimProduct_SubCategory  ON dbo.DimProduct (SubCategoryID);
GO

SELECT
    t.name AS TableName,
    CASE t.name
        WHEN 'FactSales'   THEN 'Fact'
        WHEN 'DimOrder'    THEN 'Dimension (order header)'
        ELSE 'Dimension'
    END AS TableType,
    (SELECT COUNT(*) FROM sys.columns c WHERE c.object_id = t.object_id) AS ColumnCount
FROM sys.tables AS t
WHERE t.name IN ('DimCategory','DimSubCategory','DimProduct','DimCustomer','DimState',
                 'DimLocation','DimShipMode','DimDate','DimOrder','FactSales')
ORDER BY TableType, t.name;
GO

SELECT
    fk.name AS ForeignKeyName,
    OBJECT_NAME(fk.parent_object_id)     AS ChildTable,
    OBJECT_NAME(fk.referenced_object_id) AS ParentTable
FROM sys.foreign_keys AS fk
ORDER BY ChildTable, ForeignKeyName;
GO
