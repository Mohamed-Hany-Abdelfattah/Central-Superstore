\
\
                                          
import csv
import json
from pathlib import Path

import xlsxwriter

ROOT = Path(r"C:\Users\ELmagic\Pictures\Mini 5\MiniProject5")
QDIR = ROOT / "results" / "queries"
CSV_DIR = ROOT / "results" / "csv"
XLSX_OUT = ROOT / "results" / "Query_Results.xlsx"
CSV_DIR.mkdir(parents=True, exist_ok=True)

MONEY_HINTS = ("Sales", "Profit", "Value", "AvgOrder", "TotalSales", "TotalProfit")
PCT_HINTS = ("Pct", "RatePct", "Margin")


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def main():
    index = json.loads((QDIR / "_index.json").read_text(encoding="utf-8"))
    queries = {}
    for item in index:
        qid = item["id"]
        queries[qid] = json.loads((QDIR / f"{qid}.json").read_text(encoding="utf-8"))

                                                                            
    for item in index:
        qid = item["id"]
        q = queries[qid]
        with open(CSV_DIR / f"{qid}.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(q["columns"])
            w.writerows(q["rows"])
    print(f"Wrote {len(index)} CSV files to {CSV_DIR}")

                                                                             
    q19 = queries["Q19"]
    kpi = dict(zip(q19["columns"], q19["rows"][0]))

                                                                             
    wb = xlsxwriter.Workbook(str(XLSX_OUT), {"nan_inf_to_errors": True})
    fmt_title = wb.add_format({"bold": True, "font_size": 14, "font_color": "#0F2A44"})
    fmt_sub = wb.add_format({"font_size": 10, "font_color": "#475569", "italic": True})
    fmt_head = wb.add_format({"bold": True, "bg_color": "#0F2A44", "font_color": "FFFFFF",
                              "border": 1, "border_color": "#0F2A44", "align": "center", "valign": "vcenter"})
    fmt_money = wb.add_format({"num_format": "#,##0.00"})
    fmt_pct = wb.add_format({"num_format": '#,##0.00"%"'})
    fmt_int = wb.add_format({"num_format": "#,##0"})
    fmt_link = wb.add_format({"font_color": "#1D4ED8", "underline": True})
    fmt_kpi_name = wb.add_format({"bold": True, "bg_color": "#E8EEF5", "border": 1, "border_color": "#CBD5E1"})
    fmt_kpi_val = wb.add_format({"border": 1, "border_color": "#CBD5E1"})
    fmt_note = wb.add_format({"font_size": 9, "font_color": "#64748B", "italic": True, "text_wrap": True})

                 
    ws = wb.add_worksheet("Index")
    ws.write(0, 0, "Mini-Project 5 — Query Results Index (CentralSuperstoreDB)", fmt_title)
    ws.write(1, 0, "Source: SQL Server Express (.\\SQLEXPRESS), database CentralSuperstoreDB. "
                   "Each sheet below is the live output of the query in sql/SSMS_Queries/.", fmt_sub)
    headers = ["Query", "Title", "Techniques", "Business question", "Rows", "Columns"]
    for c, h in enumerate(headers):
        ws.write(3, c, h, fmt_head)
    r = 4
    for item in index:
        qid = item["id"]
        ws.write_url(r, 0, f"internal:'{qid}'!A1", fmt_link, qid)
        ws.write(r, 1, item["title"])
        ws.write(r, 2, " | ".join(item["tags"]))
        ws.write(r, 3, item["question"])
        ws.write_number(r, 4, item["row_count"], fmt_int)
        ws.write_number(r, 5, len(item["columns"]), fmt_int)
        r += 1
    ws.set_column(0, 0, 10)
    ws.set_column(1, 1, 38)
    ws.set_column(2, 2, 34)
    ws.set_column(3, 3, 64)
    ws.set_column(4, 5, 10)
    ws.freeze_panes(4, 0)
    ws.write(r + 1, 0, "Tip: click a Query ID to jump to its result sheet. KPI_Summary holds the Q19 headline KPIs.", fmt_note)

                       
    wk = wb.add_worksheet("KPI_Summary")
    wk.write(0, 0, "Executive KPI Scorecard (Q19)", fmt_title)
    wk.write(1, 0, "Headline KPIs for the Central region, 2013-2016 (orders shipped into Jan 2017).", fmt_sub)
    wk.write(3, 0, "Metric", fmt_head)
    wk.write(3, 1, "Value", fmt_head)
    friendly = [
        ("TotalSales", "Total Sales ($)", "money"),
        ("TotalProfit", "Total Profit ($)", "money"),
        ("ProfitMarginPct", "Profit Margin (%)", "pct"),
        ("TotalOrders", "Total Orders", "int"),
        ("TotalCustomers", "Total Customers", "int"),
        ("TotalProducts", "Total Products", "int"),
        ("TotalUnitsSold", "Total Units Sold", "int"),
        ("AvgOrderValue", "Average Order Value ($)", "money"),
        ("AvgLineProfit", "Average Profit per Order Line ($)", "money"),
        ("MaxLineSales", "Largest Single Line Sale ($)", "money"),
        ("AvgDiscountPct", "Average Discount per Line (%)", "pct"),
        ("LossMakingLinesPct", "Loss-Making Lines (%)", "pct"),
    ]
    rr = 4
    for key, label, kind in friendly:
        wk.write(rr, 0, label, fmt_kpi_name)
        fmt = fmt_money if kind == "money" else fmt_pct if kind == "pct" else fmt_int
        if isinstance(kpi.get(key), (int, float)):
            wk.write_number(rr, 1, kpi[key], fmt)
        else:
            wk.write(rr, 1, kpi.get(key), fmt_kpi_val)
        rr += 1
    wk.set_column(0, 0, 38)
    wk.set_column(1, 1, 20)
    wk.write(rr + 1, 0, "Note: AvgDiscountPct is the simple (unweighted) average of line discounts.", fmt_note)

                         
    for item in index:
        qid = item["id"]
        q = queries[qid]
        cols = q["columns"]
        rows = q["rows"]
        wsh = wb.add_worksheet(qid)
        wsh.write(0, 0, f"{qid} | {q['title']}", fmt_title)
        wsh.write(1, 0, f"Business question: {q['question']}", fmt_sub)
        wsh.write(2, 0, f"Techniques: {' | '.join(q['tags'])}   |   {len(rows)} rows x {len(cols)} columns", fmt_sub)
        for c, h in enumerate(cols):
            wsh.write(4, c, h, fmt_head)
                                       
        col_fmt = []
        for h in cols:
            if any(x in h for x in PCT_HINTS):
                col_fmt.append(fmt_pct)
            elif any(x in h for x in MONEY_HINTS):
                col_fmt.append(fmt_money)
            else:
                col_fmt.append(None)
        for ri, row in enumerate(rows):
            for ci, v in enumerate(row):
                cell = 5 + ri
                if v is None:
                    wsh.write_blank(cell, ci, None)
                elif is_number(v):
                    f = col_fmt[ci]
                    if f is not None:
                        wsh.write_number(cell, ci, v, f)
                    elif isinstance(v, float) and not float(v).is_integer():
                        wsh.write_number(cell, ci, v, fmt_money)
                    else:
                        wsh.write_number(cell, ci, int(v) if isinstance(v, float) else v, fmt_int)
                else:
                    wsh.write(cell, ci, str(v))
                                      
        for ci, h in enumerate(cols):
            longest = len(str(h))
            for row in rows:
                s = "" if row[ci] is None else str(row[ci])
                longest = max(longest, len(s))
            wsh.set_column(ci, ci, min(max(longest + 2, 12), 46))
        wsh.freeze_panes(5, 0)
        wsh.autofilter(4, 0, 4 + len(rows), len(cols) - 1)

    wb.close()
    print("Wrote", XLSX_OUT, XLSX_OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
