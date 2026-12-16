                                                                                          
import json
import warnings
from decimal import Decimal
from pathlib import Path

import pyodbc

warnings.filterwarnings("ignore")
ROOT = Path(r"C:\Users\ELmagic\Pictures\Mini 5\MiniProject5")
QDIR = ROOT / "results" / "queries"
OUT = ROOT / "results" / "metrics.json"

CONN = ("DRIVER={ODBC Driver 18 for SQL Server};SERVER=.\\SQLEXPRESS;DATABASE=CentralSuperstoreDB;"
        "Trusted_Connection=yes;TrustServerCertificate=yes;")


def conv(v):
    if isinstance(v, Decimal):
        return float(v)
    return v


def fetch(cur, sql):
    cur.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = [[conv(v) for v in r] for r in cur.fetchall()]
    return [dict(zip(cols, r)) for r in rows]


def main():
    cn = pyodbc.connect(CONN)
    cur = cn.cursor()
    M = {}
    queries = {f"Q{i:02d}": json.loads((QDIR / f"Q{i:02d}.json").read_text(encoding="utf-8")) for i in range(1, 21)}
    M["queries"] = {k: {"title": v["title"], "columns": v["columns"], "rows": v["rows"], "row_count": v["row_count"]} for k, v in queries.items()}

    kpi = dict(zip(queries["Q19"]["columns"], queries["Q19"]["rows"][0]))
    M["kpi"] = kpi

    M["extra"] = fetch(cur, """
        SELECT
            COUNT(*) AS Lines,
            SUM(CASE WHEN f.Profit < 0 THEN 1 ELSE 0 END) AS LossLines,
            CAST(SUM(CASE WHEN f.Profit < 0 THEN f.Profit ELSE 0 END) AS DECIMAL(14,2)) AS TotalLoss,
            CAST(SUM(CASE WHEN f.Profit > 0 THEN f.Profit ELSE 0 END) AS DECIMAL(14,2)) AS TotalGain,
            (SELECT COUNT(DISTINCT o.CustomerID) FROM dbo.FactSales f JOIN dbo.DimOrder o ON o.OrderID = f.OrderID WHERE f.Profit < 0) AS AnyLossCustomers
        FROM dbo.FactSales f;
    """)[0]
    M["extra"].update(fetch(cur, """
        WITH O AS (SELECT OrderID, SUM(Sales) sales, SUM(Profit) profit FROM dbo.FactSales GROUP BY OrderID)
        SELECT COUNT(*) AS OrdersCount, CAST(AVG(sales) AS DECIMAL(12,2)) AS AvgOrderSales,
               CAST(AVG(profit) AS DECIMAL(12,2)) AS AvgOrderProfit,
               CAST(MAX(sales) AS DECIMAL(12,2)) AS MaxOrderSales,
               CAST(MIN(sales) AS DECIMAL(12,2)) AS MinOrderSales FROM O;
    """)[0])
    M["extra"].update(fetch(cur, """
        WITH C AS (SELECT o.CustomerID, SUM(f.Sales) sales, SUM(f.Profit) profit
                   FROM dbo.FactSales f JOIN dbo.DimOrder o ON o.OrderID = f.OrderID
                   GROUP BY o.CustomerID)
        SELECT COUNT(*) AS CustomersCount, SUM(CASE WHEN profit < 0 THEN 1 ELSE 0 END) AS LossCustomers,
               CAST(AVG(sales) AS DECIMAL(12,2)) AS AvgCustomerSales, CAST(AVG(profit) AS DECIMAL(12,2)) AS AvgCustomerProfit
        FROM C;
    """)[0])

    M["state_groups"] = fetch(cur, """
        SELECT
            CASE WHEN s.StateName IN ('Texas','Illinois') THEN 'Texas + Illinois' ELSE 'Other 11 States' END AS Grp,
            COUNT(*) AS Lines, COUNT(DISTINCT f.OrderID) AS Orders, COUNT(DISTINCT o.CustomerID) AS Customers,
            SUM(f.Quantity) AS Units,
            CAST(SUM(f.Sales) AS DECIMAL(14,2)) AS Sales, CAST(SUM(f.Profit) AS DECIMAL(14,2)) AS Profit,
            CAST(SUM(f.Profit)/NULLIF(SUM(f.Sales),0)*100 AS DECIMAL(6,2)) AS MarginPct,
            CAST(AVG(f.Discount)*100 AS DECIMAL(6,2)) AS AvgDiscountPct,
            SUM(CASE WHEN f.Profit < 0 THEN 1 ELSE 0 END) AS LossLines,
            CAST(SUM(CASE WHEN f.Profit < 0 AND s.StateName NOT IN ('Texas','Illinois') THEN 1 ELSE 0 END) AS INT) AS LossLinesOutside
        FROM dbo.FactSales f
        JOIN dbo.DimOrder o ON o.OrderID = f.OrderID
        JOIN dbo.DimLocation l ON l.PostalCode = o.PostalCode
        JOIN dbo.DimState s ON s.StateID = l.StateID
        GROUP BY CASE WHEN s.StateName IN ('Texas','Illinois') THEN 'Texas + Illinois' ELSE 'Other 11 States' END;
    """)

    M["discount_states"] = fetch(cur, """
        SELECT s.StateName AS State, COUNT(*) AS Lines,
               SUM(CASE WHEN f.Discount > 0 THEN 1 ELSE 0 END) AS DiscountedLines,
               MIN(f.Discount) AS MinDiscount, MAX(f.Discount) AS MaxDiscount,
               CAST(AVG(f.Discount)*100 AS DECIMAL(6,2)) AS AvgDiscountPct,
               CAST(SUM(f.Sales) AS DECIMAL(14,2)) AS Sales, CAST(SUM(f.Profit) AS DECIMAL(14,2)) AS Profit
        FROM dbo.FactSales f
        JOIN dbo.DimOrder o ON o.OrderID = f.OrderID
        JOIN dbo.DimLocation l ON l.PostalCode = o.PostalCode
        JOIN dbo.DimState s ON s.StateID = l.StateID
        GROUP BY s.StateName ORDER BY AvgDiscountPct DESC, Sales DESC;
    """)

    M["category_group"] = fetch(cur, """
        SELECT cat.CategoryName AS Category,
               CASE WHEN s.StateName IN ('Texas','Illinois') THEN 'Texas + Illinois' ELSE 'Other 11 States' END AS Grp,
               CAST(SUM(f.Sales) AS DECIMAL(14,2)) AS Sales, CAST(SUM(f.Profit) AS DECIMAL(14,2)) AS Profit,
               CAST(SUM(f.Profit)/NULLIF(SUM(f.Sales),0)*100 AS DECIMAL(6,2)) AS MarginPct,
               CAST(AVG(f.Discount)*100 AS DECIMAL(6,2)) AS AvgDiscountPct
        FROM dbo.FactSales f
        JOIN dbo.DimOrder o ON o.OrderID = f.OrderID
        JOIN dbo.DimProduct p ON p.ProductID = f.ProductID
        JOIN dbo.DimSubCategory sc ON sc.SubCategoryID = p.SubCategoryID
        JOIN dbo.DimCategory cat ON cat.CategoryID = sc.CategoryID
        JOIN dbo.DimLocation l ON l.PostalCode = o.PostalCode
        JOIN dbo.DimState s ON s.StateID = l.StateID
        GROUP BY cat.CategoryName, CASE WHEN s.StateName IN ('Texas','Illinois') THEN 'Texas + Illinois' ELSE 'Other 11 States' END
        ORDER BY cat.CategoryName, Grp;
    """)

    M["top_loss_cities"] = fetch(cur, """
        SELECT TOP (8) l.City, s.StateName AS State, CAST(SUM(f.Sales) AS DECIMAL(14,2)) AS Sales,
               CAST(SUM(f.Profit) AS DECIMAL(14,2)) AS Profit,
               CAST(AVG(f.Discount)*100 AS DECIMAL(6,2)) AS AvgDiscountPct
        FROM dbo.FactSales f
        JOIN dbo.DimOrder o ON o.OrderID = f.OrderID
        JOIN dbo.DimLocation l ON l.PostalCode = o.PostalCode
        JOIN dbo.DimState s ON s.StateID = l.StateID
        GROUP BY l.City, s.StateName HAVING SUM(f.Profit) < 0 ORDER BY Profit ASC;
    """)

    M["year_groups"] = fetch(cur, """
        SELECT d.Year,
               CASE WHEN s.StateName IN ('Texas','Illinois') THEN 'Texas + Illinois' ELSE 'Other 11 States' END AS Grp,
               COUNT(DISTINCT f.OrderID) AS Orders, CAST(SUM(f.Sales) AS DECIMAL(14,2)) AS Sales,
               CAST(SUM(f.Profit) AS DECIMAL(14,2)) AS Profit, CAST(AVG(f.Discount)*100 AS DECIMAL(6,2)) AS AvgDiscountPct
        FROM dbo.FactSales f
        JOIN dbo.DimOrder o ON o.OrderID = f.OrderID
        JOIN dbo.DimLocation l ON l.PostalCode = o.PostalCode
        JOIN dbo.DimState s ON s.StateID = l.StateID
        JOIN dbo.DimDate d ON d.DateKey = o.OrderDateKey
        GROUP BY d.Year, CASE WHEN s.StateName IN ('Texas','Illinois') THEN 'Texas + Illinois' ELSE 'Other 11 States' END
        ORDER BY d.Year, Grp;
    """)

    M["segment_group"] = fetch(cur, """
        SELECT c.Segment,
               CASE WHEN s.StateName IN ('Texas','Illinois') THEN 'Texas + Illinois' ELSE 'Other 11 States' END AS Grp,
               COUNT(DISTINCT f.OrderID) AS Orders, COUNT(DISTINCT o.CustomerID) AS Customers,
               SUM(f.Quantity) AS Units,
               CAST(SUM(f.Sales) AS DECIMAL(14,2)) AS Sales, CAST(SUM(f.Profit) AS DECIMAL(14,2)) AS Profit,
               CAST(SUM(f.Profit)/NULLIF(SUM(f.Sales),0)*100 AS DECIMAL(6,2)) AS MarginPct,
               CAST(AVG(f.Discount)*100 AS DECIMAL(6,2)) AS AvgDiscountPct,
               SUM(CASE WHEN f.Profit < 0 THEN 1 ELSE 0 END) AS LossLines
        FROM dbo.FactSales f
        JOIN dbo.DimOrder o ON o.OrderID = f.OrderID
        JOIN dbo.DimCustomer c ON c.CustomerID = o.CustomerID
        JOIN dbo.DimLocation l ON l.PostalCode = o.PostalCode
        JOIN dbo.DimState s ON s.StateID = l.StateID
        GROUP BY c.Segment, CASE WHEN s.StateName IN ('Texas','Illinois') THEN 'Texas + Illinois' ELSE 'Other 11 States' END
        ORDER BY c.Segment, Grp;
    """)

    M["yearly_aov"] = fetch(cur, """
        SELECT d.Year, COUNT(DISTINCT f.OrderID) AS Orders, SUM(f.Quantity) AS Units,
               CAST(SUM(f.Sales)/NULLIF(COUNT(DISTINCT f.OrderID),0) AS DECIMAL(12,2)) AS AvgOrderValue,
               CAST(SUM(f.Profit)/NULLIF(COUNT(DISTINCT f.OrderID),0) AS DECIMAL(12,2)) AS AvgOrderProfit,
               CAST(SUM(f.Sales)/NULLIF(SUM(f.Quantity),0) AS DECIMAL(12,2)) AS SalesPerUnit,
               CAST(SUM(f.Profit)/NULLIF(SUM(f.Quantity),0) AS DECIMAL(12,2)) AS ProfitPerUnit
        FROM dbo.FactSales f
        JOIN dbo.DimOrder o ON o.OrderID = f.OrderID
        JOIN dbo.DimDate d ON d.DateKey = o.OrderDateKey
        GROUP BY d.Year ORDER BY d.Year;
    """)

    M["seasonality"] = fetch(cur, """
        SELECT d.Month, d.MonthName, CAST(AVG(m.sales) AS DECIMAL(14,2)) AS AvgMonthlySales,
               CAST(AVG(m.profit) AS DECIMAL(14,2)) AS AvgMonthlyProfit
        FROM (SELECT dd.Year AS Yr, dd.Month AS Mo, SUM(f.Sales) sales, SUM(f.Profit) profit
              FROM dbo.FactSales f
              JOIN dbo.DimOrder o ON o.OrderID = f.OrderID
              JOIN dbo.DimDate dd ON dd.DateKey = o.OrderDateKey
              GROUP BY dd.Year, dd.Month) m
        JOIN dbo.DimDate d ON d.Year = m.Yr AND d.Month = m.Mo
        GROUP BY d.Month, d.MonthName ORDER BY d.Month;
    """)
    M["quarter_avg"] = fetch(cur, """
        SELECT q.Quarter, CAST(AVG(q.Sales) AS DECIMAL(14,2)) AS AvgQuarterSales, CAST(AVG(q.Profit) AS DECIMAL(14,2)) AS AvgQuarterProfit
        FROM (SELECT dd.Year AS Yr, dd.Quarter AS Quarter, SUM(f.Sales) Sales, SUM(f.Profit) Profit
              FROM dbo.FactSales f
              JOIN dbo.DimOrder o ON o.OrderID = f.OrderID
              JOIN dbo.DimDate dd ON dd.DateKey = o.OrderDateKey
              GROUP BY dd.Year, dd.Quarter) q
        GROUP BY q.Quarter ORDER BY q.Quarter;
    """)

    M["top10_products_loss"] = fetch(cur, """
        WITH T AS (SELECT TOP 10 p.ProductID, p.ProductName, SUM(f.Sales) sales, SUM(f.Profit) profit
                   FROM dbo.FactSales f JOIN dbo.DimProduct p ON p.ProductID = f.ProductID
                   GROUP BY p.ProductID, p.ProductName ORDER BY sales DESC)
        SELECT COUNT(*) AS Top10Products, SUM(CASE WHEN profit < 0 THEN 1 ELSE 0 END) AS LossProducts,
               CAST(SUM(sales) AS DECIMAL(14,2)) AS Top10Sales,
               CAST(SUM(CASE WHEN profit < 0 THEN profit ELSE 0 END) AS DECIMAL(14,2)) AS LossProductsProfit
        FROM T;
    """)[0]

    M["top10_customers"] = fetch(cur, """
        WITH C AS (SELECT o.CustomerID, SUM(f.Sales) sales, SUM(f.Profit) profit
                   FROM dbo.FactSales f JOIN dbo.DimOrder o ON o.OrderID = f.OrderID GROUP BY o.CustomerID),
        T AS (SELECT TOP 10 * FROM C ORDER BY sales DESC)
        SELECT CAST(SUM(sales) AS DECIMAL(14,2)) AS Top10Sales, CAST(SUM(profit) AS DECIMAL(14,2)) AS Top10Profit,
               SUM(CASE WHEN profit < 0 THEN 1 ELSE 0 END) AS LossCustomers FROM T;
    """)[0]

    M["product_class"] = fetch(cur, """
        WITH PP AS (SELECT p.ProductID, SUM(f.Sales) sales, SUM(f.Profit) profit
                    FROM dbo.FactSales f JOIN dbo.DimProduct p ON p.ProductID = f.ProductID GROUP BY p.ProductID),
        A AS (SELECT AVG(profit) AS avgp FROM PP)
        SELECT COUNT(*) AS TotalProducts,
               CAST(MAX(avgp) AS DECIMAL(12,2)) AS AvgProductProfit,
               SUM(CASE WHEN profit > avgp THEN 1 ELSE 0 END) AS AboveAvgCount
        FROM PP CROSS JOIN A;
    """)[0]

    M["city_duplicates"] = fetch(cur, """
        SELECT COUNT(*) AS CityStatePairs, COUNT(DISTINCT City) AS DistinctCityNames
        FROM (SELECT DISTINCT l.City AS City, s.StateName AS StateName
              FROM dbo.DimLocation l JOIN dbo.DimState s ON s.StateID = l.StateID) x;
    """)[0]

    M["checks"] = {
        "tables": fetch(cur, "SELECT COUNT(*) AS n FROM sys.tables WHERE name IN ('DimCategory','DimSubCategory','DimProduct','DimCustomer','DimState','DimLocation','DimShipMode','DimDate','DimOrder','FactSales','stg_Central_Superstore')")[0]["n"],
        "core_tables": fetch(cur, "SELECT COUNT(*) AS n FROM sys.tables WHERE name IN ('DimCategory','DimSubCategory','DimProduct','DimCustomer','DimState','DimLocation','DimShipMode','DimDate','DimOrder','FactSales')")[0]["n"],
        "fks": fetch(cur, "SELECT COUNT(*) AS n FROM sys.foreign_keys")[0]["n"],
        "views": fetch(cur, "SELECT COUNT(*) AS n FROM sys.views WHERE name LIKE 'vw[_]%'")[0]["n"],
        "procs": fetch(cur, "SELECT COUNT(*) AS n FROM sys.procedures WHERE name LIKE 'sp[_]%'")[0]["n"],
        "indexes": fetch(cur, "SELECT COUNT(*) AS n FROM sys.indexes WHERE name LIKE 'IX[_]%' AND OBJECTPROPERTY(object_id,'IsUserTable')=1")[0]["n"],
        "check_constraints": fetch(cur, "SELECT COUNT(*) AS n FROM sys.check_constraints WHERE parent_object_id IN (SELECT object_id FROM sys.tables WHERE is_ms_shipped = 0)")[0]["n"],
    }
    OUT.write_text(json.dumps(M, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Wrote", OUT)
    print(json.dumps({k: M[k] for k in ("extra", "state_groups", "segment_group", "yearly_aov", "top10_products_loss", "top10_customers", "product_class", "city_duplicates", "checks", "quarter_avg")}, indent=1))
    print("top loss cities:", M["top_loss_cities"])
    print("year groups:", M["year_groups"])
    print("seasonality sorted:", sorted(M["seasonality"], key=lambda x: -x["AvgMonthlySales"])[:5], sorted(M["seasonality"], key=lambda x: x["AvgMonthlySales"])[:3])
    cn.close()


if __name__ == "__main__":
    main()
