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
