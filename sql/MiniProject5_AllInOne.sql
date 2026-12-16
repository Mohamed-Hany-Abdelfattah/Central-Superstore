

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


USE CentralSuperstoreDB;
GO

SET NOCOUNT ON;
GO

DROP TABLE IF EXISTS dbo.stg_Central_Superstore;
GO

CREATE TABLE dbo.stg_Central_Superstore
(
    RowID         INT            NOT NULL,
    OrderID       VARCHAR(20)    NOT NULL,
    OrderDate     DATE           NOT NULL,
    ShipDate      DATE           NOT NULL,
    ShipMode      NVARCHAR(30)   NOT NULL,
    CustomerID    VARCHAR(10)    NOT NULL,
    CustomerName  NVARCHAR(100)  NOT NULL,
    Segment       NVARCHAR(30)   NOT NULL,
    Country       NVARCHAR(50)   NOT NULL,
    City          NVARCHAR(60)   NOT NULL,
    StateName     NVARCHAR(50)   NOT NULL,
    PostalCode    CHAR(5)        NOT NULL,
    Region        NVARCHAR(30)   NOT NULL,
    ProductID     VARCHAR(20)    NOT NULL,
    Category      NVARCHAR(50)   NOT NULL,
    SubCategory   NVARCHAR(50)   NOT NULL,
    ProductName   NVARCHAR(200)  NOT NULL,
    Sales         DECIMAL(12,4)  NOT NULL,
    Quantity      INT            NOT NULL,
    Discount      DECIMAL(4,3)   NOT NULL,
    Profit        DECIMAL(12,4)  NOT NULL,
    CONSTRAINT PK_stg_Central_Superstore PRIMARY KEY (RowID)
);
GO

BULK INSERT dbo.stg_Central_Superstore
FROM 'C:\Users\ELmagic\Pictures\Mini 5\MiniProject5\data\stg_Central_Superstore.tsv'
WITH
(
    FIELDTERMINATOR = '0x09',
    ROWTERMINATOR = '0x0a',
    FIRSTROW = 2,
    CODEPAGE = '65001',
    TABLOCK
);
GO

INSERT INTO dbo.DimCategory (CategoryID, CategoryName)
SELECT
    ROW_NUMBER() OVER (ORDER BY CategoryName) AS CategoryID,
    CategoryName
FROM (SELECT DISTINCT Category AS CategoryName FROM dbo.stg_Central_Superstore) AS c;
GO

INSERT INTO dbo.DimSubCategory (SubCategoryID, SubCategoryName, CategoryID)
SELECT
    ROW_NUMBER() OVER (ORDER BY s.SubCategoryName) AS SubCategoryID,
    s.SubCategoryName,
    c.CategoryID
FROM (SELECT DISTINCT SubCategory AS SubCategoryName, Category AS CategoryName FROM dbo.stg_Central_Superstore) AS s
INNER JOIN dbo.DimCategory AS c
    ON c.CategoryName = s.CategoryName;
GO

INSERT INTO dbo.DimCustomer (CustomerID, CustomerName, Segment)
SELECT
    CustomerID,
    MAX(TRIM(CustomerName)) AS CustomerName,
    MAX(TRIM(Segment))      AS Segment
FROM dbo.stg_Central_Superstore
GROUP BY CustomerID;
GO

INSERT INTO dbo.DimState (StateID, StateName, Region, Country)
SELECT
    ROW_NUMBER() OVER (ORDER BY StateName) AS StateID,
    StateName,
    MAX(TRIM(Region))  AS Region,
    MAX(TRIM(Country)) AS Country
FROM (SELECT TRIM(StateName) AS StateName, Region, Country FROM dbo.stg_Central_Superstore) AS s
GROUP BY StateName;
GO

INSERT INTO dbo.DimLocation (PostalCode, City, StateID)
SELECT
    s.PostalCode,
    MAX(TRIM(s.City))  AS City,
    MAX(st.StateID)    AS StateID
FROM dbo.stg_Central_Superstore AS s
INNER JOIN dbo.DimState AS st
    ON st.StateName = TRIM(s.StateName)
GROUP BY s.PostalCode;
GO

INSERT INTO dbo.DimShipMode (ShipModeID, ShipModeName)
SELECT
    ROW_NUMBER() OVER (ORDER BY ShipModeName) AS ShipModeID,
    ShipModeName
FROM (SELECT DISTINCT ShipMode AS ShipModeName FROM dbo.stg_Central_Superstore) AS s;
GO

WITH NameFrequency AS
(
    SELECT
        ProductID,
        TRIM(REPLACE(ProductName, NCHAR(160), N' ')) AS CleanProductName,
        SubCategory AS SubCategoryName,
        COUNT(*) AS NameCount
    FROM dbo.stg_Central_Superstore
    GROUP BY ProductID, TRIM(REPLACE(ProductName, NCHAR(160), N' ')), SubCategory
),
RankedNames AS
(
    SELECT
        ProductID,
        CleanProductName,
        SubCategoryName,
        ROW_NUMBER() OVER (PARTITION BY ProductID ORDER BY NameCount DESC, CleanProductName ASC) AS rn
    FROM NameFrequency
)
INSERT INTO dbo.DimProduct (ProductID, ProductName, SubCategoryID)
SELECT
    r.ProductID,
    r.CleanProductName,
    sc.SubCategoryID
FROM RankedNames AS r
INNER JOIN dbo.DimSubCategory AS sc
    ON sc.SubCategoryName = r.SubCategoryName
WHERE r.rn = 1;
GO

WITH Calendar AS
(
    SELECT CAST('2013-01-01' AS DATE) AS d
    UNION ALL
    SELECT DATEADD(DAY, 1, d)
    FROM Calendar
    WHERE d < '2017-12-31'
)
INSERT INTO dbo.DimDate (DateKey, FullDate, [Year], Quarter, [Month], MonthName, DayOfMonth, DayName, YearMonth)
SELECT
    CONVERT(INT, CONVERT(CHAR(8), d, 112)) AS DateKey,
    d AS FullDate,
    YEAR(d) AS [Year],
    DATEPART(QUARTER, d) AS Quarter,
    MONTH(d) AS [Month],
    CASE MONTH(d)
        WHEN 1 THEN 'January'   WHEN 2 THEN 'February' WHEN 3 THEN 'March'
        WHEN 4 THEN 'April'     WHEN 5 THEN 'May'      WHEN 6 THEN 'June'
        WHEN 7 THEN 'July'      WHEN 8 THEN 'August'   WHEN 9 THEN 'September'
        WHEN 10 THEN 'October'  WHEN 11 THEN 'November' WHEN 12 THEN 'December'
    END AS MonthName,
    DAY(d) AS DayOfMonth,
    CASE DATEDIFF(DAY, '19000101', d) % 7
        WHEN 0 THEN 'Monday'    WHEN 1 THEN 'Tuesday'  WHEN 2 THEN 'Wednesday'
        WHEN 3 THEN 'Thursday'  WHEN 4 THEN 'Friday'   WHEN 5 THEN 'Saturday'
        ELSE 'Sunday'
    END AS DayName,
    CONVERT(CHAR(7), d, 126) AS YearMonth
FROM Calendar
OPTION (MAXRECURSION 0);
GO

INSERT INTO dbo.DimOrder (OrderID, CustomerID, OrderDateKey, ShipDateKey, ShipModeID, PostalCode)
SELECT
    s.OrderID,
    MAX(s.CustomerID) AS CustomerID,
    MAX(CONVERT(INT, CONVERT(CHAR(8), s.OrderDate, 112))) AS OrderDateKey,
    MAX(CONVERT(INT, CONVERT(CHAR(8), s.ShipDate, 112)))  AS ShipDateKey,
    MAX(sm.ShipModeID) AS ShipModeID,
    MAX(s.PostalCode)  AS PostalCode
FROM dbo.stg_Central_Superstore AS s
INNER JOIN dbo.DimShipMode AS sm
    ON sm.ShipModeName = s.ShipMode
GROUP BY s.OrderID;
GO

INSERT INTO dbo.FactSales
(
    SalesLineID, OrderID, ProductID, Quantity, Sales, Discount, Profit
)
SELECT
    s.RowID,
    s.OrderID,
    s.ProductID,
    s.Quantity,
    s.Sales,
    s.Discount,
    s.Profit
FROM dbo.stg_Central_Superstore AS s;
GO

UPDATE STATISTICS dbo.FactSales;
UPDATE STATISTICS dbo.DimOrder;
UPDATE STATISTICS dbo.DimProduct;
UPDATE STATISTICS dbo.DimCustomer;
UPDATE STATISTICS dbo.DimLocation;
UPDATE STATISTICS dbo.DimState;
UPDATE STATISTICS dbo.DimDate;
UPDATE STATISTICS dbo.DimShipMode;
UPDATE STATISTICS dbo.DimCategory;
UPDATE STATISTICS dbo.DimSubCategory;
GO

SELECT 'DimCategory'    AS TableName, COUNT(*) AS [RowCount] FROM dbo.DimCategory
UNION ALL SELECT 'DimSubCategory', COUNT(*) FROM dbo.DimSubCategory
UNION ALL SELECT 'DimProduct',     COUNT(*) FROM dbo.DimProduct
UNION ALL SELECT 'DimCustomer',    COUNT(*) FROM dbo.DimCustomer
UNION ALL SELECT 'DimState',       COUNT(*) FROM dbo.DimState
UNION ALL SELECT 'DimLocation',    COUNT(*) FROM dbo.DimLocation
UNION ALL SELECT 'DimShipMode',    COUNT(*) FROM dbo.DimShipMode
UNION ALL SELECT 'DimDate',        COUNT(*) FROM dbo.DimDate
UNION ALL SELECT 'DimOrder',       COUNT(*) FROM dbo.DimOrder
UNION ALL SELECT 'FactSales',      COUNT(*) FROM dbo.FactSales
UNION ALL SELECT 'stg_Central_Superstore', COUNT(*) FROM dbo.stg_Central_Superstore;
GO

SELECT
    'Staging'      AS SourceSystem, COUNT(*) AS RowsCount, SUM(Quantity) AS TotalUnits,
    CAST(SUM(Sales) AS DECIMAL(16,4)) AS TotalSales, CAST(SUM(Profit) AS DECIMAL(16,4)) AS TotalProfit
FROM dbo.stg_Central_Superstore
UNION ALL
SELECT
    'FactSales', COUNT(*), SUM(Quantity),
    CAST(SUM(Sales) AS DECIMAL(16,4)), CAST(SUM(Profit) AS DECIMAL(16,4))
FROM dbo.FactSales;
GO

SELECT 'DimSubCategory -> DimCategory' AS Relationship, COUNT(*) AS OrphanRows
FROM dbo.DimSubCategory sc LEFT JOIN dbo.DimCategory c ON c.CategoryID = sc.CategoryID
WHERE c.CategoryID IS NULL
UNION ALL
SELECT 'DimProduct -> DimSubCategory', COUNT(*)
FROM dbo.DimProduct p LEFT JOIN dbo.DimSubCategory sc ON sc.SubCategoryID = p.SubCategoryID
WHERE sc.SubCategoryID IS NULL
UNION ALL
SELECT 'DimLocation -> DimState', COUNT(*)
FROM dbo.DimLocation l LEFT JOIN dbo.DimState st ON st.StateID = l.StateID
WHERE st.StateID IS NULL
UNION ALL
SELECT 'DimOrder -> DimCustomer', COUNT(*)
FROM dbo.DimOrder o LEFT JOIN dbo.DimCustomer c ON c.CustomerID = o.CustomerID
WHERE c.CustomerID IS NULL
UNION ALL
SELECT 'DimOrder -> DimDate (OrderDateKey)', COUNT(*)
FROM dbo.DimOrder o LEFT JOIN dbo.DimDate d ON d.DateKey = o.OrderDateKey
WHERE d.DateKey IS NULL
UNION ALL
SELECT 'DimOrder -> DimDate (ShipDateKey)', COUNT(*)
FROM dbo.DimOrder o LEFT JOIN dbo.DimDate d ON d.DateKey = o.ShipDateKey
WHERE d.DateKey IS NULL
UNION ALL
SELECT 'DimOrder -> DimShipMode', COUNT(*)
FROM dbo.DimOrder o LEFT JOIN dbo.DimShipMode sm ON sm.ShipModeID = o.ShipModeID
WHERE sm.ShipModeID IS NULL
UNION ALL
SELECT 'DimOrder -> DimLocation', COUNT(*)
FROM dbo.DimOrder o LEFT JOIN dbo.DimLocation l ON l.PostalCode = o.PostalCode
WHERE l.PostalCode IS NULL
UNION ALL
SELECT 'FactSales -> DimOrder', COUNT(*)
FROM dbo.FactSales f LEFT JOIN dbo.DimOrder o ON o.OrderID = f.OrderID
WHERE o.OrderID IS NULL
UNION ALL
SELECT 'FactSales -> DimProduct', COUNT(*)
FROM dbo.FactSales f LEFT JOIN dbo.DimProduct p ON p.ProductID = f.ProductID
WHERE p.ProductID IS NULL;
GO

SELECT 'Products with multiple cleaned names (canonical chosen)' AS CheckName, COUNT(*) AS RowsFound, 16 AS Expected FROM (
    SELECT ProductID FROM dbo.stg_Central_Superstore
    GROUP BY ProductID
    HAVING COUNT(DISTINCT TRIM(REPLACE(ProductName, NCHAR(160), N' '))) > 1
) d
UNION ALL
SELECT 'Product names still containing NBSP', COUNT(*), 0 FROM dbo.DimProduct
WHERE ProductName LIKE N'%' + NCHAR(160) + N'%'
UNION ALL
SELECT 'Staging orders with ShipDate earlier than OrderDate', COUNT(*), 0 FROM dbo.stg_Central_Superstore
WHERE OrderDate > ShipDate
UNION ALL
SELECT 'Orders with conflicting header values (staging)', COUNT(*), 0 FROM (
    SELECT OrderID FROM dbo.stg_Central_Superstore
    GROUP BY OrderID
    HAVING COUNT(DISTINCT CustomerID) > 1 OR COUNT(DISTINCT OrderDate) > 1 OR COUNT(DISTINCT ShipDate) > 1
        OR COUNT(DISTINCT ShipMode) > 1 OR COUNT(DISTINCT PostalCode) > 1 OR COUNT(DISTINCT City) > 1
        OR COUNT(DISTINCT StateName) > 1
) d
UNION ALL
SELECT 'OrderID + ProductID duplicate lines in FactSales', COUNT(*), 0 FROM (
    SELECT OrderID, ProductID FROM dbo.FactSales GROUP BY OrderID, ProductID HAVING COUNT(*) > 1
) d
UNION ALL
SELECT 'Orders in staging not present in DimOrder', COUNT(*), 0 FROM (
    SELECT DISTINCT OrderID FROM dbo.stg_Central_Superstore
    EXCEPT SELECT OrderID FROM dbo.DimOrder
) d;
GO

SELECT 'DimCategory (CategoryName)' AS BusinessKey, COUNT(*) AS DuplicateGroups FROM (SELECT CategoryName FROM dbo.DimCategory GROUP BY CategoryName HAVING COUNT(*) > 1) d
UNION ALL SELECT 'DimSubCategory (SubCategoryName)', COUNT(*) FROM (SELECT SubCategoryName FROM dbo.DimSubCategory GROUP BY SubCategoryName HAVING COUNT(*) > 1) d
UNION ALL SELECT 'DimProduct (ProductID)', COUNT(*) FROM (SELECT ProductID FROM dbo.DimProduct GROUP BY ProductID HAVING COUNT(*) > 1) d
UNION ALL SELECT 'DimCustomer (CustomerID)', COUNT(*) FROM (SELECT CustomerID FROM dbo.DimCustomer GROUP BY CustomerID HAVING COUNT(*) > 1) d
UNION ALL SELECT 'DimState (StateName)', COUNT(*) FROM (SELECT StateName FROM dbo.DimState GROUP BY StateName HAVING COUNT(*) > 1) d
UNION ALL SELECT 'DimLocation (PostalCode)', COUNT(*) FROM (SELECT PostalCode FROM dbo.DimLocation GROUP BY PostalCode HAVING COUNT(*) > 1) d
UNION ALL SELECT 'DimShipMode (ShipModeName)', COUNT(*) FROM (SELECT ShipModeName FROM dbo.DimShipMode GROUP BY ShipModeName HAVING COUNT(*) > 1) d
UNION ALL SELECT 'DimDate (FullDate)', COUNT(*) FROM (SELECT FullDate FROM dbo.DimDate GROUP BY FullDate HAVING COUNT(*) > 1) d
UNION ALL SELECT 'DimOrder (OrderID)', COUNT(*) FROM (SELECT OrderID FROM dbo.DimOrder GROUP BY OrderID HAVING COUNT(*) > 1) d;
GO

SELECT * FROM dbo.DimState ORDER BY StateID;
SELECT TOP (10) l.PostalCode, l.City, st.StateName, st.Region, st.Country
FROM dbo.DimLocation AS l INNER JOIN dbo.DimState AS st ON st.StateID = l.StateID
ORDER BY st.StateName, l.City;
SELECT TOP (10) * FROM dbo.DimProduct ORDER BY ProductID;
SELECT TOP (10) * FROM dbo.DimDate ORDER BY DateKey;
SELECT TOP (10) * FROM dbo.DimOrder ORDER BY OrderID;
SELECT TOP (10) * FROM dbo.FactSales ORDER BY SalesLineID;
GO


USE CentralSuperstoreDB;
GO
SET NOCOUNT ON;
GO

SELECT
    s.StateName                                              AS State,
    COUNT(DISTINCT f.OrderID)                                AS TotalOrders,
    SUM(f.Quantity)                                          AS UnitsSold,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimOrder AS o
    ON o.OrderID = f.OrderID
INNER JOIN dbo.DimLocation AS l
    ON l.PostalCode = o.PostalCode
INNER JOIN dbo.DimState AS s
    ON s.StateID = l.StateID
GROUP BY s.StateName
ORDER BY TotalSales DESC;
GO

SELECT TOP (10)
    l.City                                                   AS City,
    s.StateName                                              AS State,
    COUNT(DISTINCT f.OrderID)                                AS TotalOrders,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimOrder AS o
    ON o.OrderID = f.OrderID
INNER JOIN dbo.DimLocation AS l
    ON l.PostalCode = o.PostalCode
INNER JOIN dbo.DimState AS s
    ON s.StateID = l.StateID
GROUP BY l.City, s.StateName
ORDER BY TotalProfit DESC;
GO

SELECT
    c.Segment                                                AS Segment,
    COUNT(DISTINCT f.OrderID)                                AS TotalOrders,
    COUNT(DISTINCT o.CustomerID)                             AS ActiveCustomers,
    SUM(f.Quantity)                                          AS UnitsSold,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct,
    CAST(SUM(f.Sales) / NULLIF(COUNT(DISTINCT f.OrderID), 0) AS DECIMAL(12,2)) AS AvgOrderValue,
    CAST(AVG(f.Discount) * 100 AS DECIMAL(6,2))              AS AvgDiscountPct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimOrder AS o
    ON o.OrderID = f.OrderID
INNER JOIN dbo.DimCustomer AS c
    ON c.CustomerID = o.CustomerID
GROUP BY c.Segment
ORDER BY TotalProfit DESC;
GO

SELECT
    d.[Year]                                                 AS [Year],
    d.[Month]                                                AS [Month],
    d.MonthName                                              AS MonthName,
    d.YearMonth                                              AS YearMonth,
    COUNT(DISTINCT f.OrderID)                                AS TotalOrders,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit
FROM dbo.FactSales AS f
INNER JOIN dbo.DimOrder AS o
    ON o.OrderID = f.OrderID
INNER JOIN dbo.DimDate AS d
    ON d.DateKey = o.OrderDateKey
GROUP BY d.[Year], d.[Month], d.MonthName, d.YearMonth
ORDER BY d.YearMonth;
GO

SELECT
    cat.CategoryName                                         AS Category,
    COUNT(*)                                                 AS OrderLines,
    CAST(AVG(f.Discount) * 100 AS DECIMAL(6,2))              AS AvgDiscountPct,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimProduct AS p
    ON p.ProductID = f.ProductID
INNER JOIN dbo.DimSubCategory AS sc
    ON sc.SubCategoryID = p.SubCategoryID
INNER JOIN dbo.DimCategory AS cat
    ON cat.CategoryID = sc.CategoryID
GROUP BY cat.CategoryName
ORDER BY AvgDiscountPct DESC;
GO

SELECT
    cat.CategoryName                                         AS Category,
    sc.SubCategoryName                                       AS SubCategory,
    COUNT(*)                                                 AS OrderLines,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct,
    CAST(AVG(f.Discount) * 100 AS DECIMAL(6,2))              AS AvgDiscountPct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimProduct AS p
    ON p.ProductID = f.ProductID
INNER JOIN dbo.DimSubCategory AS sc
    ON sc.SubCategoryID = p.SubCategoryID
INNER JOIN dbo.DimCategory AS cat
    ON cat.CategoryID = sc.CategoryID
GROUP BY cat.CategoryName, sc.SubCategoryName
ORDER BY TotalProfit DESC;
GO

SELECT
    s.StateName                                              AS State,
    COUNT(DISTINCT f.OrderID)                                AS TotalOrders,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct,
    CAST(AVG(f.Discount) * 100 AS DECIMAL(6,2))              AS AvgDiscountPct,
    SUM(CASE WHEN f.Profit < 0 THEN 1 ELSE 0 END)            AS LossMakingLines
FROM dbo.FactSales AS f
INNER JOIN dbo.DimOrder AS o
    ON o.OrderID = f.OrderID
INNER JOIN dbo.DimLocation AS l
    ON l.PostalCode = o.PostalCode
INNER JOIN dbo.DimState AS s
    ON s.StateID = l.StateID
GROUP BY s.StateName
HAVING SUM(f.Profit) < 0
ORDER BY TotalProfit ASC;
GO

SELECT TOP (10)
    p.ProductID                                              AS ProductID,
    p.ProductName                                            AS ProductName,
    sc.SubCategoryName                                       AS SubCategory,
    cat.CategoryName                                         AS Category,
    SUM(f.Quantity)                                          AS UnitsSold,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimProduct AS p
    ON p.ProductID = f.ProductID
INNER JOIN dbo.DimSubCategory AS sc
    ON sc.SubCategoryID = p.SubCategoryID
INNER JOIN dbo.DimCategory AS cat
    ON cat.CategoryID = sc.CategoryID
GROUP BY p.ProductID, p.ProductName, sc.SubCategoryName, cat.CategoryName
ORDER BY TotalSales DESC;
GO

SELECT
    sm.ShipModeName                                          AS ShipMode,
    COUNT(DISTINCT f.OrderID)                                AS TotalOrders,
    COUNT(*)                                                 AS OrderLines,
    CAST(AVG(CAST(DATEDIFF(DAY, od.FullDate, sd.FullDate) AS DECIMAL(6,2))) AS DECIMAL(5,2)) AS AvgShipDays,
    MIN(DATEDIFF(DAY, od.FullDate, sd.FullDate))             AS MinShipDays,
    MAX(DATEDIFF(DAY, od.FullDate, sd.FullDate))             AS MaxShipDays,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit
FROM dbo.FactSales AS f
INNER JOIN dbo.DimOrder AS o
    ON o.OrderID = f.OrderID
INNER JOIN dbo.DimShipMode AS sm
    ON sm.ShipModeID = o.ShipModeID
INNER JOIN dbo.DimDate AS od
    ON od.DateKey = o.OrderDateKey
INNER JOIN dbo.DimDate AS sd
    ON sd.DateKey = o.ShipDateKey
GROUP BY sm.ShipModeName
ORDER BY AvgShipDays;
GO

SELECT
    CASE
        WHEN f.Discount = 0     THEN 'No Discount (0%)'
        WHEN f.Discount <= 0.20 THEN 'Low (10%-20%)'
        WHEN f.Discount <= 0.40 THEN 'Medium (30%-40%)'
        ELSE 'High (50%-80%)'
    END                                                      AS DiscountBand,
    COUNT(*)                                                 AS OrderLines,
    CAST(AVG(f.Discount) * 100 AS DECIMAL(6,2))              AS AvgDiscountPct,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct,
    SUM(CASE WHEN f.Profit < 0 THEN 1 ELSE 0 END)            AS LossMakingLines
FROM dbo.FactSales AS f
GROUP BY
    CASE
        WHEN f.Discount = 0     THEN 'No Discount (0%)'
        WHEN f.Discount <= 0.20 THEN 'Low (10%-20%)'
        WHEN f.Discount <= 0.40 THEN 'Medium (30%-40%)'
        ELSE 'High (50%-80%)'
    END
ORDER BY MIN(f.Discount);
GO

WITH YearlyKPI AS
(
    SELECT
        d.[Year]                                             AS [Year],
        COUNT(DISTINCT f.OrderID)                            AS TotalOrders,
        COUNT(DISTINCT o.CustomerID)                         AS ActiveCustomers,
        SUM(f.Quantity)                                      AS UnitsSold,
        CAST(SUM(f.Sales)  AS DECIMAL(14,2))                 AS TotalSales,
        CAST(SUM(f.Profit) AS DECIMAL(14,2))                 AS TotalProfit,
        CAST(AVG(f.Discount) * 100 AS DECIMAL(6,2))          AS AvgDiscountPct
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimOrder AS o
        ON o.OrderID = f.OrderID
    INNER JOIN dbo.DimDate AS d
        ON d.DateKey = o.OrderDateKey
    GROUP BY d.[Year]
)
SELECT
    [Year],
    TotalOrders,
    ActiveCustomers,
    UnitsSold,
    TotalSales,
    TotalProfit,
    CAST(TotalProfit / NULLIF(TotalSales, 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct,
    AvgDiscountPct,
    LAG(TotalSales) OVER (ORDER BY [Year])                  AS PrevYearSales,
    CAST((TotalSales - LAG(TotalSales) OVER (ORDER BY [Year]))
         / NULLIF(LAG(TotalSales) OVER (ORDER BY [Year]), 0) * 100 AS DECIMAL(6,2)) AS YoYGrowthPct
FROM YearlyKPI
ORDER BY [Year];
GO

WITH ProductProfit AS
(
    SELECT
        p.ProductID,
        p.ProductName,
        SUM(f.Sales)  AS TotalSales,
        SUM(f.Profit) AS TotalProfit
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimProduct AS p
        ON p.ProductID = f.ProductID
    GROUP BY p.ProductID, p.ProductName
),
Classified AS
(
    SELECT
        ProductID,
        TotalSales,
        TotalProfit,
        CASE
            WHEN TotalProfit < 0     THEN 'Loss'
            WHEN TotalProfit >= 500  THEN 'High Profit'
            WHEN TotalProfit >= 100  THEN 'Medium Profit'
            ELSE 'Low Profit'
        END AS ProfitClass
    FROM ProductProfit
)
SELECT
    ProfitClass,
    COUNT(*)                                                 AS ProductCount,
    CAST(SUM(TotalSales)  AS DECIMAL(14,2))                  AS TotalSales,
    CAST(SUM(TotalProfit) AS DECIMAL(14,2))                  AS TotalProfit,
    CAST(AVG(TotalSales)  AS DECIMAL(12,2))                  AS AvgSalesPerProduct
FROM Classified
GROUP BY ProfitClass
ORDER BY CASE ProfitClass
            WHEN 'High Profit'   THEN 1
            WHEN 'Medium Profit' THEN 2
            WHEN 'Low Profit'    THEN 3
            ELSE 4
         END;
GO

WITH StateSales AS
(
    SELECT
        s.StateName                                          AS State,
        COUNT(DISTINCT f.OrderID)                            AS TotalOrders,
        SUM(f.Sales)                                         AS TotalSales,
        SUM(f.Profit)                                        AS TotalProfit
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimOrder AS o
        ON o.OrderID = f.OrderID
    INNER JOIN dbo.DimLocation AS l
        ON l.PostalCode = o.PostalCode
    INNER JOIN dbo.DimState AS s
        ON s.StateID = l.StateID
    GROUP BY s.StateName
)
SELECT
    State,
    TotalOrders,
    CAST(TotalSales  AS DECIMAL(14,2))                       AS TotalSales,
    CAST(TotalProfit AS DECIMAL(14,2))                       AS TotalProfit,
    CAST(TotalProfit / NULLIF(TotalSales, 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct,
    CASE
        WHEN TotalSales >= 100000 THEN 'Tier 1 - Top Performer'
        WHEN TotalSales >= 50000  THEN 'Tier 2 - Strong Performer'
        WHEN TotalSales >= 20000  THEN 'Tier 3 - Moderate Performer'
        ELSE 'Tier 4 - Low Volume'
    END                                                      AS SalesPerformanceTier,
    CASE WHEN TotalProfit < 0 THEN 'Loss-Making' ELSE 'Profitable' END AS ProfitStatus
FROM StateSales
ORDER BY TotalSales DESC;
GO

WITH ProductProfit AS
(
    SELECT
        p.ProductID,
        p.ProductName,
        sc.SubCategoryName                                   AS SubCategory,
        cat.CategoryName                                     AS Category,
        SUM(f.Quantity)                                      AS UnitsSold,
        CAST(SUM(f.Sales)  AS DECIMAL(14,2))                 AS TotalSales,
        CAST(SUM(f.Profit) AS DECIMAL(14,2))                 AS TotalProfit
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimProduct AS p
        ON p.ProductID = f.ProductID
    INNER JOIN dbo.DimSubCategory AS sc
        ON sc.SubCategoryID = p.SubCategoryID
    INNER JOIN dbo.DimCategory AS cat
        ON cat.CategoryID = sc.CategoryID
    GROUP BY p.ProductID, p.ProductName, sc.SubCategoryName, cat.CategoryName
)
SELECT TOP (15)
    ProductID,
    ProductName,
    Category,
    SubCategory,
    UnitsSold,
    TotalSales,
    TotalProfit
FROM ProductProfit
WHERE TotalProfit > (SELECT AVG(TotalProfit) FROM ProductProfit)
ORDER BY TotalProfit DESC;
GO

WITH StateSales AS
(
    SELECT
        s.StateName                                          AS State,
        COUNT(DISTINCT f.OrderID)                            AS TotalOrders,
        SUM(f.Sales)                                         AS TotalSales,
        SUM(f.Profit)                                        AS TotalProfit
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimOrder AS o
        ON o.OrderID = f.OrderID
    INNER JOIN dbo.DimLocation AS l
        ON l.PostalCode = o.PostalCode
    INNER JOIN dbo.DimState AS s
        ON s.StateID = l.StateID
    GROUP BY s.StateName
)
SELECT
    State,
    TotalOrders,
    CAST(TotalSales  AS DECIMAL(14,2))                       AS TotalSales,
    CAST(TotalProfit AS DECIMAL(14,2))                       AS TotalProfit,
    CAST((SELECT AVG(TotalSales) FROM StateSales) AS DECIMAL(14,2)) AS AvgStateSales,
    CAST(TotalSales - (SELECT AVG(TotalSales) FROM StateSales) AS DECIMAL(14,2)) AS GapToAvgSales,
    CASE WHEN TotalProfit < 0 THEN 'Loss-Making' ELSE 'Profitable' END AS ProfitStatus
FROM StateSales
WHERE TotalSales < (SELECT AVG(TotalSales) FROM StateSales)
ORDER BY TotalSales DESC;
GO

WITH ProductSales AS
(
    SELECT
        cat.CategoryName                                     AS Category,
        p.ProductID                                          AS ProductID,
        p.ProductName                                        AS ProductName,
        SUM(f.Sales)                                         AS TotalSales,
        SUM(f.Profit)                                        AS TotalProfit
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimProduct AS p
        ON p.ProductID = f.ProductID
    INNER JOIN dbo.DimSubCategory AS sc
        ON sc.SubCategoryID = p.SubCategoryID
    INNER JOIN dbo.DimCategory AS cat
        ON cat.CategoryID = sc.CategoryID
    GROUP BY cat.CategoryName, p.ProductID, p.ProductName
),
Ranked AS
(
    SELECT
        Category, ProductID, ProductName, TotalSales, TotalProfit,
        ROW_NUMBER() OVER (PARTITION BY Category ORDER BY TotalSales DESC) AS rn
    FROM ProductSales
)
SELECT
    Category,
    ProductID,
    ProductName,
    CAST(TotalSales  AS DECIMAL(14,2))                       AS TotalSales,
    CAST(TotalProfit AS DECIMAL(14,2))                       AS TotalProfit
FROM Ranked
WHERE rn = 1
ORDER BY Category;
GO

SELECT
    CASE
        WHEN f.Discount >= 0.60 THEN '60%-80% Discount'
        WHEN f.Discount >= 0.40 THEN '40%-50% Discount'
        ELSE '30%-32% Discount'
    END                                                      AS DiscountGroup,
    COUNT(*)                                                 AS OrderLines,
    SUM(CASE WHEN f.Profit < 0 THEN 1 ELSE 0 END)            AS LossMakingLines,
    CAST(SUM(CASE WHEN f.Profit < 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(6,2)) AS LossLineRatePct,
    CAST(SUM(f.Sales) AS DECIMAL(14,2))                      AS TotalSales,
    CAST(SUM(CASE WHEN f.Profit < 0 THEN f.Profit ELSE 0 END) AS DECIMAL(14,2)) AS LostProfit
FROM dbo.FactSales AS f
WHERE f.Discount >= 0.30
GROUP BY
    CASE
        WHEN f.Discount >= 0.60 THEN '60%-80% Discount'
        WHEN f.Discount >= 0.40 THEN '40%-50% Discount'
        ELSE '30%-32% Discount'
    END
ORDER BY MIN(f.Discount);
GO

WITH MonthlySales AS
(
    SELECT
        d.YearMonth                                          AS YearMonth,
        SUM(f.Sales)                                         AS TotalSales
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimOrder AS o
        ON o.OrderID = f.OrderID
    INNER JOIN dbo.DimDate AS d
        ON d.DateKey = o.OrderDateKey
    GROUP BY d.YearMonth
),
Growth AS
(
    SELECT
        YearMonth,
        TotalSales,
        LAG(TotalSales) OVER (ORDER BY YearMonth)            AS PrevMonthSales
    FROM MonthlySales
)
SELECT
    YearMonth                                                AS [Month],
    CAST(TotalSales     AS DECIMAL(14,2))                    AS TotalSales,
    CAST(PrevMonthSales AS DECIMAL(14,2))                    AS PrevMonthSales,
    CAST((TotalSales - PrevMonthSales) / NULLIF(PrevMonthSales, 0) * 100 AS DECIMAL(6,2)) AS MoMGrowthPct
FROM Growth
ORDER BY YearMonth;
GO

SELECT
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct,
    COUNT(DISTINCT f.OrderID)                                AS TotalOrders,
    COUNT(DISTINCT o.CustomerID)                             AS TotalCustomers,
    COUNT(DISTINCT f.ProductID)                              AS TotalProducts,
    SUM(f.Quantity)                                          AS TotalUnitsSold,
    CAST(SUM(f.Sales) / NULLIF(COUNT(DISTINCT f.OrderID), 0) AS DECIMAL(12,2)) AS AvgOrderValue,
    CAST(AVG(f.Profit) AS DECIMAL(12,2))                     AS AvgLineProfit,
    CAST(MAX(f.Sales)  AS DECIMAL(12,2))                     AS MaxLineSales,
    CAST(AVG(f.Discount) * 100 AS DECIMAL(6,2))              AS AvgDiscountPct,
    CAST(SUM(CASE WHEN f.Profit < 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(6,2)) AS LossMakingLinesPct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimOrder AS o
    ON o.OrderID = f.OrderID;
GO

SELECT TOP (10)
    c.CustomerID                                             AS CustomerID,
    c.CustomerName                                           AS CustomerName,
    c.Segment                                                AS Segment,
    COUNT(DISTINCT f.OrderID)                                AS TotalOrders,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimOrder AS o
    ON o.OrderID = f.OrderID
INNER JOIN dbo.DimCustomer AS c
    ON c.CustomerID = o.CustomerID
GROUP BY c.CustomerID, c.CustomerName, c.Segment
ORDER BY TotalSales DESC;
GO


USE CentralSuperstoreDB;
GO
SET NOCOUNT ON;
GO

CREATE OR ALTER VIEW dbo.vw_SalesDetail
AS
SELECT
    f.SalesLineID,
    f.OrderID,
    od.FullDate                                   AS OrderDate,
    od.[Year]                                     AS OrderYear,
    od.Quarter                                    AS OrderQuarter,
    od.YearMonth                                  AS OrderYearMonth,
    sd.FullDate                                   AS ShipDate,
    DATEDIFF(DAY, od.FullDate, sd.FullDate)       AS ShipDays,
    o.CustomerID,
    c.CustomerName,
    c.Segment,
    f.ProductID,
    p.ProductName,
    sc.SubCategoryName,
    cat.CategoryName                              AS Category,
    o.PostalCode,
    l.City,
    s.StateName,
    s.Region,
    s.Country,
    sm.ShipModeName                               AS ShipMode,
    f.Quantity,
    f.Sales,
    f.Discount,
    f.Profit
FROM dbo.FactSales AS f
INNER JOIN dbo.DimOrder AS o        ON o.OrderID = f.OrderID
INNER JOIN dbo.DimDate AS od        ON od.DateKey = o.OrderDateKey
INNER JOIN dbo.DimDate AS sd        ON sd.DateKey = o.ShipDateKey
INNER JOIN dbo.DimCustomer AS c     ON c.CustomerID = o.CustomerID
INNER JOIN dbo.DimProduct AS p      ON p.ProductID = f.ProductID
INNER JOIN dbo.DimSubCategory AS sc ON sc.SubCategoryID = p.SubCategoryID
INNER JOIN dbo.DimCategory AS cat   ON cat.CategoryID = sc.CategoryID
INNER JOIN dbo.DimLocation AS l     ON l.PostalCode = o.PostalCode
INNER JOIN dbo.DimState AS s        ON s.StateID = l.StateID
INNER JOIN dbo.DimShipMode AS sm    ON sm.ShipModeID = o.ShipModeID;
GO

CREATE OR ALTER VIEW dbo.vw_StateSalesSummary
AS
SELECT
    s.StateName,
    COUNT(DISTINCT f.OrderID)                                      AS TotalOrders,
    COUNT(DISTINCT o.CustomerID)                                   AS ActiveCustomers,
    SUM(f.Quantity)                                                AS UnitsSold,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                           AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                           AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct,
    CAST(AVG(f.Discount) * 100 AS DECIMAL(6,2))                    AS AvgDiscountPct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimOrder AS o    ON o.OrderID = f.OrderID
INNER JOIN dbo.DimLocation AS l ON l.PostalCode = o.PostalCode
INNER JOIN dbo.DimState AS s    ON s.StateID = l.StateID
GROUP BY s.StateName;
GO

CREATE OR ALTER VIEW dbo.vw_MonthlySalesSummary
AS
SELECT
    d.YearMonth,
    d.[Year],
    d.[Month],
    d.MonthName,
    COUNT(DISTINCT f.OrderID)                                      AS TotalOrders,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                           AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                           AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimOrder AS o ON o.OrderID = f.OrderID
INNER JOIN dbo.DimDate AS d ON d.DateKey = o.OrderDateKey
GROUP BY d.YearMonth, d.[Year], d.[Month], d.MonthName;
GO

CREATE OR ALTER VIEW dbo.vw_ProductPerformance
AS
SELECT
    p.ProductID,
    p.ProductName,
    cat.CategoryName                                               AS Category,
    sc.SubCategoryName                                             AS SubCategory,
    COUNT(*)                                                       AS OrderLines,
    SUM(f.Quantity)                                                AS UnitsSold,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                           AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                           AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct,
    CAST(AVG(f.Discount) * 100 AS DECIMAL(6,2))                    AS AvgDiscountPct,
    CASE
        WHEN SUM(f.Profit) < 0     THEN 'Loss'
        WHEN SUM(f.Profit) >= 500  THEN 'High Profit'
        WHEN SUM(f.Profit) >= 100  THEN 'Medium Profit'
        ELSE 'Low Profit'
    END                                                            AS ProfitClass
FROM dbo.FactSales AS f
INNER JOIN dbo.DimProduct AS p      ON p.ProductID = f.ProductID
INNER JOIN dbo.DimSubCategory AS sc ON sc.SubCategoryID = p.SubCategoryID
INNER JOIN dbo.DimCategory AS cat   ON cat.CategoryID = sc.CategoryID
GROUP BY p.ProductID, p.ProductName, cat.CategoryName, sc.SubCategoryName;
GO

CREATE OR ALTER VIEW dbo.vw_ExecutiveKPI
AS
SELECT
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                           AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                           AS TotalProfit,
    CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct,
    COUNT(DISTINCT f.OrderID)                                      AS TotalOrders,
    COUNT(DISTINCT o.CustomerID)                                   AS TotalCustomers,
    COUNT(DISTINCT f.ProductID)                                    AS TotalProducts,
    SUM(f.Quantity)                                                AS TotalUnitsSold,
    CAST(SUM(f.Sales) / NULLIF(COUNT(DISTINCT f.OrderID), 0) AS DECIMAL(12,2)) AS AvgOrderValue,
    CAST(AVG(f.Profit) AS DECIMAL(12,2))                           AS AvgLineProfit,
    CAST(MAX(f.Sales)  AS DECIMAL(12,2))                           AS MaxLineSales,
    CAST(AVG(f.Discount) * 100 AS DECIMAL(6,2))                    AS AvgDiscountPct,
    CAST(SUM(CASE WHEN f.Profit < 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(6,2)) AS LossMakingLinesPct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimOrder AS o ON o.OrderID = f.OrderID;
GO

SELECT * FROM dbo.vw_ExecutiveKPI;
SELECT TOP (5) * FROM dbo.vw_StateSalesSummary ORDER BY TotalSales DESC;
SELECT TOP (5) * FROM dbo.vw_ProductPerformance ORDER BY TotalSales DESC;
SELECT TOP (5) * FROM dbo.vw_SalesDetail ORDER BY Sales DESC;
GO

CREATE OR ALTER PROCEDURE dbo.sp_GetStatePerformance
    @StateName NVARCHAR(50) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        s.StateName,
        COUNT(DISTINCT f.OrderID)                                      AS TotalOrders,
        CAST(SUM(f.Sales)  AS DECIMAL(14,2))                           AS TotalSales,
        CAST(SUM(f.Profit) AS DECIMAL(14,2))                           AS TotalProfit,
        CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct,
        CAST(AVG(f.Discount) * 100 AS DECIMAL(6,2))                    AS AvgDiscountPct
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimOrder AS o    ON o.OrderID = f.OrderID
    INNER JOIN dbo.DimLocation AS l ON l.PostalCode = o.PostalCode
    INNER JOIN dbo.DimState AS s    ON s.StateID = l.StateID
    WHERE (@StateName IS NULL OR s.StateName = @StateName)
    GROUP BY s.StateName
    ORDER BY TotalSales DESC;
END;
GO

EXEC dbo.sp_GetStatePerformance;
EXEC dbo.sp_GetStatePerformance @StateName = N'Texas';
GO

CREATE OR ALTER PROCEDURE dbo.sp_GetCategorySalesByDateRange
    @StartDate DATE,
    @EndDate   DATE
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        cat.CategoryName                                               AS Category,
        COUNT(*)                                                       AS OrderLines,
        CAST(SUM(f.Sales)  AS DECIMAL(14,2))                           AS TotalSales,
        CAST(SUM(f.Profit) AS DECIMAL(14,2))                           AS TotalProfit,
        CAST(SUM(f.Profit) / NULLIF(SUM(f.Sales), 0) * 100 AS DECIMAL(6,2)) AS ProfitMarginPct
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimOrder AS o        ON o.OrderID = f.OrderID
    INNER JOIN dbo.DimDate AS d         ON d.DateKey = o.OrderDateKey
    INNER JOIN dbo.DimProduct AS p      ON p.ProductID = f.ProductID
    INNER JOIN dbo.DimSubCategory AS sc ON sc.SubCategoryID = p.SubCategoryID
    INNER JOIN dbo.DimCategory AS cat   ON cat.CategoryID = sc.CategoryID
    WHERE d.FullDate BETWEEN @StartDate AND @EndDate
    GROUP BY cat.CategoryName
    ORDER BY TotalSales DESC;
END;
GO

EXEC dbo.sp_GetCategorySalesByDateRange @StartDate = '2015-01-01', @EndDate = '2015-12-31';
GO

CREATE OR ALTER PROCEDURE dbo.sp_GetCategoryKPI
    @CategoryName    NVARCHAR(50),
    @TotalSales      DECIMAL(14,2) OUTPUT,
    @TotalProfit     DECIMAL(14,2) OUTPUT,
    @ProfitMarginPct DECIMAL(6,2)  OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        @TotalSales  = CAST(ISNULL(SUM(f.Sales), 0)  AS DECIMAL(14,2)),
        @TotalProfit = CAST(ISNULL(SUM(f.Profit), 0) AS DECIMAL(14,2))
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimProduct AS p      ON p.ProductID = f.ProductID
    INNER JOIN dbo.DimSubCategory AS sc ON sc.SubCategoryID = p.SubCategoryID
    INNER JOIN dbo.DimCategory AS cat   ON cat.CategoryID = sc.CategoryID
    WHERE cat.CategoryName = @CategoryName;

    SET @ProfitMarginPct = CAST(@TotalProfit / NULLIF(@TotalSales, 0) * 100 AS DECIMAL(6,2));
END;
GO

DECLARE @Sales  DECIMAL(14,2),
        @Profit DECIMAL(14,2),
        @Margin DECIMAL(6,2);

EXEC dbo.sp_GetCategoryKPI
    @CategoryName    = N'Furniture',
    @TotalSales      = @Sales  OUTPUT,
    @TotalProfit     = @Profit OUTPUT,
    @ProfitMarginPct = @Margin OUTPUT;

SELECT N'Furniture' AS Category, @Sales AS TotalSales, @Profit AS TotalProfit, @Margin AS ProfitMarginPct;
GO

CREATE OR ALTER PROCEDURE dbo.sp_GetTopProducts
    @TopN         INT           = 10,
    @CategoryName NVARCHAR(50)  = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SELECT TOP (@TopN)
        p.ProductID,
        p.ProductName,
        cat.CategoryName                                               AS Category,
        CAST(SUM(f.Sales)  AS DECIMAL(14,2))                           AS TotalSales,
        CAST(SUM(f.Profit) AS DECIMAL(14,2))                           AS TotalProfit
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimProduct AS p      ON p.ProductID = f.ProductID
    INNER JOIN dbo.DimSubCategory AS sc ON sc.SubCategoryID = p.SubCategoryID
    INNER JOIN dbo.DimCategory AS cat   ON cat.CategoryID = sc.CategoryID
    WHERE (@CategoryName IS NULL OR cat.CategoryName = @CategoryName)
    GROUP BY p.ProductID, p.ProductName, cat.CategoryName
    ORDER BY TotalSales DESC;
END;
GO

EXEC dbo.sp_GetTopProducts @TopN = 5, @CategoryName = N'Technology';
GO

SELECT name AS ViewName
FROM sys.views
WHERE name LIKE 'vw[_]%'
ORDER BY name;

SELECT name AS ProcedureName
FROM sys.procedures
WHERE name LIKE 'sp[_]%'
ORDER BY name;
GO
