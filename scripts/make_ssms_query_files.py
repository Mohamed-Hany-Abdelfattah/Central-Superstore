import json
from pathlib import Path

ROOT = Path(r"C:\Users\ELmagic\Pictures\Mini 5\MiniProject5")
OUT_DIR = ROOT / "sql" / "SSMS_Queries"
README = ROOT / "screenshots" / "README_Screenshots.md"
NAMES = {
    "Q01": "Sales_by_State",
    "Q02": "Most_Profitable_Cities",
    "Q03": "Customer_Segment_Performance",
    "Q04": "Monthly_Sales_Trend",
    "Q05": "Category_Discount_Profitability",
    "Q06": "SubCategory_Profitability",
    "Q07": "Loss_Making_States",
    "Q08": "Top_10_Products",
    "Q09": "Shipping_Performance",
    "Q10": "Discount_Band_Impact",
    "Q11": "Yearly_KPI_YoY_Growth",
    "Q12": "Product_Profit_Classification",
    "Q13": "State_Performance_Tiers",
    "Q14": "Products_Above_Avg_Profit",
    "Q15": "States_Below_Avg_Sales",
    "Q16": "Top_Product_Per_Category",
    "Q17": "High_Discount_Loss_Lines",
    "Q18": "Month_over_Month_Growth",
    "Q19": "Executive_KPI_Scorecard",
    "Q20": "Top_10_Customers",
}


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    README.parent.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.sql"):
        old.unlink()
    for name in ("3_Analytical.sql", "4_Views.sql"):
        src = ROOT / "sql" / name
        (OUT_DIR / name).write_text(src.read_text(encoding="utf-8-sig"), encoding="utf-8-sig")
        print("wrote", OUT_DIR / name)
    index = {r["id"]: r for r in json.loads((ROOT / "results" / "queries" / "_index.json").read_text(encoding="utf-8"))}
    lines = [
        "# Screenshots checklist - real SSMS results grids",
        "",
        "Files are organized like the main sql folder (01_Create / 02_Load / 03_Analytical / 04_Views):",
        "",
        "- `sql\\SSMS_Queries\\3_Analytical.sql` - all 20 analytical queries Q01-Q20 (for the screenshots)",
        "- `sql\\SSMS_Queries\\4_Views.sql` - views and stored procedures verification (optional bonus screenshots)",
        "",
        "## How to capture the screenshots",
        "",
        "1. Open SSMS, connected to `.\\SQLEXPRESS`, database `CentralSuperstoreDB`.",
        "2. Open `sql\\SSMS_Queries\\3_Analytical.sql` (Ctrl+O).",
        "3. Make sure **Query -> Results To -> Results to Grid** is selected, then press **Execute (F5)** once.",
        "4. The 20 result grids appear one after another - screenshot each grid in order (scroll down between shots).",
        "5. Save each screenshot in this `screenshots` folder using the suggested file name in the table below.",
        "",
        "> **Q04 and Q18 return 48 rows**: screenshot the top, scroll down in the grid, screenshot the rest",
        "> (`Q04_Monthly_Sales_Trend_1of2.png` / `Q04_Monthly_Sales_Trend_2of2.png`, same for Q18).",
        "",
        "## Optional bonus screenshots",
        "",
        "Open `sql\\SSMS_Queries\\4_Views.sql`, execute it, and screenshot the view verification",
        "and procedure outputs (also saved as text in `results\\views_procedures_output.txt`).",
        "",
        "| # | Query | Expected result | Suggested screenshot file |",
        "|---|-------|-----------------|---------------------------|",
    ]
    for i in range(1, 21):
        qid = f"Q{i:02d}"
        info = index[qid]
        expected = f"{info['row_count']} rows x {len(info['columns'])} cols"
        png = f"{qid}_{NAMES[qid]}.png"
        if info["row_count"] > 30:
            png = f"{qid}_{NAMES[qid]}_1of2.png (+ _2of2.png)"
        lines.append(f"| {qid} | {info['title']} | {expected} | `{png}` |")
    lines.append("")
    README.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", README)


if __name__ == "__main__":
    main()
