\
\
\
\
\
\
\
\
\
   
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    Image,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(r"C:\Users\ELmagic\Pictures\Mini 5\MiniProject5")
REP = ROOT / "reports"
REP.mkdir(parents=True, exist_ok=True)
M = json.loads((ROOT / "results" / "metrics.json").read_text(encoding="utf-8"))

KPI = M["kpi"]
EX = M["extra"]
CHECKS = M["checks"]


def qrows(qid):
    q = M["queries"][qid]
    return [dict(zip(q["columns"], r)) for r in q["rows"]]


def money(v, dec=2):
    if v is None:
        return "-"
    return f"${v:,.{dec}f}"


def num(v, dec=0):
    if v is None:
        return "-"
    return f"{v:,.{dec}f}"


def pct(v, dec=2):
    if v is None:
        return "-"
    return f"{v:,.{dec}f}%"


def cell(s):
    return str(s).replace("|", "/").replace("\n", " ")


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(cell(x) for x in r) + " |")
    return "\n".join(out)


                                                                              
                                             
                                                                              
q01 = qrows("Q01")
by_state = {r["State"]: r for r in q01}
txil = next(r for r in M["state_groups"] if r["Grp"] == "Texas + Illinois")
other11 = next(r for r in M["state_groups"] if r["Grp"] == "Other 11 States")
q11 = {r["Year"]: r for r in qrows("Q11")}
yaov = {r["Year"]: r for r in M["yearly_aov"]}
orders_growth_16 = (q11[2016]["TotalOrders"] - q11[2015]["TotalOrders"]) / q11[2015]["TotalOrders"] * 100
units_growth_16 = (q11[2016]["UnitsSold"] - q11[2015]["UnitsSold"]) / q11[2015]["UnitsSold"] * 100
aov_change_16 = (yaov[2016]["AvgOrderValue"] - yaov[2015]["AvgOrderValue"]) / yaov[2015]["AvgOrderValue"] * 100
profit_change_16 = (q11[2016]["TotalProfit"] - q11[2015]["TotalProfit"]) / abs(q11[2015]["TotalProfit"]) * 100
mi_in_profit = by_state["Michigan"]["TotalProfit"] + by_state["Indiana"]["TotalProfit"]
mi_in_share = mi_in_profit / KPI["TotalProfit"] * 100
q17 = qrows("Q17")
q17_lines = sum(r["OrderLines"] for r in q17)
q17_loss_lines = sum(r["LossMakingLines"] for r in q17)
q17_lost = sum(r["LostProfit"] for r in q17)
q17_rate = q17_loss_lines / q17_lines * 100
loss_cust_pct = EX["LossCustomers"] / EX["CustomersCount"] * 100
top10_share = M["top10_products_loss"]["Top10Sales"] / KPI["TotalSales"] * 100
season_sorted = sorted(M["seasonality"], key=lambda r: r["Month"])
season_by_sales = sorted(M["seasonality"], key=lambda r: -r["AvgMonthlySales"])
q4 = M["quarter_avg"]
nov16 = next(r for r in qrows("Q04") if r["YearMonth"] == "2016-11")
dec16 = next(r for r in qrows("Q04") if r["YearMonth"] == "2016-12")
loss_subcats = [r for r in qrows("Q06") if r["TotalProfit"] < 0]
loss_subcats_total = sum(r["TotalProfit"] for r in loss_subcats)


                                                                              
                       
                                                                              
def build_kpi_report():
    scorecard = [
        ["Total Sales", money(KPI["TotalSales"]), "SUM(FactSales.Sales)"],
        ["Total Profit", money(KPI["TotalProfit"]), "SUM(FactSales.Profit)"],
        ["Profit Margin", pct(KPI["ProfitMarginPct"]), "Total Profit / Total Sales x 100"],
        ["Total Orders", num(KPI["TotalOrders"]), "COUNT(DISTINCT OrderID)"],
        ["Total Customers", num(KPI["TotalCustomers"]), "COUNT(DISTINCT CustomerID via DimOrder)"],
        ["Total Products Sold", num(KPI["TotalProducts"]), "COUNT(DISTINCT ProductID)"],
        ["Total Units Sold", num(KPI["TotalUnitsSold"]), "SUM(FactSales.Quantity)"],
        ["Average Order Value", money(KPI["AvgOrderValue"]), "Total Sales / Total Orders"],
        ["Average Line Profit", money(KPI["AvgLineProfit"]), "AVG(FactSales.Profit) per order line"],
        ["Largest Single Line", money(KPI["MaxLineSales"]), "MAX(FactSales.Sales) - Canon copier, one line"],
        ["Average Discount (per line)", pct(KPI["AvgDiscountPct"]), "AVG(FactSales.Discount) - unweighted per line"],
        ["Loss-Making Lines", f"{num(EX['LossLines'])} of {num(EX['Lines'])} ({pct(KPI['LossMakingLinesPct'])})", "Lines with Profit < 0"],
        ["Profit on Losing Lines", money(EX["TotalLoss"]), "SUM(Profit) where Profit < 0"],
        ["Profit on Winning Lines", money(EX["TotalGain"]), "SUM(Profit) where Profit > 0"],
        ["Average Order Profit", money(EX["AvgOrderProfit"]), "Total Profit / Total Orders"],
        ["Customers with Net Loss", f"{num(EX['LossCustomers'])} of {num(EX['CustomersCount'])} ({loss_cust_pct:.1f}%)", "Customers whose summed profit < 0"],
        ["Average Product Profit", money(M["product_class"]["AvgProductProfit"]), "Total Profit / sold products (1,310)"],
    ]

    yearly_rows = []
    for y in sorted(q11):
        r = q11[y]
        yearly_rows.append([y, num(r["TotalOrders"]), num(r["ActiveCustomers"]), num(r["UnitsSold"]),
                            money(r["TotalSales"]), money(r["TotalProfit"]), pct(r["ProfitMarginPct"]),
                            pct(r["AvgDiscountPct"]),
                            "-" if r["YoYGrowthPct"] is None else pct(r["YoYGrowthPct"])])
    aov_rows = [[r["Year"], num(r["Orders"]), num(r["Units"]), money(r["AvgOrderValue"]),
                 money(r["AvgOrderProfit"]), money(r["SalesPerUnit"]), money(r["ProfitPerUnit"])] for r in M["yearly_aov"]]

    state_group_rows = [
        ["Texas + Illinois", num(txil["Lines"]), num(txil["Orders"]), num(txil["Customers"]), num(txil["Units"]),
         money(txil["Sales"]), money(txil["Profit"]), pct(txil["MarginPct"]), pct(txil["AvgDiscountPct"]), num(txil["LossLines"])],
        ["Other 11 states", num(other11["Lines"]), num(other11["Orders"]), num(other11["Customers"]), num(other11["Units"]),
         money(other11["Sales"]), money(other11["Profit"]), pct(other11["MarginPct"]), pct(other11["AvgDiscountPct"]), num(other11["LossLines"])],
    ]
    top_states = sorted(q01, key=lambda r: -r["TotalProfit"])[:3]
    bottom_states = sorted(q01, key=lambda r: r["TotalProfit"])[:2]

    seg_rows = [[r["Segment"], num(r["TotalOrders"]), num(r["ActiveCustomers"]), num(r["UnitsSold"]),
                 money(r["TotalSales"]), money(r["TotalProfit"]), pct(r["ProfitMarginPct"]),
                 money(r["AvgOrderValue"]), pct(r["AvgDiscountPct"])] for r in qrows("Q03")]

    cat_rows = [[r["Category"], num(r["OrderLines"]), pct(r["AvgDiscountPct"]), money(r["TotalSales"]),
                 money(r["TotalProfit"]), pct(r["ProfitMarginPct"])] for r in qrows("Q05")]
    loss_sub_rows = [[r["SubCategory"], r["Category"], money(r["TotalSales"]), money(r["TotalProfit"]),
                      pct(r["ProfitMarginPct"]), pct(r["AvgDiscountPct"])]
                     for r in sorted(loss_subcats, key=lambda x: x["TotalProfit"])]

    band_rows = [[r["DiscountBand"], num(r["OrderLines"]), pct(r["AvgDiscountPct"]), money(r["TotalSales"]),
                  money(r["TotalProfit"]), pct(r["ProfitMarginPct"]), num(r["LossMakingLines"])] for r in qrows("Q10")]

    quarter_rows = [[f"Q{r['Quarter']}", money(r["AvgQuarterSales"]), money(r["AvgQuarterProfit"])] for r in q4]

    md = f"""# KPI Report - Retail Sales and Profitability (Central Superstore)

**Database:** `CentralSuperstoreDB` on SQL Server Express `.\\SQLEXPRESS` | **Period:** orders 2013-2016 (shipments into January 2017) | **Source:** `Central_Superstore-1.xlsx`, sheet `Central_Region` (2,323 order lines, 1,175 orders, 629 customers, 1,310 products)

This report presents the headline KPIs of the Central region business, how each KPI is calculated in SQL, and how performance breaks down by year, geography, segment, category and discount level. Every figure below is live output from the 20 analytical queries in `sql/3_Analytical.sql` (see `results/Query_Results.xlsx` for the full result sets).

## 1. Executive scorecard

{md_table(["KPI", "Value", "Definition"], scorecard)}

**Headline reading:** the business sells half a million dollars with a thin 7.92% margin. Profit is positive only because the other eleven states earn about $78k at a 31% margin while Texas and Illinois lose about $38k at a -15% margin. Discounting is the single largest lever in the business: the average line is discounted 24.04% and roughly one line in three loses money.

## 2. How each KPI is calculated

{md_table(["KPI", "SQL definition", "Source query", "Interpretation"], [
    ["Total Sales", "SUM(FactSales.Sales)", "Q19", "Recognised revenue after discounts already applied in the source data"],
    ["Total Profit", "SUM(FactSales.Profit)", "Q19", "Net contribution after product cost embedded in the source Profit field"],
    ["Profit Margin %", "SUM(Profit) / SUM(Sales) x 100", "Q19, Q01-Q08", "Profitability per sales dollar; compare across states/categories"],
    ["Average Order Value", "SUM(Sales) / COUNT(DISTINCT OrderID)", "Q19, Q11 context", "Basket size; falling AOV with rising orders signals smaller, cheaper baskets"],
    ["Average Discount %", "AVG(FactSales.Discount) x 100", "Q19, Q05, Q10", "Simple per-line average (unweighted). A $10 line counts the same as a $10,000 line"],
    ["Loss-Making Lines %", "lines with Profit < 0 / all lines x 100", "Q19, Q10, Q17", "Share of order lines sold below cost"],
    ["Active Customers", "COUNT(DISTINCT CustomerID)", "Q03, Q11", "Unique buyers in the period/segment via DimOrder"],
    ["YoY / MoM Growth %", "(current - previous) / previous x 100 using LAG()", "Q11, Q18", "Window-function growth vs prior year/month"],
])}

> Note on Average Discount: it is the unweighted mean of line discounts, exactly as specified in the brief's KPI set. It is a pricing-behaviour indicator, not a sales-weighted discount rate.

## 3. Year-by-year performance

{md_table(["Year", "Orders", "Customers", "Units", "Sales", "Profit", "Margin", "Avg Discount", "Sales YoY"], yearly_rows)}

{md_table(["Year", "Orders", "Units", "Avg Order Value", "Avg Order Profit", "Sales/Unit", "Profit/Unit"], aov_rows)}

![Yearly profit, sales and margin](../charts/07_yearly_kpi.png)
*Figure 1 - Yearly profit (bars, margin in labels) and sales (line). Source: Q11.*

![Orders vs average order value](../charts/12_yearly_orders_aov.png)
*Figure 2 - Order count (bars) vs average order value (line). Source: Q11 and yearly AOV metric.*

- **2015 was the best year**: sales {money(q11[2015]['TotalSales'])}, profit {money(q11[2015]['TotalProfit'])} at {pct(q11[2015]['ProfitMarginPct'])} margin, with the highest average order value ({money(yaov[2015]['AvgOrderValue'])}).
- **2016 grew volume but not value**: orders rose {orders_growth_16:.1f}% ({num(q11[2015]['TotalOrders'])} to {num(q11[2016]['TotalOrders'])}) and units rose {units_growth_16:.1f}%, yet average order value fell {abs(aov_change_16):.1f}% to {money(yaov[2016]['AvgOrderValue'])} and profit fell {abs(profit_change_16):.1f}% to {money(q11[2016]['TotalProfit'])} ({pct(q11[2016]['ProfitMarginPct'])} margin). More, smaller orders - not a healthier business.
- 2013 was close to break-even ({money(q11[2013]['TotalProfit'])}, {pct(q11[2013]['ProfitMarginPct'])} margin) at the highest average discount of the four years ({pct(q11[2013]['AvgDiscountPct'])}). 2014 recovered to an 11.39% margin.

## 4. Geography scorecard

{md_table(["Group", "Lines", "Orders", "Customers", "Units", "Sales", "Profit", "Margin", "Avg Discount", "Loss Lines"], state_group_rows)}

![Profit by state](../charts/02_state_profit.png)
*Figure 3 - Total profit by state. Only Texas and Illinois are negative. Source: Q01.*

![Profit bridge](../charts/09_profit_bridge.png)
*Figure 4 - Profit bridge: Texas and Illinois erase most of the other eleven states' profit. Source: Q01.*

- Best profit states: {top_states[0]['State']} ({money(top_states[0]['TotalProfit'])}, {pct(top_states[0]['ProfitMarginPct'])} margin), {top_states[1]['State']} ({money(top_states[1]['TotalProfit'])}, {pct(top_states[1]['ProfitMarginPct'])}), {top_states[2]['State']} ({money(top_states[2]['TotalProfit'])}, {pct(top_states[2]['ProfitMarginPct'])}). Michigan + Indiana alone contribute {money(mi_in_profit)} profit - {mi_in_share:.1f}% of the company total profit.
- Loss states: {bottom_states[0]['State']} ({money(bottom_states[0]['TotalProfit'])}) and {bottom_states[1]['State']} ({money(bottom_states[1]['TotalProfit'])}). Combined, Texas + Illinois produce almost the same sales as the other eleven states ({money(txil['Sales'])} vs {money(other11['Sales'])}) but opposite profit.
- All {num(EX['LossLines'])} loss-making lines in the company sit in Texas + Illinois; the other eleven states have **zero** loss-making lines.

## 5. Customer segment scorecard

{md_table(["Segment", "Orders", "Customers", "Units", "Sales", "Profit", "Margin", "Avg Order Value", "Avg Discount"], seg_rows)}

- **Corporate** is the profit engine: {money(157995.81)} sales (from Q03 Corporate row) at {pct(11.84)} margin with the highest average order value ({money(454.01)}).
- **Consumer** is the largest segment by sales ({money(252031.43)}) but the least profitable ({pct(3.40)} margin, {money(417.27)} AOV) - it absorbs the deepest discounting outside the two loss states.
- **Home Office** is small but efficient: {pct(13.64)} margin on {money(91212.64)} sales, the lowest average discount ({pct(20.89)}).

## 6. Category and sub-category scorecard

{md_table(["Category", "Order Lines", "Avg Discount", "Sales", "Profit", "Margin"], cat_rows)}

![Category sales and margin](../charts/04_category_sales_margin.png)
*Figure 5 - Category sales (bars) vs profit margin (line). Source: Q05.*

Loss-making sub-categories (7 of 17, combined {money(loss_subcats_total)}):

{md_table(["Sub-Category", "Category", "Sales", "Profit", "Margin", "Avg Discount"], loss_sub_rows)}

Technology carries the business ({pct(19.77)} margin, {money(33697.43)} profit) powered by Copiers ({money(15608.84)} profit at {pct(41.89)} margin). Furniture is the problem category: {money(163797.16)} sales at a **negative** -1.75% margin with the highest average discount ({pct(29.74)}).

## 7. Discount KPI

{md_table(["Discount Band", "Lines", "Avg Discount", "Sales", "Profit", "Margin", "Loss Lines"], band_rows)}

- Undiscounted lines ({num(828)} lines) earn {pct(31.31)} margin and never lose money.
- The 10-20% band still earns {pct(12.39)}.
- The 30-40% band loses {money(-11598.84)} (-11.72%) and the 50-80% band loses {money(-40793.44)} (-135.26% - the loss exceeds the band's sales).
- Lines discounted 30% or more: {num(q17_lines)} lines, of which {num(q17_loss_lines)} ({q17_rate:.1f}%) lose money, destroying {money(q17_lost)} of profit (Q17).

![Profit by discount band](../charts/06_discount_bands.png)
*Figure 6 - Profit collapses above a 20% discount. Source: Q10.*

## 8. Monthly trend and seasonality

![Monthly sales and profit](../charts/01_monthly_trend.png)
*Figure 7 - Monthly sales (line, right axis) and profit (bars, left axis), 2013-2016. Source: Q04.*

{md_table(["Quarter", "Avg Quarterly Sales", "Avg Quarterly Profit"], quarter_rows)}

- Q4 is by far the biggest quarter (average sales {money(q4[3]['AvgQuarterSales'])} vs {money(q4[0]['AvgQuarterSales'])} in Q1) and the most profitable on average ({money(q4[3]['AvgQuarterProfit'])}), led by September, December and November (see seasonality in the Insights Report).
- Caution: the last two months of 2016 lost money despite strong sales - Nov 2016 {money(nov16['TotalProfit'])} on {money(nov16['TotalSales'])} sales; Dec 2016 {money(dec16['TotalProfit'])} on {money(dec16['TotalSales'])} sales (Q04). Peak-season discounting, not demand, is the constraint.
- February is structurally quiet (average monthly sales {money(season_by_sales[-1]['AvgMonthlySales'])}).

## 9. Data quality, reconciliation and reproducibility

{md_table(["Check", "Result"], [
    ["Core tables (dimensions + fact)", f"{CHECKS['core_tables']} (9 dimensions + FactSales; plus the audit staging table = {CHECKS['tables']} user tables)"],
    ["Foreign keys", f"{CHECKS['fks']} (10 relationships, all validated)"],
    ["Views / Stored procedures (bonus)", f"{CHECKS['views']} views / {CHECKS['procs']} procedures"],
    ["Indexes / CHECK constraints", f"{CHECKS['indexes']} indexes / {CHECKS['check_constraints']} CHECK constraints"],
    ["Financial tie-out staging vs fact", "Sales 501,239.8908 and Profit 39,706.3625 match exactly (difference 0.0000)"],
    ["Orphan rows on any foreign key", "0 on all 10 relationships"],
    ["Duplicate business keys", "0 (enforced by PK/UNIQUE constraints and verified in script 02)"],
    ["Orders with conflicting header values", "0 (each OrderID has exactly one customer/date/ship-mode/postal code)"],
])}

Rebuild the whole database and every number in this report with four scripts, in order:

```sql
sqlcmd -S ".\\SQLEXPRESS" -E -C -f 65001 -b -i sql\\1_Create.sql
sqlcmd -S ".\\SQLEXPRESS" -E -C -f 65001 -b -i sql\\2_Load.sql
sqlcmd -S ".\\SQLEXPRESS" -E -C -f 65001 -b -i sql\\3_Analytical.sql
sqlcmd -S ".\\SQLEXPRESS" -E -C -f 65001 -b -i sql\\4_Views.sql
```

Or run the single combined file `sql/MiniProject5_AllInOne.sql`. Full result sets are in `results/Query_Results.xlsx` and `results/csv/`.

## 10. Appendix - Live SSMS screenshots (author-captured)

The screenshots below are the author's own live SSMS result grids captured from `CentralSuperstoreDB` (source files in `sql/photo/`).

![SSMS load validation output](../sql/photo/Load/Screenshot 2026-12-15 231508.png)
*Figure S1 - SSMS output of `2_Load.sql`: row-count validation grid, staging/fact tie-out (Sales 501,239.8908, Profit 39,706.3625) and data-quality checks.*

![SSMS analytical output scroll 1](../sql/photo/Analytical/Screenshot 2026-12-15 232058.png)
*Figure S2 - SSMS result grids from `3_Analytical.sql` (scroll section 1): state sales, cities, segments and monthly trend.*

![SSMS analytical output scroll 2](../sql/photo/Analytical/Screenshot 2026-12-15 232217.png)
*Figure S3 - SSMS result grids from `3_Analytical.sql` (scroll section 2): categories, sub-categories, loss-making states, top products, shipping and discount bands.*

![SSMS analytical output scroll 3](../sql/photo/Analytical/Screenshot 2026-12-15 232307.png)
*Figure S4 - SSMS result grids from `3_Analytical.sql` (scroll section 3), including the Q19 executive KPI scorecard and Q20 top customers.*
"""
    return md


                                                                              
                              
                                                                              
def build_insights_report():
    tx, il = by_state["Texas"], by_state["Illinois"]
    mi, inn = by_state["Michigan"], by_state["Indiana"]
    furn_txil = next(r for r in M["category_group"] if r["Category"] == "Furniture" and r["Grp"] == "Texas + Illinois")
    furn_other = next(r for r in M["category_group"] if r["Category"] == "Furniture" and r["Grp"] == "Other 11 States")
    office_txil = next(r for r in M["category_group"] if r["Category"] == "Office Supplies" and r["Grp"] == "Texas + Illinois")
    office_other = next(r for r in M["category_group"] if r["Category"] == "Office Supplies" and r["Grp"] == "Other 11 States")
    tech_txil = next(r for r in M["category_group"] if r["Category"] == "Technology" and r["Grp"] == "Texas + Illinois")
    tech_other = next(r for r in M["category_group"] if r["Category"] == "Technology" and r["Grp"] == "Other 11 States")
    cons_txil = next(r for r in M["segment_group"] if r["Segment"] == "Consumer" and r["Grp"] == "Texas + Illinois")
    cons_other = next(r for r in M["segment_group"] if r["Segment"] == "Consumer" and r["Grp"] == "Other 11 States")
    corp_txil = next(r for r in M["segment_group"] if r["Segment"] == "Corporate" and r["Grp"] == "Texas + Illinois")
    top_loss_rows = [[f"{r['City']}, {r['State']}", money(r["Sales"]), money(r["Profit"]), pct(r["AvgDiscountPct"])] for r in M["top_loss_cities"]]
    q12_rows = [[r["ProfitClass"], num(r["ProductCount"]), money(r["TotalSales"]), money(r["TotalProfit"]), money(r["AvgSalesPerProduct"])] for r in qrows("Q12")]
    q09_rows = [[r["ShipMode"], num(r["TotalOrders"]), num(r["OrderLines"]), f"{r['AvgShipDays']:.2f}", f"{r['MinShipDays']}-{r['MaxShipDays']}",
                 money(r["TotalSales"]), money(r["TotalProfit"])] for r in qrows("Q09")]
    season_top = season_by_sales[:5]
    season_rows = [[r["MonthName"], money(r["AvgMonthlySales"]), money(r["AvgMonthlyProfit"])] for r in season_top]
    q10_rows = [[r["DiscountBand"], num(r["OrderLines"]), money(r["TotalProfit"]), pct(r["ProfitMarginPct"]), num(r["LossMakingLines"])] for r in qrows("Q10")]

    md = f"""# Business Insights Report - What the Data Says and What to Do Next

**Scope:** Central region retail sales, 2013-2016 (2,323 order lines, 1,175 orders). **Evidence base:** queries Q01-Q20 in `sql/3_Analytical.sql`; every number below can be traced to a query ID in brackets. **Headline:** the business is profitable in eleven states and structurally unprofitable in two, and the difference is almost entirely discounting policy - not demand, not shipping, not product mix alone.

![Profit bridge](../charts/09_profit_bridge.png)
*The whole story in one chart: the other eleven states earn {money(other11['Profit'])}; Texas ({money(tx['TotalProfit'])}) and Illinois ({money(il['TotalProfit'])}) give most of it back. Source: Q01.*

## Insight 1 - Two states sell as much as the other eleven combined, and lose money on every other dollar [Q01, Q07, Q13]

**Finding.** Texas and Illinois generate {money(txil['Sales'])} of sales - essentially identical to the other eleven states' {money(other11['Sales'])} - yet they lose {money(txil['Profit'])} ({pct(txil['MarginPct'])} margin) while the other eleven earn {money(other11['Profit'])} ({pct(other11['MarginPct'])} margin). Every one of the company's {num(EX['LossLines'])} loss-making lines is in Texas or Illinois (Q07 lists exactly these two states).

**Evidence.**

{md_table(["State", "Orders", "Sales", "Profit", "Margin", "Avg Discount", "Loss Lines"], [
    ["Texas", num(tx['TotalOrders']), money(tx['TotalSales']), money(tx['TotalProfit']), pct(tx['ProfitMarginPct']), pct(37.02), num(486)],
    ["Illinois", num(il['TotalOrders']), money(il['TotalSales']), money(il['TotalProfit']), pct(il['ProfitMarginPct']), pct(39.00), num(255)],
    ["Michigan (best profit state)", num(mi['TotalOrders']), money(mi['TotalSales']), money(mi['TotalProfit']), pct(mi['ProfitMarginPct']), pct(0.71), "0"],
    ["Indiana", num(inn['TotalOrders']), money(inn['TotalSales']), money(inn['TotalProfit']), pct(inn['ProfitMarginPct']), pct(0.00), "0"],
])}

{md_table(["Deepest loss city", "Sales", "Profit", "Avg Discount"], top_loss_rows)}

**So what.** This is a pricing-policy failure localised to two states, not a market problem: Houston, San Antonio, Chicago and Dallas together lose about {money(-10153.55-7299.05-6654.57-2846.53)} while discounting 36-38% on average. Michigan and Indiana prove the same catalogue sells at {pct(mi['ProfitMarginPct'])}-{pct(inn['ProfitMarginPct'])} margins when discounts stay near zero. Until Texas/Illinois pricing is reset, roughly two-thirds of the company's gross profit is recycled into those two states' losses every year - and the pattern holds in all four years (Texas+Illinois lost money in 2013, 2014, 2015 and 2016; see `year_groups` in `results/metrics.json`).

## Insight 2 - There is a hard discount cliff at 30%, and the business falls off it on 643 lines [Q10, Q17]

**Finding.** Profitability is stable up to a 20% discount and collapses immediately above it. Lines discounted 30% or more are almost guaranteed losses.

{md_table(["Discount band", "Lines", "Profit", "Margin", "Loss Lines"], q10_rows)}

**Evidence (Q17).** Of the {num(q17_lines)} lines discounted at least 30%, {num(q17_loss_lines)} ({q17_rate:.1f}%) lose money and destroy {money(q17_lost)} of profit. The worst band, 60-80% (438 lines), loses {money(-36483.69)} on only {money(23608.46)} of sales - i.e. the company pays customers to take Binders and fasteners. Even the mildest heavy band (30-32%, 174 lines) is 93.1% loss-making. By contrast **zero** undiscounted lines lose money, and the no-discount band alone contributes {money(76125.44)} profit.

**So what.** Discounts above 20% are not driving incremental profit in this catalogue - list prices appear to carry enough margin at 0-20% discount (blended {pct(31.31)} at zero discount) that anything deeper simply sells below cost. Deep discounts are concentrated in Texas/Illinois (their average discount is ~38% vs ~0.2% elsewhere), which is exactly Insight 1's mechanism.

## Insight 3 - Furniture is a top-3 revenue category that earns nothing [Q05, Q06, category x state]

**Finding.** Furniture sells {money(163797.16)} (32.7% of company sales) with the highest average discount ({pct(29.74)}) and the only negative category margin ({pct(-1.75)}, {money(-2871.05)} profit). Technology, by contrast, sells a similar amount ({money(170416.31)}) at {pct(19.77)} margin.

**Evidence.** Split by geography, Furniture earns {money(furn_other['Profit'])} in the other eleven states but loses {money(furn_txil['Profit'])} in Texas+Illinois at a {pct(furn_txil['AvgDiscountPct'])} average discount. The same pattern hits Office Supplies ({money(office_other['Profit'])} vs {money(office_txil['Profit'])}) - only Technology stays profitable in Texas+Illinois ({money(tech_txil['Profit'])}) because its discounting there is milder ({pct(tech_txil['AvgDiscountPct'])}). Inside Furniture, Chairs ({money(6592.72)}) subsidises Tables ({money(-3559.65)}), Furnishings ({money(-3906.22)}), Appliances ({money(-2638.62)}) and Bookcases ({money(-1997.90)}) [Q06].

**So what.** Furniture does not have a demand problem; it has a price-discipline problem in two states, concentrated in bulky sub-categories where a percentage discount destroys more dollars. Category-level growth targets for Furniture should be replaced by margin floors until Texas/Illinois pricing is fixed.

![Category sales and margin](../charts/04_category_sales_margin.png)
*Figure - Category sales vs margin. Source: Q05.*

## Insight 4 - Seven sub-categories bleed {money(loss_subcats_total)}; the rest are healthy [Q06]

**Finding.** 7 of 17 sub-categories lose money. They are not random: Binders and Appliances are discount-driven losses (average discounts {pct(50.93)} and {pct(44.88)}), while Tables, Bookcases and Furnishings combine low margins with persistent discounting. The profitable engine is Copiers ({money(15608.84)}, {pct(41.89)}), Phones ({money(12323.03)}), Accessories ({money(7251.63)}) and Paper ({money(6971.90)}) - all Technology/Office lines with single-digit-to-low-teen discounts.

![Sub-category profit ranking](../charts/05_subcategory_profit.png)
*Figure - Sub-category profit. Source: Q06.*

**So what.** A sub-category watchlist already exists in the data (Q06 sorted by profit). The fix differs by cause: Binders needs discount caps (it sells {money(56923.28)} and still loses money), Tables/Furnishings need list-price or cost review, and Supplies (small, {money(-661.89)}) is a range-rationalisation candidate.

## Insight 5 - 2016 bought growth with smaller baskets and gave the profit back [Q11]

**Finding.** Sales were flat in 2016 ({money(q11[2016]['TotalSales'])} vs {money(q11[2015]['TotalSales'])} in 2015, {pct(q11[2016]['YoYGrowthPct'])} YoY) but the mix deteriorated sharply: orders +{orders_growth_16:.1f}%, units +{units_growth_16:.1f}%, average order value {money(yaov[2015]['AvgOrderValue'])} to {money(yaov[2016]['AvgOrderValue'])} ({aov_change_16:.1f}%), profit {money(q11[2015]['TotalProfit'])} to {money(q11[2016]['TotalProfit'])} ({profit_change_16:.1f}%). Profit per order fell from {money(yaov[2015]['AvgOrderProfit'])} to {money(yaov[2016]['AvgOrderProfit'])}.

**Evidence.** The year also ended weakly: November 2016 lost {money(nov16['TotalProfit'])} and December 2016 lost {money(dec16['TotalProfit'])} despite {money(nov16['TotalSales'])} / {money(dec16['TotalSales'])} of sales [Q04] - peak-season volume bought with discounting in the loss states.

![Orders vs average order value](../charts/12_yearly_orders_aov.png)
*Figure - More orders, smaller baskets in 2016. Source: Q11.*

**So what.** 2016's order growth was low quality. Growth levers (more orders) worked; basket-building (attach, bundles, minimums) did not. Any repeat of the 2016 playbook should be judged on profit per order, not orders.

## Insight 6 - Q4 seasonality is large, real, and currently monetised badly at year-end [Q04, Q18, seasonality metrics]

**Finding.** Average quarterly sales rise from {money(q4[0]['AvgQuarterSales'])} in Q1 to {money(q4[3]['AvgQuarterSales'])} in Q4, and average quarterly profit peaks at {money(q4[3]['AvgQuarterProfit'])}. The strongest average months are:

{md_table(["Month", "Avg Monthly Sales", "Avg Monthly Profit"], season_rows)}

**So what.** September-December is when the Central business is made - but the Nov/Dec 2016 losses show peak demand being discounted away in Texas/Illinois exactly when willingness-to-pay is highest. Seasonality argues for *less* promotional depth in Q4, with availability and basket offers instead. February (avg {money(season_by_sales[-1]['AvgMonthlySales'])} sales) is the natural window for range/pricing fixes without peak-season risk.

![Seasonality](../charts/08_seasonality.png)
*Figure - Average sales by calendar month. September-December dominate.*

## Insight 7 - Revenue is concentrated in a few winners; a third of the catalogue loses money [Q08, Q12, Q14]

**Finding.** The top 10 products by sales contribute {money(M['top10_products_loss']['Top10Sales'])} ({top10_share:.1f}% of company sales), yet 3 of them lose {money(M['top10_products_loss']['LossProductsProfit'])} combined - including the #2 seller (Lexmark MX611dhe, {money(14279.92)} sales, {money(-1189.99)} profit) and GBC DocuBind P400 ({money(-3048.62)}) [Q08]. At catalogue level, 396 of 1,310 products (30.2%) are net loss-makers with {money(151153.06)} of sales and {money(-39064.27)} profit (Loss class, Q12), while only 27 products are "High Profit" (>= $500) - though they contribute {money(32928.95)}.

{md_table(["Profit class", "Products", "Sales", "Profit", "Avg Sales/Product"], q12_rows)}

**So what.** The catalogue has a profitable core (Copiers/Phones/Chairs winners such as the Canon imageCLASS 2200 at {money(17499.95)} sales / {money(8399.98)} profit, one line, zero discount [Q08/Q14]) and a long loss tail that pricing governance never reaches. {num(M['product_class']['AboveAvgCount'])} products beat the {money(M['product_class']['AvgProductProfit'])} average product profit (Q14) - range decisions should start from that list, not from sales rankings.

![Product profit classes](../charts/10_product_classes.png)
*Figure - Count and profit by product class. Source: Q12.*

## Insight 8 - Consumers bring scale; Corporate brings profit; 234 customers lose money overall [Q03, Q20, segment x state]

**Finding.** Consumer is the biggest segment ({money(252031.43)} sales, 604 orders) but earns only {pct(3.40)} margin. Corporate earns {money(18703.90)} at {pct(11.84)} margin with the best AOV ({money(454.01)}), and Home Office earns {pct(13.64)} on just {money(91212.64)} sales [Q03]. Split by geography, the worst cell in the business is Consumer in Texas+Illinois: {money(cons_txil['Sales'])} sales losing {money(cons_txil['Profit'])} ({pct(cons_txil['MarginPct'])} margin), versus Consumer elsewhere earning {money(cons_other['Profit'])} at {pct(cons_other['MarginPct'])}.

At customer level, {num(EX['LossCustomers'])} of {num(EX['CustomersCount'])} customers ({loss_cust_pct:.1f}%) are net loss-making across 2013-2016, and {num(EX['AnyLossCustomers'])} customers bought at least one loss-making line. Even the Top-10-by-sales customer list contains 2 net losers (Becky Martin: {money(10539.90)} sales, {money(-1878.79)} profit; Sean Braxton: {money(-761.99)}) while Tamara Chand ({money(18437.14)} / {money(8745.06)}) and Adrian Barton ({money(12181.59)} / {money(5362.61)}) show top customers can be highly profitable [Q20].

**So what.** Segment growth targets alone will mislead: Consumer growth in Texas/Illinois destroys value, while Corporate/Home Office growth anywhere adds it. Customer-level P&L (already computable via `vw_SalesDetail`, script 04) should gate tenders and renewals.

## Insight 9 - Small states are healthy; shipping speed is not the problem [Q13, Q15, Q09]

**Finding.** Nine states sell below the {money(38556.91)} average-state-sales benchmark (Q15) - yet **all nine are profitable** with margins of 25-36%. The tiering in Q13 therefore flatters Texas (Tier 1 on sales, loss-making) and understates the small-state tail: North Dakota ({money(919.91)} sales, {pct(25.02)} margin, 2 orders) will never move the total, but it loses nothing. Shipping performance (Q09) shows margins are similar across modes (Same Day {pct(7.50)}, First Class {pct(6.31)}, Second Class {pct(8.80)}, Standard {pct(7.96)}) while Standard Class carries 61.95% of lines - speed is a service choice here, not a profit lever.

{md_table(["Ship Mode", "Orders", "Lines", "Avg Days", "Day Range", "Sales", "Profit"], q09_rows)}

**So what.** Do not chase state sales tiers; replicate small-state *pricing* (near-zero discounts, 25%+ margins) into the two big loss states. And do not expect shipping upgrades to fix profitability - the leak is in the price, not the parcel.

## Recommendations (prioritised)

{md_table(["#", "Action", "Evidence", "Expected effect / first step"], [
    ["R1", "Hard discount guardrails: auto-approve only <=20%; 21-29% needs manager approval; >=30% needs finance sign-off with a margin floor per sub-category. Reset Texas/Illinois discounting toward the 10-20% band.", "Q10/Q17: >=30% lines are 97%+ loss-making; TX/IL avg discount ~38% vs ~0.2% elsewhere", "Stops the {money(q17_lost)} heavy-discount bleed. First step: enforce in quoting for TX/IL Consumer accounts; monitor via Q10 weekly."],
    ["R2", "Sub-category turnaround boards for the 7 loss sub-categories: Binders (cap discount, bundle), Tables/Furnishings/Bookcases/Appliances (list-price and cost review), Supplies (range exit review).", "Q06 loss list totalling {money(loss_subcats_total)}", "Returns Furniture toward its ex-TX/IL economics ({money(furn_other['Profit'])} profit pool). First step: reprice Binders bundles in Q1 (quiet season)."],
    ["R3", "Copy the Michigan/Indiana pricing playbook into Texas/Illinois city by city (Houston, San Antonio, Chicago, Dallas first).", "MI {pct(mi['ProfitMarginPct'])} / IN {pct(inn['ProfitMarginPct'])} margins at ~0% discount; loss cities table above", "Each point of TX/IL margin recovered on ~{money(txil['Sales'])} sales is worth ~{money(txil['Sales']*0.01)}. First step: pilot capped pricing in Houston."],
    ["R4", "Customer profitability management: quarterly customer P&L from vw_SalesDetail; watchlist for the 234 net-loss customers; deal desks for top-10 accounts that lose money.", "234/629 customers net negative; 2 of top-10 customers lose money (Q20)", "Prevents renewals that grow losses. First step: review Becky Martin / Sean Braxton terms; set account margin floors."],
    ["R5", "Fix growth quality and Q4 execution: basket/minimum-orderValue targets to restore AOV toward the 2015 level ({money(yaov[2015]['AvgOrderValue'])}); replace Nov/Dec deep discounts with bundles/attach offers.", "2016: orders +{orders_growth_16:.1f}% but AOV {aov_change_16:.1f}%, profit {profit_change_16:.1f}%; Nov/Dec 2016 losses (Q04/Q11)", "Recovers profit per order (2015: {money(yaov[2015]['AvgOrderProfit'])} vs 2016: {money(yaov[2016]['AvgOrderProfit'])}). First step: Q4 promo calendar with margin floor."],
    ["R6", "Institutionalise the reporting layer: run vw_ExecutiveKPI monthly, Q10/Q17 weekly in peak, Q06/Q12 quarterly for range decisions; keep the canonical product-name rule for the 16 multi-name products.", "Views/procs in script 04; cleaning rules in script 02", "Makes R1-R5 measurable. First step: schedule the four stored procedures as the standard management pack."],
])}

## Risks, limitations and honest caveats

- **Correlation, not proven causation.** Discounts may be *assigned* where deals are hardest (Texas/Illinois), so part of the discount/profit link could reflect deal mix. The within-state evidence (Q10 bands hold company-wide; zero loss lines outside TX/IL; Technology still profitable in TX/IL at lower discounts) makes a pure mix story unlikely, but a controlled price pilot (R3) is the way to prove it.
- **Average Discount is unweighted** (per line). Sales-weighted discount rates would differ slightly; conclusions are unchanged because the loss-line counts tell the same story.
- **No cost, returns, shipping-cost or overhead fields** exist in the source beyond the embedded Profit figure, so margins are contribution-style, not fully-loaded net profit. Recommendations target the fields that exist.
- **Snapshot dimensions.** Customers/products/states are current-state dimensions (no SCD history); a customer who moved states would be attributed to the recorded postal code only.
- **Period effects.** 2013-2016 only; the 2016 basket deterioration may partly reflect mix shifts not observable in these fields.

## Appendix - insight to query traceability

{md_table(["Insight", "Primary queries"], [
    ["1. Two-state discount trap", "Q01, Q07, Q13 (+ Q02 cities)"],
    ["2. 30% discount cliff", "Q10, Q17"],
    ["3. Furniture earns nothing", "Q05, Q06, category x state metric"],
    ["4. Seven bleeding sub-categories", "Q06"],
    ["5. Low-quality 2016 growth", "Q11, Q04, Q18"],
    ["6. Q4 seasonality", "Q04, Q18, seasonality metrics"],
    ["7. Catalogue concentration / loss tail", "Q08, Q12, Q14, Q16"],
    ["8. Segment & customer profitability", "Q03, Q20, segment x state metric"],
    ["9. Small healthy states; shipping", "Q13, Q15, Q09"],
])}

## Appendix B - Live SSMS screenshots (author-captured)

The screenshots below are the author's own live SSMS result grids from `3_Analytical.sql` (source files in `sql/photo/Analytical/`), included as direct evidence for the findings above.

![SSMS analytical output scroll 1](../sql/photo/Analytical/Screenshot 2026-12-15 232058.png)
*Figure S1 - Live SSMS grids (scroll section 1): state sales (Q01), most profitable cities (Q02), customer segments (Q03) and monthly trend (Q04).*

![SSMS analytical output scroll 2](../sql/photo/Analytical/Screenshot 2026-12-15 232217.png)
*Figure S2 - Live SSMS grids (scroll section 2): category and sub-category profitability (Q05/Q06), loss-making states Texas and Illinois (Q07), top 10 products (Q08), shipping performance (Q09) and discount bands (Q10).*

![SSMS analytical output scroll 3](../sql/photo/Analytical/Screenshot 2026-12-15 232307.png)
*Figure S3 - Live SSMS grids (scroll section 3): below-average states (Q15), top product per category (Q16), high-discount loss lines (Q17), month-over-month growth (Q18), executive KPI scorecard (Q19) and top 10 customers (Q20).*
"""
    return md


                                                                              
                                                         
                                                                              
def build_doc_report():
    table_rows = [
        ["DimCategory", "Product category", "CategoryID", "-", "3"],
        ["DimSubCategory", "Product sub-category", "SubCategoryID", "CategoryID -> DimCategory", "17"],
        ["DimProduct", "Product (natural key)", "ProductID", "SubCategoryID -> DimSubCategory", "1,310"],
        ["DimCustomer", "Customer (natural key)", "CustomerID", "-", "629"],
        ["DimState", "US state + region", "StateID", "-", "13"],
        ["DimLocation", "Postal code location", "PostalCode (CHAR(5))", "StateID -> DimState", "195"],
        ["DimShipMode", "Shipping service level", "ShipModeID", "-", "4"],
        ["DimDate", "Calendar day (utility)", "DateKey (YYYYMMDD)", "-", "1,826"],
        ["DimOrder", "Order header", "OrderID", "CustomerID, OrderDateKey, ShipDateKey, ShipModeID, PostalCode", "1,175"],
        ["FactSales", "Sales order line (fact)", "SalesLineID", "OrderID -> DimOrder; ProductID -> DimProduct", "2,323"],
    ]
    rel_rows = [
        ["DimCategory.CategoryID", "DimSubCategory.CategoryID", "1:N", "A category groups many sub-categories"],
        ["DimSubCategory.SubCategoryID", "DimProduct.SubCategoryID", "1:N", "A sub-category groups many products"],
        ["DimProduct.ProductID", "FactSales.ProductID", "1:N", "A product appears on many order lines"],
        ["DimCustomer.CustomerID", "DimOrder.CustomerID", "1:N", "A customer places many orders"],
        ["DimDate.DateKey", "DimOrder.OrderDateKey", "1:N (role-playing)", "Order date of many orders"],
        ["DimDate.DateKey", "DimOrder.ShipDateKey", "1:N (role-playing)", "Ship date of many orders"],
        ["DimShipMode.ShipModeID", "DimOrder.ShipModeID", "1:N", "A ship mode serves many orders"],
        ["DimLocation.PostalCode", "DimOrder.PostalCode", "1:N", "Many orders ship to one postal code"],
        ["DimState.StateID", "DimLocation.StateID", "1:N", "A state contains many postal codes"],
        ["DimOrder.OrderID", "FactSales.OrderID", "1:N", "An order header has many order lines"],
    ]
    fd_rows = [
        ["OrderID -> CustomerID, OrderDate, ShipDate, ShipMode, PostalCode, City, State", "Order header is functionally dependent on the order only (verified: 0 conflicting values in staging)"],
        ["PostalCode -> City, StateID; StateID -> Region, Country", "Location FDs; Region/Country depend on State, not on PostalCode transitively stored"],
        ["SubCategoryID -> CategoryID; ProductID -> SubCategoryID, ProductName", "Product hierarchy FDs (ProductID prefix also encodes category, but the FK chain is the enforced path)"],
        ["CustomerID -> CustomerName, Segment", "Customer FDs (Segment restricted by CHECK to Consumer/Corporate/Home Office)"],
        ["SalesLineID (source Row ID) -> OrderID, ProductID, Quantity, Sales, Discount, Profit", "Fact grain: (OrderID, ProductID) is also unique in this dataset (verified, 0 duplicate pairs)"],
    ]
    nf_rows = [
        ["1NF", "Flat Excel repeats customer/state/category text on every line; values are atomic but entities are repeated.", "One row per entity in dimensions; FactSales grain = one order line with PK SalesLineID. No repeating groups."],
        ["2NF", "In a composite-key world (OrderID, ProductID), order attributes depend only on OrderID (partial dependency).", "Order attributes live in DimOrder (PK OrderID); FactSales measures depend on the full line key. No partial dependencies."],
        ["3NF", "Transitive chains: PostalCode -> StateName -> Region/Country; ProductID -> SubCategory -> Category; line -> CustomerID -> Segment.", "Chains broken into FK hops: DimLocation.StateID -> DimState; DimProduct.SubCategoryID -> DimSubCategory.CategoryID; DimOrder.CustomerID -> DimCustomer. Non-key attributes depend only on their own table's key."],
        ["BCNF", "Every determinant must be a candidate key.", "All determinants are PKs/UKs (CategoryName, SubCategoryName, StateName, ShipModeName, FullDate are UNIQUE). Only DimDate descriptive attributes (MonthName, YearMonth...) are derived from FullDate - a documented, controlled calendar denormalisation."],
        ["Controlled exceptions", "Staging table stg_Central_Superstore (flat, as-loaded) is retained for audit/reload; DimDate derived columns convenience reporting.", "Neither is part of the analytical core model; the 10 core tables satisfy 3NF/BCNF."],
    ]
    etl_rows = [
        ["Row ID", "FactSales.SalesLineID", "Direct (source line key)"],
        ["Order ID + Customer ID/Name/Segment + Order/Ship Date + Ship Mode + Postal Code/City/State", "DimOrder + DimCustomer + DimLocation/DimState + DimShipMode + DimDate keys", "Grouped by OrderID (MAX wins; verified conflict-free); dates converted to YYYYMMDD keys"],
        ["State / Region / Country", "DimState (StateID surrogate, ordered by name)", "Grouped by StateName"],
        ["Postal Code / City", "DimLocation (PostalCode CHAR(5) PK)", "Zero-padded to 5 chars; joined to DimState"],
        ["Category / Sub-Category / Product ID / Product Name", "DimCategory -> DimSubCategory -> DimProduct", "Surrogate IDs by ROW_NUMBER; product name cleaned (NBSP->space, TRIM, most-frequent name)"],
        ["Quantity / Sales / Discount / Profit", "FactSales measures", "DECIMAL(12,4) exact precision; CHECKs Quantity>0, Sales>=0, 0<=Discount<=1"],
    ]
    view_rows = [
        ["vw_SalesDetail", "One flat analysis-ready row per order line (dates, customer, product, city/state, ship mode, measures)"],
        ["vw_StateSalesSummary", "State KPI summary (orders, customers, units, sales, profit, margin, avg discount)"],
        ["vw_MonthlySalesSummary", "Monthly KPI summary"],
        ["vw_ProductPerformance", "Product KPIs incl. ProfitClass (Loss/Low/Medium/High)"],
        ["vw_ExecutiveKPI", "Single-row executive scorecard (Q19)"],
    ]
    proc_rows = [
        ["sp_GetStatePerformance", "@StateName (optional = NULL for all states)"],
        ["sp_GetCategorySalesByDateRange", "@StartDate, @EndDate (required)"],
        ["sp_GetCategoryKPI", "@CategoryName in; @TotalSales/@TotalProfit/@ProfitMarginPct OUTPUT"],
        ["sp_GetTopProducts", "@TopN (default 10), @CategoryName (optional)"],
    ]
    trace_rows = []
    for i in range(1, 21):
        qid = f"Q{i:02d}"
        q = M["queries"][qid]
        trace_rows.append([qid, q["title"], " / ".join("JOIN" in t or "CASE" in t or "CTE" in t or "LAG" in t or "TOP" in t or "Subquery" in t or "Aggregation" in t or "KPI" in t or "DATEDIFF" in t or "Window" in t or "ROW_NUMBER" in t or "HAVING" in t or "filter" in t.lower() for t in [t.strip() for t in q.get("tags", [])] ) if False else qid, q["row_count"]])
                                                                                                   
    trace_rows = [[f"Q{i:02d}", M["queries"][f'Q{i:02d}']['title'], M["queries"][f'Q{i:02d}']['row_count']] for i in range(1, 21)]

    md = f"""# Documentation - Relationships, Normalization and Design Decisions

**Database:** `CentralSuperstoreDB` (SQL Server Express `.\\SQLEXPRESS`) | **Scripts:** `sql/1_Create.sql` (DDL), `sql/2_Load.sql` (ETL), `sql/3_Analytical.sql` (Q01-Q20), `sql/4_Views.sql` (bonus layer)

This document explains the relational design: the tables and their grains, every relationship with cardinality, the functional dependencies found in the source data, how the schema satisfies 1NF/2NF/3NF/BCNF, the ETL mapping from Excel, data-quality rules, constraints/indexes, and how to reproduce everything.

## 1. Source profile (verified from the Excel file)

{md_table(["Fact", "Value"], [
    ["Source file / sheet", "Central_Superstore-1.xlsx / Central_Region"],
    ["Rows x columns (flat grain)", "2,323 rows x 21 columns - grain is one sales order line"],
    ["Order dates / ship dates", "2013-2016 orders; shipments into January 2017; ship date never before order date"],
    ["Orders / customers / products", "1,175 orders / 629 customers / 1,310 products"],
    ["Geography", "13 states, all Region = Central, Country = United States; 195 postal codes; 186 (City, State) pairs but only 181 distinct city names (5 names repeat across states)"],
    ["Catalogue", "3 categories, 17 sub-categories, 4 ship modes"],
    ["Keys in source", "Row ID unique per line; (Order ID, Product ID) also unique - verified, no duplicates, no nulls"],
])}

## 2. Target schema (10 tables: 9 dimensions + 1 fact)

{md_table(["Table", "Grain / meaning", "Primary key", "Foreign keys", "Rows"], table_rows)}

![Schema diagram](../sql/photo/CentralSuperstore_Schema/CentralSuperstore_Schema.png)
*Figure - CentralSuperstoreDB schema captured by the author from the SSMS database diagram `CentralSuperstore_Schema` (10 core tables, 10 foreign keys, plus the isolated staging table on the right). Source: `sql/photo/CentralSuperstore_Schema/CentralSuperstore_Schema.png`.*

Design notes:

- **FactSales** is the only fact table; its grain is one sales order line (source Row ID preserved as `SalesLineID`). Measures are `Quantity`, `Sales`, `Discount`, `Profit` with exact `DECIMAL(12,4)` precision from the source.
- **DimOrder** is an order-header dimension. This is the key normalization move: customer, order date, ship date, ship mode and postal code are attributes *of the order*, not of each line, so they are stored once per order (1,175 rows) instead of repeated on 2,323 fact rows.
- **DimDate** is a standard utility calendar (2013-01-01 to 2017-12-31, 1,826 days) used twice through DimOrder (`OrderDateKey`, `ShipDateKey`) - a role-playing dimension.
- **Staging** (`dbo.stg_Central_Superstore`, flat as-loaded copy of the Excel sheet) is retained for audit and reload only; it is not part of the analytical model.

## 3. Relationships and cardinality

{md_table(["Child FK column", "References (parent PK)", "Cardinality", "Business meaning"], rel_rows)}

Every relationship is declared as a real `FOREIGN KEY` constraint in script 01 and validated after load (0 orphans on all 10 - see section 7). Star/snowflake reading: `FactSales` joins `DimOrder` (for who/when/where/how shipped) and `DimProduct` (for what), and each dimension chains upward (`DimProduct -> DimSubCategory -> DimCategory`; `DimLocation -> DimState`).

## 4. Functional dependencies verified in the data

{md_table(["Functional dependency", "Implication"], fd_rows)}

These FDs were tested directly on the staging data before designing the schema (e.g. every OrderID maps to exactly one customer/date/ship-mode/postal code; every PostalCode maps to exactly one city/state). The schema stores each dependent attribute exactly once, under its determinant.

## 5. Normalization analysis

{md_table(["Normal form", "Problem in the flat source", "Resolution in CentralSuperstoreDB"], nf_rows)}

Concrete transitive dependencies eliminated:

- `PostalCode -> StateName -> {{Region, Country}}`: Region/Country moved to `DimState`; `DimLocation` only carries `StateID`.
- `ProductID -> SubCategoryName -> CategoryName`: category text removed from `DimProduct`; reached via `SubCategoryID -> CategoryID` (the ProductID prefix FUR/OFF/TEC also encodes category, but the FK chain is the enforced, documented path).
- `OrderID -> {{CustomerID, dates, ShipMode, PostalCode}}` at line level: moved to `DimOrder`, removing the partial dependency on a composite line key and cutting repeated storage roughly in half for order-level facts.
- `CustomerID -> {{CustomerName, Segment}}` and `ShipModeID -> ShipModeName`: single-row dimensions; the fact/order tables store keys only.

## 6. Keys, constraints and indexes

- **Primary keys:** as listed in section 2 (surrogate `INT` keys for Category/SubCategory/State/ShipMode assigned deterministically by name order; natural keys kept for `ProductID`, `CustomerID`, `OrderID`, `PostalCode`).
- **Unique constraints:** `DimCategory.CategoryName`, `DimSubCategory.SubCategoryName`, `DimState.StateName`, `DimShipMode.ShipModeName`, `DimDate.FullDate`.
- **CHECK constraints (8):** Segment in (Consumer, Corporate, Home Office); PostalCode is 5 digits; DimDate Quarter 1-4 and Month 1-12; DimOrder ShipDateKey >= OrderDateKey; FactSales Quantity > 0, Sales >= 0, Discount between 0 and 1.
- **Indexes (9):** `IX_FactSales_OrderID`, `IX_FactSales_ProductID`, `IX_DimOrder_CustomerID`, `IX_DimOrder_OrderDateKey`, `IX_DimOrder_ShipDateKey`, `IX_DimOrder_ShipModeID`, `IX_DimOrder_PostalCode`, `IX_DimLocation_StateID`, `IX_DimProduct_SubCategory` - one per FK column used in joins/filters.

## 7. ETL mapping and data-quality rules

{md_table(["Excel columns", "Target", "Rule"], etl_rows)}

Data-quality rules applied during load (script 02), each verified in its validation section:

1. **Product names:** non-breaking spaces (`NCHAR(160)`) replaced by normal spaces and trimmed. 16 ProductIDs appear under two different names; the canonical name is the most frequent (ties alphabetical) - exactly 16 such products detected before and after cleaning, 0 NBSP remaining in `DimProduct`.
2. **Postal codes:** stored `CHAR(5)`, zero-padded (source values are numeric; US ZIPs need leading-zero safety).
3. **Money precision:** `DECIMAL(12,4)` preserves source totals exactly - staging vs fact tie-out is 0.0000 on both Sales (501,239.8908) and Profit (39,706.3625).
4. **Order headers:** DimOrder built by grouping staging by OrderID; a dedicated check proves 0 orders have conflicting customer/date/ship-mode/postal/city/state values.
5. **No silent row loss:** row counts per table (3 / 17 / 1,310 / 629 / 13 / 195 / 4 / 1,826 / 1,175 / 2,323), 0 orphans on all 10 FKs, 0 duplicate business keys, 0 duplicate (OrderID, ProductID) fact lines.

## 8. Reporting layer (bonus, script 04)

**Views**

{md_table(["View", "Purpose"], view_rows)}

**Stored procedures**

{md_table(["Procedure", "Parameters"], proc_rows)}

Verified output of all views/procedures: `results/views_procedures_output.txt`.

## 9. Query traceability (Q01-Q20)

{md_table(["Query", "Title", "Result rows"], trace_rows)}

Techniques used across the set: multi-table joins (product hierarchy, order->location->state chains), `CASE` banding/classification (Q10, Q12, Q13, Q17), scalar subqueries against CTE benchmarks (Q14, Q15), window functions `LAG`/`ROW_NUMBER` (Q11, Q16, Q18), `HAVING` filtering (Q07), `TOP` (Q02, Q08, Q14, Q20) and KPI aggregation (Q19). This exceeds the brief minimums (>=10 queries, >=2 joins, >=1 CASE, >=1 subquery).

## 10. Reproducibility runbook

```sql
sqlcmd -S ".\\SQLEXPRESS" -E -C -f 65001 -b -i sql\\1_Create.sql
sqlcmd -S ".\\SQLEXPRESS" -E -C -f 65001 -b -i sql\\2_Load.sql
sqlcmd -S ".\\SQLEXPRESS" -E -C -f 65001 -b -i sql\\3_Analytical.sql
sqlcmd -S ".\\SQLEXPRESS" -E -C -f 65001 -b -i sql\\4_Views.sql
```

- Script 02 loads staging with `BULK INSERT` from `data/stg_Central_Superstore.tsv`, a tab-delimited export of the Excel sheet generated by `scripts/etl_prepare.py` (the SQL Server service account needs read access to that file). Re-running scripts 01-02 rebuilds the database from scratch (script 01 drops and recreates `CentralSuperstoreDB`).
- `sql/MiniProject5_AllInOne.sql` concatenates scripts 01-04 for one-shot execution.
- Author-captured live SSMS screenshots are embedded in Appendix 12 below (source files in `sql/photo/`, organised by script). Q04 and Q18 return 48 rows each.
- Supporting exports: `results/Query_Results.xlsx`, `results/csv/Q01-Q20.csv`, `results/load_validation_output.txt`, `results/views_procedures_output.txt`, `results/metrics.json`.

## 11. Limitations and maintenance notes

- Dimensions are **current-state snapshots** (no slowly-changing-dimension history): if a customer moves state, history would need an SCD decision that the source cannot support.
- `DimDate` descriptive columns (MonthName, DayName, YearMonth) are derived from `FullDate` - the single documented denormalisation, standard for calendar dimensions; the key `DateKey` and `FullDate` uniqueness are constraint-enforced.
- The staging table duplicates the fact logically; keep it for audit but never query it for business answers (all reports read the normalized tables/views).
- Future data loads should apply the same canonical-name rule for products and re-run script 02 section 6 validation before publishing new KPIs.

## 12. Appendix - Live SSMS screenshots (author-captured)

The screenshots below are the author's own live SSMS outputs captured from `CentralSuperstoreDB` (source files in `sql/photo/`, organised by script), included as execution evidence for the design above.

![SSMS create output](../sql/photo/Create/Screenshot 2026-12-15 231146.png)
*Figure S1 - SSMS output of `1_Create.sql`: table inventory (TableName/TableType/ColumnCount) and the 10 foreign-key relationships.*

![SSMS load validation output](../sql/photo/Load/Screenshot 2026-12-15 231508.png)
*Figure S2 - SSMS output of `2_Load.sql`: row counts per table, staging/fact tie-out, FK orphan checks and data-quality checks.*

![SSMS load dimension previews](../sql/photo/Load/Screenshot 2026-12-15 231757.png)
*Figure S3 - SSMS output of `2_Load.sql`: dimension previews (states, locations, products, calendar).*

![SSMS load order and fact previews](../sql/photo/Load/Screenshot 2026-12-15 231943.png)
*Figure S4 - SSMS output of `2_Load.sql`: DimOrder and FactSales preview rows.*

![SSMS views and procedures output 1](../sql/photo/View/Screenshot 2026-12-15 232404.png)
*Figure S5 - SSMS output of `4_Views.sql`: executive KPI view, state summary, product performance, sales detail and Texas state-performance procedure result.*

![SSMS views and procedures output 2](../sql/photo/View/Screenshot 2026-12-15 232554.png)
*Figure S6 - SSMS output of `4_Views.sql`: category-by-date-range, category KPI and top-products procedure results, and object lists (5 views, 4 procedures).*

The author's SSMS database diagram is shown as the main figure in section 2 above.
"""
    return md


                                                                              
                 
                                                                              
def register_fonts():
    font_dir = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    mapping = {
        "DejaVu": "DejaVuSans.ttf",
        "DejaVu-Bold": "DejaVuSans-Bold.ttf",
        "DejaVu-Oblique": "DejaVuSans-Oblique.ttf",
        "DejaVu-BoldOblique": "DejaVuSans-BoldOblique.ttf",
        "DejaVuMono": "DejaVuSansMono.ttf",
        "DejaVuMono-Bold": "DejaVuSansMono-Bold.ttf",
    }
    for name, fname in mapping.items():
        path = font_dir / fname
        if path.exists():
            pdfmetrics.registerFont(TTFont(name, str(path)))
    pdfmetrics.registerFontFamily(
        "DejaVu", normal="DejaVu", bold="DejaVu-Bold",
        italic="DejaVu-Oblique", boldItalic="DejaVu-BoldOblique",
    )


def inline(text):
    t = escape(text)
    t = re.sub(r"`([^`]+)`", r'<font name="DejaVuMono" size="8">\1</font>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", t)
    return t


def md_to_pdf(md_path: Path):
    text = md_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    ss = getSampleStyleSheet()
    title_style = ParagraphStyle("Title2", parent=ss["Title"], fontName="DejaVu-Bold",
                                 fontSize=22, leading=27, textColor=colors.HexColor("#0F2A44"),
                                 alignment=TA_LEFT, spaceAfter=10)
    h1 = ParagraphStyle("H1x", parent=ss["Heading1"], fontName="DejaVu-Bold", fontSize=15, leading=19,
                        textColor=colors.HexColor("#0F2A44"), spaceBefore=14, spaceAfter=7)
    h2 = ParagraphStyle("H2x", parent=ss["Heading2"], fontName="DejaVu-Bold", fontSize=12.5, leading=16,
                        textColor=colors.HexColor("#1F4E79"), spaceBefore=11, spaceAfter=5)
    h3 = ParagraphStyle("H3x", parent=ss["Heading3"], fontName="DejaVu-Bold", fontSize=11, leading=14,
                        textColor=colors.HexColor("#1F4E79"), spaceBefore=9, spaceAfter=4)
    body = ParagraphStyle("Bodyx", parent=ss["BodyText"], fontName="DejaVu", fontSize=10, leading=14.5,
                          spaceAfter=6)
    bullet_s = ParagraphStyle("Bulletx", parent=body, leftIndent=14, firstLineIndent=0, spaceAfter=3)
    quote_s = ParagraphStyle("Quotex", parent=body, leftIndent=12, textColor=colors.HexColor("#475569"),
                             fontName="DejaVu-Oblique")
    cell_s = ParagraphStyle("Cellx", parent=ss["BodyText"], fontName="DejaVu", fontSize=8.2, leading=10.5)
    cell_h = ParagraphStyle("CellHx", parent=cell_s, fontName="DejaVu-Bold", textColor=colors.white)
    code_s = ParagraphStyle("Codex", parent=ss["Code"], fontName="DejaVuMono", fontSize=7.8, leading=10.5,
                            backColor=colors.HexColor("#F1F5F9"), borderPadding=(6, 6, 6), spaceAfter=8)
    caption_s = ParagraphStyle("Capx", parent=body, fontSize=8.5, textColor=colors.HexColor("#64748B"),
                               alignment=TA_LEFT, spaceAfter=10)

    story = []
    i = 0
    first_h1 = True
    avail_w = 170 * mm
    base_dir = md_path.parent
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
               
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if m_img:
            rel = m_img.group(2)
            p = (base_dir / rel)
            if p.exists():
                with PILImage.open(p) as im:
                    w_px, h_px = im.size
                w = avail_w
                h = w * h_px / w_px
                story.append(Image(str(p), width=w, height=h))
                story.append(Spacer(1, 2 * mm))
            i += 1
            continue
                    
        if stripped.startswith("```"):
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            story.append(Preformatted("\n".join(block), code_s))
            continue
                  
        m_h = re.match(r"^(#{1,3})\s+(.*)$", stripped)
        if m_h:
            lvl = len(m_h.group(1))
            txt = inline(m_h.group(2))
            if lvl == 1 and first_h1:
                story.append(Paragraph(txt, title_style))
                story.append(HRFlowable(width="100%", thickness=1.2, color=colors.HexColor("#C2410C"), spaceAfter=8))
                first_h1 = False
            elif lvl == 1:
                story.append(Paragraph(txt, h1))
            elif lvl == 2:
                story.append(Paragraph(txt, h2))
            else:
                story.append(Paragraph(txt, h3))
            i += 1
            continue
                         
        if re.match(r"^-{3,}$", stripped):
            story.append(HRFlowable(width="100%", thickness=0.7, color=colors.HexColor("#CBD5E1"), spaceBefore=4, spaceAfter=8))
            i += 1
            continue
               
        if stripped.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            parsed = []
            for r in rows:
                cells = [c.strip() for c in r.strip("|").split("|")]
                if all(re.match(r"^:?-{3,}:?$", c) for c in cells):
                    continue
                parsed.append(cells)
            if parsed:
                ncol = max(len(r) for r in parsed)
                data = []
                for ri, r in enumerate(parsed):
                    r = r + [""] * (ncol - len(r))
                    st = cell_h if ri == 0 else cell_s
                    data.append([Paragraph(inline(c), st) for c in r])
                widths = [avail_w / ncol] * ncol
                t = Table(data, colWidths=widths, repeatRows=1)
                t.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F2A44")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ]))
                story.append(t)
                story.append(Spacer(1, 3 * mm))
            continue
                    
        if stripped.startswith(">"):
            buf = [stripped.lstrip(">").strip()]
            i += 1
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            story.append(Paragraph(inline(" ".join(buf)), quote_s))
            continue
                                                     
        if re.match(r"^[-*]\s+", stripped) or re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines):
                s2 = lines[i].strip()
                mb = re.match(r"^[-*]\s+(.*)$", s2)
                mn = re.match(r"^(\d+)\.\s+(.*)$", s2)
                if mb:
                    items.append(("•  ", mb.group(1)))
                elif mn:
                    items.append((f"{mn.group(1)}.  ", mn.group(2)))
                else:
                    break
                i += 1
            lis = [ListItem(Paragraph(inline(txt), bullet_s), leftIndent=14, bulletColor=colors.HexColor("#1F4E79"),
                            value=pfx) for pfx, txt in items]
            story.append(ListFlowable(lis, bulletType="bullet", start="•", leftIndent=14))
            continue
                                                                                    
        if re.match(r"^\*[^*]+\*$", stripped):
            story.append(Paragraph(inline(stripped.strip("*")), caption_s))
            i += 1
            continue
                                                        
        buf = [stripped]
        i += 1
        while i < len(lines):
            s2 = lines[i].strip()
            if not s2:
                break
            if s2.startswith(("|", ">", "```", "#")) or re.match(r"^!\[", s2) or re.match(r"^[-*]\s+", s2) or re.match(r"^\d+\.\s+", s2) or re.match(r"^-{3,}$", s2):
                break
            buf.append(s2)
            i += 1
        story.append(Paragraph(inline(" ".join(buf)), body))

    pdf_path = md_path.with_suffix(".pdf")

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("DejaVu", 7.5)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawString(15 * mm, 10 * mm, "Mini-Project 5 - Retail Sales & Profitability Analysis (CentralSuperstoreDB)")
        canvas.drawRightString(195 * mm, 10 * mm, f"Page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(str(pdf_path), pagesize=A4,
                            leftMargin=20 * mm, rightMargin=20 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                            title=md_path.stem.replace("_", " "), author="Mini-Project 5")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print("wrote", pdf_path, pdf_path.stat().st_size, "bytes")


def main():
    register_fonts()
    reports = {
        "KPI_Report.md": build_kpi_report(),
        "Business_Insights_Report.md": build_insights_report(),
        "Documentation_Relationships_Normalization.md": build_doc_report(),
    }
    for name, content in reports.items():
        target = REP / name
        target.write_text(content, encoding="utf-8")
        print("wrote", target, len(content), "chars")
        md_to_pdf(target)


if __name__ == "__main__":
    main()
