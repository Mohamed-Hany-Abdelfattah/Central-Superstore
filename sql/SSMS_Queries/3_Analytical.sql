USE CentralSuperstoreDB;
GO
SET NOCOUNT ON;
GO

-- Q01: Which states generate the highest sales?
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

-- Q02: Which cities are most profitable?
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

-- Q03: Which customer segment performs best?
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

-- Q04: What are the monthly sales trends?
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

-- Q05: Which product categories have the highest discounts?
SELECT
    cat.CategoryName                                         AS Category,
    COUNT(*)                                                 AS OrderLines,
    CAST(AVG(f.Discount) * 100 AS DECIMAL(6,2))              AS AvgDiscountPct,
    CAST(SUM(f.Sales)  AS DECIMAL(14,2))                     AS TotalSales,
    CAST(SUM(f.Profit) AS DECIMAL(14,2))                     AS TotalProfit,
    CAST(AVG(f.Profit) AS DECIMAL(12,2))                     AS AvgProfit,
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

-- Q06: Which sub-categories create or destroy the most profit?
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

-- Q07: Which states generate losses?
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

-- Q08: Which products generate the most revenue?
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

-- Q09: How fast and how profitably does each shipping mode perform?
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

-- Q10: How does the discount level affect sales and profitability?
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

-- Q11: How did sales, profit and customers evolve year over year?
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

-- Q12: How many products are High Profit, Medium Profit, Low Profit or Loss?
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

-- Q13: How can states be categorized by sales performance?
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

-- Q14: Which products earn more total profit than the average product?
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

-- Q15: Which states sell below the average state sales benchmark?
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

-- Q16: Which product is the best seller inside each category?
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

-- Q17: How much profit is lost on heavily discounted order lines?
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

-- Q18: Which months grew or declined compared with the previous month?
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

-- Q19: What are the headline KPIs of the Central region?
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

-- Q20: Which customers contribute the most revenue and profit?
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
