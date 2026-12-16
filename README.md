<div align="center">
  <img src="banner.png" alt="Central Superstore - Sales and Profitability Analysis" width="100%">
</div>

<p align="center">
  <img src="https://img.shields.io/badge/SQL_Server-Express-AA1F1F?style=flat-square" alt="SQL Server Express">
  <img src="https://img.shields.io/badge/SSMS-Results_to_Grid-1F4E79?style=flat-square" alt="SSMS">
  <img src="https://img.shields.io/badge/Queries-Q01--Q20-E8590C?style=flat-square" alt="20 analytical queries">
  <img src="https://img.shields.io/badge/Core_Tables-10-blue?style=flat-square" alt="10 core tables">
  <img src="https://img.shields.io/badge/Deliverables-PDF-2E7D32?style=flat-square" alt="PDF deliverables">
</p>

## Contents

- [About](#about)
- [Key results](#key-results)
- [Schema](#schema)
- [Repository files](#repository-files)
- [How to run](#how-to-run)
- [Query coverage](#query-coverage)
- [Author](#author)

---

## About

I built a normalized SQL Server database from the flat Central Superstore Excel sheet, loaded it with a BULK-insert ETL, and wrote 20 analytical queries to measure sales, profitability, discounting and customer behaviour across the US Central region (2013–2016).

> [!NOTE]
> **Source data:** `Central_Superstore-1.xlsx`, sheet `Central_Region` — 2,323 order lines · 1,175 orders · 629 customers · 1,310 products · 13 states.

## Key results

| KPI | Value |
|---|---:|
| Total Sales | $501,239.89 |
| Total Profit | $39,706.36 |
| Profit Margin | 7.92% |
| Total Orders | 1,175 |
| Total Customers | 629 |
| Products Sold | 1,310 |
| Units Sold | 8,780 |
| Average Order Value | $426.59 |
| Average Discount (per line) | 24.04% |
| Loss-Making Lines | 31.90% |

> [!IMPORTANT]
> Eleven states earn about **+$78k at ~31% margin**, while **Texas + Illinois lose $38,337.24 at about −15%** on ~38% average discounts — and every one of the 741 loss-making lines sits in those two states. Profit collapses above a 30% discount (Q10/Q17).

## Schema

Normalized snowflake — **10 core tables, 10 foreign keys**, plus `stg_Central_Superstore` as an audit staging copy of the raw Excel sheet.

```
DimCategory -> DimSubCategory -> DimProduct
DimState -> DimLocation (PostalCode)
DimCustomer / DimDate / DimShipMode / DimLocation -> DimOrder
FactSales -> DimOrder + DimProduct
```

Full diagram: [CentralSuperstore_Schema.pdf](CentralSuperstore_Schema.pdf)

## Repository files

| File | Description |
|---|---|
| `1_Create.sql` | Creates `CentralSuperstoreDB` — 10 tables, PKs, FKs, indexes, CHECK constraints |
| `2_Load.sql` | BULK-loads the staging TSV, transforms it into the normalized tables, and validates counts/tie-out/orphans |
| `3_Analytical.sql` | The 20 analytical queries Q01–Q20, each headed by its number and business question |
| `4_Views.sql` | Bonus layer: 5 views + 4 stored procedures with verification calls |
| `All_Output.pdf` | Every SSMS output screenshot, titled by script (15 pages) |
| `All_Reports.pdf` | KPI Report + Business Insights + Documentation in one file (20 pages) |
| `CentralSuperstore_Schema.pdf` | My SSMS database diagram, printed to PDF |
| `banner.png` | Repository header image |

## How to run

**Prerequisites:** SQL Server Express (`.\SQLEXPRESS`) and SSMS (or `sqlcmd`).

Run the four scripts in order:

```bat
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -b -i 1_Create.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -b -i 2_Load.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -b -i 3_Analytical.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -b -i 4_Views.sql
```

Or in SSMS: open `3_Analytical.sql`, set **Query → Results To → Results to Grid**, press **F5** once — all 20 grids appear.

> [!WARNING]
> Run `1_Create.sql` first — it drops and recreates the database. `2_Load.sql` pulls the staging rows with `BULK INSERT` from `stg_Central_Superstore.tsv` (tab-delimited export of the Excel sheet); make sure that file sits at the path referenced in the script (or update the path) and that the SQL Server service account can read it.

## Query coverage

<details>
<summary><b>20 analytical queries (Q01–Q20) — click to expand</b></summary>

<br>

| Query | Question it answers |
|---|---|
| Q01 | Which states generate the highest sales? |
| Q02 | Which cities are most profitable? |
| Q03 | Which customer segment performs best? |
| Q04 | What are the monthly sales trends? |
| Q05 | Which product categories have the highest discounts? (+ average profit per category) |
| Q06 | Which sub-categories create or destroy the most profit? |
| Q07 | Which states generate losses? |
| Q08 | Which products generate the most revenue? |
| Q09 | How fast and how profitably does each shipping mode perform? |
| Q10 | How does the discount level affect sales and profitability? |
| Q11 | How did sales, profit and customers evolve year over year? |
| Q12 | How many products are High / Medium / Low Profit or Loss? |
| Q13 | How can states be categorized by sales performance? |
| Q14 | Which products earn more total profit than the average product? |
| Q15 | Which states sell below the average state sales benchmark? |
| Q16 | Which product is the best seller inside each category? |
| Q17 | How much profit is lost on heavily discounted order lines? |
| Q18 | Which months grew or declined vs the previous month? |
| Q19 | What are the headline KPIs of the Central region? |
| Q20 | Which customers contribute the most revenue and profit? |

Techniques used: multi-table JOINs, `CASE` classification, scalar subqueries, CTEs, `LAG` / `ROW_NUMBER` window functions, `TOP`, `HAVING` and KPI aggregation. All outputs are captured in `All_Output.pdf`.

</details>

---

<div align="center">

Prepared by **Mohamed Hany** · 16 December 2026 · `CentralSuperstoreDB` on `.\SQLEXPRESS`

</div>
