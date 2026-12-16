from pathlib import Path
import csv
import pandas as pd

SRC = Path(r"C:\Users\ELmagic\Pictures\Mini 5\Central_Superstore-1.xlsx")
ROOT = Path(r"C:\Users\ELmagic\Pictures\Mini 5\MiniProject5")
SQL_OUT = ROOT / "sql" / "2_Load.sql"
TSV_OUT = ROOT / "data" / "stg_Central_Superstore.tsv"
TSV_PATH_SQL = r"C:\Users\ELmagic\Pictures\Mini 5\MiniProject5\data\stg_Central_Superstore.tsv"

df = pd.read_excel(SRC, sheet_name="Central_Region")
assert len(df) == 2323, len(df)
assert df["Row ID"].is_unique and not df.isna().any().any()

TSV_OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(
    TSV_OUT,
    index=False,
    encoding="utf-8-sig",
    sep="\t",
    quoting=csv.QUOTE_MINIMAL,
    quotechar="\x01",
    float_format="%.4f",
    lineterminator="\n",
)

HEADER = r"""USE CentralSuperstoreDB;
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

"""

PULL = (
    "BULK INSERT dbo.stg_Central_Superstore\n"
    f"FROM '{TSV_PATH_SQL}'\n"
    "WITH\n"
    "(\n"
    "    FIELDTERMINATOR = '0x09',\n"
    "    ROWTERMINATOR = '0x0a',\n"
    "    FIRSTROW = 2,\n"
    "    CODEPAGE = '65001',\n"
    "    TABLOCK\n"
    ");\n"
    "GO\n"
    "\n"
)

REST = r"""INSERT INTO dbo.DimCategory (CategoryID, CategoryName)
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
"""

SQL_OUT.write_text(HEADER + PULL + REST, encoding="utf-8-sig")
print("Wrote", SQL_OUT, "size", SQL_OUT.stat().st_size, "bytes;", len(df), "source rows")
print("Wrote", TSV_OUT, "size", TSV_OUT.stat().st_size, "bytes")
