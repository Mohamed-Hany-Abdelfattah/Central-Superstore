<div align="center">

# Central Superstore — Sales & Profitability Analysis

### Mini-Project 5 · SQL Server · SSMS · T-SQL

![SQL Server](https://img.shields.io/badge/SQL_Server-Express-AA1F1F?style=flat-square)
![SSMS](https://img.shields.io/badge/SSMS-Results_to_Grid-1F4E79?style=flat-square)
![Queries](https://img.shields.io/badge/Analytical_Queries-Q01--Q20-E8590C?style=flat-square)
![Core Tables](https://img.shields.io/badge/Core_Tables-10_(9D_+_1F)-2E7D32?style=flat-square)

</div>

I built a normalized SQL Server database from the flat Central Superstore Excel sheet, loaded it with a BULK-insert ETL, and wrote 20 analytical queries to measure sales, profitability, discounting and customer behaviour across the US Central region (2013–2016).

**Source data:** `Central_Superstore-1.xlsx`, sheet `Central_Region` — 2,323 order lines · 1,175 orders · 629 customers · 1,310 products · 13 states.

---

## Headline results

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

**The one-line story:** eleven states earn about **+$78k at ~31% margin**, while **Texas + Illinois lose $38,337.24 at about −15%** on ~38% average discounts — and every one of the 741 loss-making lines sits in those two states. Profit collapses above a 30% discount (Q10/Q17).

---

## Schema at a glance

Normalized snowflake — **10 core tables, 10 foreign keys** (plus `stg_Central_Superstore` as an audit staging copy of the raw Excel sheet).

- Product chain: `DimCategory → DimSubCategory → DimProduct`
- Geography chain: `DimState → DimLocation (PostalCode)`
- `DimOrder` (order header) ties together customer, order/ship dates, ship mode and postal code
- `FactSales` (one row per order line) joins `DimOrder` and `DimProduct`

Full diagram: [CentralSuperstore_Schema.pdf](CentralSuperstore_Schema.pdf)

---

## Files in this repository

| File | Description |
|---|---|
| `1_Create.sql` | Creates `CentralSuperstoreDB` — 10 tables, PKs, FKs, indexes, CHECK constraints |
| `2_Load.sql` | Loads the TSV staging file with `BULK INSERT`, then transforms it into the normalized tables + validation grids |
| `3_Analytical.sql` | The 20 analytical queries Q01–Q20, each headed by its number and business question |
| `4_Views.sql` | Bonus layer: 5 views + 4 stored procedures with verification calls |
| `All_Output.pdf` | Every SSMS output screenshot, titled by script (Create → Load → Analytical → Views → Diagram) |
| `All_Reports.pdf` | KPI Report + Business Insights + Documentation, bound in one file |
| `CentralSuperstore_Schema.pdf` | The SSMS database diagram, printed to PDF |

## How to run

**Prerequisites:** SQL Server Express (`.\SQLEXPRESS`) and SSMS (or `sqlcmd`).

Run the four scripts in order:

```bat
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -b -i 1_Create.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -b -i 2_Load.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -b -i 3_Analytical.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -b -i 4_Views.sql
```

Or in SSMS: open `3_Analytical.sql`, set **Query → Results To → Results to Grid**, press **F5** once — all 20 grids appear. `4_Views.sql` is the optional bonus (views/procedures).

> **Data note:** `2_Load.sql` pulls the staging rows from `stg_Central_Superstore.tsv` (tab-delimited export of the Excel sheet) with `BULK INSERT`. Place that file at the path referenced in the script (or update the path), and make sure the SQL Server service account can read it. Run `1_Create.sql` first — it drops and recreates the database.

---

## Query coverage (Q01–Q20)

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

Techniques used: multi-table JOINs, `CASE` classification, scalar subqueries, CTEs, `LAG` / `ROW_NUMBER` window functions, `TOP`, `HAVING` and KPI aggregation — all outputs are captured in `All_Output.pdf`.

---

<div align="center">

Prepared by **Mohamed Hany** · 16 December 2026 · `CentralSuperstoreDB` on `.\SQLEXPRESS`

</div>
