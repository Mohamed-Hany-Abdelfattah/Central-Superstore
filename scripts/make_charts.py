\
                                                              
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(r"C:\Users\ELmagic\Pictures\Mini 5\MiniProject5")
OUT = ROOT / "charts"
OUT.mkdir(parents=True, exist_ok=True)
M = json.loads((ROOT / "results" / "metrics.json").read_text(encoding="utf-8"))

NAVY = "#1F4E79"
BLUE = "#2E75B6"
GREEN = "#548235"
RED = "#C00000"
ORANGE = "#ED7D31"
GREY = "#808080"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "figure.dpi": 200,
})

money = FuncFormatter(lambda v, p: f"${v:,.0f}")
money_k = FuncFormatter(lambda v, p: f"${v/1000:,.0f}k")


def qrows(qid):
    q = M["queries"][qid]
    return [dict(zip(q["columns"], r)) for r in q["rows"]]


def style(ax, title, xlabel=None, ylabel=None):
    ax.set_title(title, loc="left", color="#0F2A44")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)


def save(fig, name):
    path = OUT / name
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print("wrote", path.name)
    return path


def monthly_trend():
    rows = qrows("Q04")
    labels = [r["YearMonth"] for r in rows]
    sales = [r["TotalSales"] for r in rows]
    profit = [r["TotalProfit"] for r in rows]
    x = range(len(rows))
    fig, ax = plt.subplots(figsize=(11, 5.2))
    colors = [GREEN if p >= 0 else RED for p in profit]
    ax.bar(x, profit, color=colors, alpha=0.85, label="Monthly profit")
    ax.axhline(0, color="#333333", linewidth=0.8)
    ax2 = ax.twinx()
    ax2.plot(x, sales, color=NAVY, linewidth=2, label="Monthly sales")
    ax2.yaxis.set_major_formatter(money_k)
    ax2.spines[["top"]].set_visible(False)
    ax2.set_ylabel("Sales ($)", color=NAVY)
    ticks = list(range(0, len(labels), 6))
    ax.set_xticks(ticks)
    ax.set_xticklabels([labels[i] for i in ticks], rotation=0)
    ax.yaxis.set_major_formatter(money_k)
    style(ax, "Monthly sales and profit, 2013-2016 (Q04)", ylabel="Profit ($)")
    handles = [plt.Rectangle((0, 0), 1, 1, color=GREEN), plt.Rectangle((0, 0), 1, 1, color=RED),
               plt.Line2D([], [], color=NAVY, linewidth=2)]
    ax.legend(handles, ["Profit >= 0", "Profit < 0", "Sales"], loc="upper left", fontsize=8, frameon=False)
    return save(fig, "01_monthly_trend.png")


def state_profit():
    rows = sorted(qrows("Q01"), key=lambda r: r["TotalProfit"])
    fig, ax = plt.subplots(figsize=(10, 5.6))
    colors = [RED if r["TotalProfit"] < 0 else GREEN for r in rows]
    ax.barh([r["State"] for r in rows], [r["TotalProfit"] for r in rows], color=colors)
    ax.axvline(0, color="#333333", linewidth=0.8)
    ax.xaxis.set_major_formatter(money_k)
    for i, r in enumerate(rows):
        v = r["TotalProfit"]
        ax.text(v + (900 if v >= 0 else -900), i, f"${v:,.0f}", va="center",
                ha="left" if v >= 0 else "right", fontsize=9)
    style(ax, "Total profit by state - only Texas and Illinois lose money (Q01)", xlabel="Total profit ($)")
    ax.grid(axis="x", alpha=0.25)
    ax.set_xlim(-42000, 38000)
    return save(fig, "02_state_profit.png")


def state_scatter():
    rows = qrows("Q01")
    abbr = {"Texas": "TX", "Illinois": "IL", "Michigan": "MI", "Indiana": "IN", "Wisconsin": "WI",
            "Minnesota": "MN", "Missouri": "MO", "Oklahoma": "OK", "Nebraska": "NE", "Iowa": "IA",
            "Kansas": "KS", "South Dakota": "SD", "North Dakota": "ND"}
    fig, ax = plt.subplots(figsize=(10, 5.6))
    xs = [r["TotalSales"] for r in rows]
    ys = [r["ProfitMarginPct"] for r in rows]
    sizes = [r["TotalOrders"] * 2.2 for r in rows]
    colors = [RED if r["TotalProfit"] < 0 else BLUE for r in rows]
    ax.scatter(xs, ys, s=sizes, c=colors, alpha=0.75, edgecolors="white")
    ax.axhline(0, color="#333333", linewidth=0.8)
    for r in rows:
        ax.annotate(abbr.get(r["State"], r["State"]), (r["TotalSales"], r["ProfitMarginPct"]),
                    textcoords="offset points", xytext=(5, 5), fontsize=9, fontweight="bold")
    ax.xaxis.set_major_formatter(money_k)
    style(ax, "State sales vs profit margin (bubble = orders) (Q01)", xlabel="Total sales ($)", ylabel="Profit margin (%)")
    return save(fig, "03_state_sales_margin.png")


def category():
    rows = qrows("Q05")
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    bars = ax.bar([r["Category"] for r in rows], [r["TotalSales"] for r in rows],
                  color=[BLUE, ORANGE, GREEN], alpha=0.9, label="Total sales")
    ax.yaxis.set_major_formatter(money)
    for b, r in zip(bars, rows):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 4000, f"${r['TotalSales']:,.0f}",
                ha="center", fontsize=9)
    ax2 = ax.twinx()
    ax2.plot([r["Category"] for r in rows], [r["ProfitMarginPct"] for r in rows], color=RED,
             marker="o", linewidth=2.5, label="Profit margin")
    ax2.axhline(0, color="#333333", linewidth=0.8)
    ax2.spines[["top"]].set_visible(False)
    ax2.set_ylabel("Profit margin (%)", color=RED)
    for i, r in enumerate(rows):
        ax2.annotate(f"{r['ProfitMarginPct']:.2f}%", (i, r["ProfitMarginPct"]),
                     textcoords="offset points", xytext=(0, 12 if r["ProfitMarginPct"] >= 0 else -18),
                     ha="center", fontsize=10, fontweight="bold", color=RED)
    style(ax, "Category sales (bars) and profit margin (line) (Q05)", ylabel="Total sales ($)")
    ax.set_ylim(0, max(r["TotalSales"] for r in rows) * 1.18)
    return save(fig, "04_category_sales_margin.png")


def subcategory_profit():
    rows = sorted(qrows("Q06"), key=lambda r: r["TotalProfit"])
    fig, ax = plt.subplots(figsize=(10, 6.2))
    labels = [f"{r['SubCategory']} ({r['Category']})" for r in rows]
    colors = [RED if r["TotalProfit"] < 0 else GREEN for r in rows]
    ax.barh(labels, [r["TotalProfit"] for r in rows], color=colors)
    ax.axvline(0, color="#333333", linewidth=0.8)
    ax.xaxis.set_major_formatter(money_k)
    for i, r in enumerate(rows):
        v = r["TotalProfit"]
        ax.text(v + (500 if v >= 0 else -500), i, f"${v:,.0f}", va="center",
                ha="left" if v >= 0 else "right", fontsize=9)
    style(ax, "Sub-category profit ranking - 7 of 17 sub-categories lose money (Q06)", xlabel="Total profit ($)")
    ax.grid(axis="x", alpha=0.25)
    ax.set_xlim(-6500, 20500)
    return save(fig, "05_subcategory_profit.png")


def discount_bands():
    order = ["No Discount (0%)", "Low (10%-20%)", "Medium (30%-40%)", "High (50%-80%)"]
    rows = sorted(qrows("Q10"), key=lambda r: order.index(r["DiscountBand"]))
    fig, ax = plt.subplots(figsize=(10, 5.4))
    colors = [GREEN if r["TotalProfit"] >= 0 else RED for r in rows]
    bars = ax.bar([r["DiscountBand"] for r in rows], [r["TotalProfit"] for r in rows], color=colors)
    ax.axhline(0, color="#333333", linewidth=0.8)
    ax.yaxis.set_major_formatter(money_k)
    for b, r in zip(bars, rows):
        v = r["TotalProfit"]
        ax.text(b.get_x() + b.get_width() / 2, v + (2500 if v >= 0 else -2500), f"${v:,.0f}",
                ha="center", va="bottom" if v >= 0 else "top", fontsize=10, fontweight="bold")
        ax.text(b.get_x() + b.get_width() / 2, ax.get_ylim()[1] * 0.62,
                f"{r['LossMakingLines']}/{r['OrderLines']} loss lines", ha="center", fontsize=9, color="#333333")
    style(ax, "Profit by discount band - profit turns negative above 20% discount (Q10)", ylabel="Total profit ($)")
    return save(fig, "06_discount_bands.png")


def yearly_kpi():
    rows = qrows("Q11")
    fig, ax = plt.subplots(figsize=(10, 5.2))
    years = [str(r["Year"]) for r in rows]
    colors = [GREEN if r["TotalProfit"] >= 0 else RED for r in rows]
    ax.bar(years, [r["TotalProfit"] for r in rows], color=colors, alpha=0.9, label="Total profit")
    ax.axhline(0, color="#333333", linewidth=0.8)
    ax.yaxis.set_major_formatter(money_k)
    ax2 = ax.twinx()
    ax2.plot(years, [r["TotalSales"] for r in rows], color=NAVY, marker="o", linewidth=2.5, label="Total sales")
    ax2.yaxis.set_major_formatter(money_k)
    ax2.spines[["top"]].set_visible(False)
    ax2.set_ylabel("Sales ($)", color=NAVY)
    for i, r in enumerate(rows):
        ax.text(i, r["TotalProfit"] + 700, f"${r['TotalProfit']:,.0f}\n({r['ProfitMarginPct']:.2f}%)",
                ha="center", fontsize=9)
    handles = [plt.Rectangle((0, 0), 1, 1, color=GREEN), plt.Line2D([], [], color=NAVY, linewidth=2, marker="o")]
    ax.legend(handles, ["Total profit (margin %)", "Total sales"], loc="upper left", fontsize=9, frameon=False)
    style(ax, "Yearly profit, sales and margin (Q11)", ylabel="Profit ($)")
    return save(fig, "07_yearly_kpi.png")


def seasonality():
    rows = sorted(M["seasonality"], key=lambda r: r["Month"])
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    vals = [r["AvgMonthlySales"] for r in rows]
    colors = [ORANGE if r["Month"] in (9, 11, 12) else BLUE for r in rows]
    ax.bar([r["MonthName"][:3] for r in rows], vals, color=colors)
    ax.yaxis.set_major_formatter(money_k)
    for i, v in enumerate(vals):
        ax.text(i, v + 400, f"${v/1000:,.1f}k", ha="center", fontsize=8.5)
    style(ax, "Average monthly sales by calendar month, 2013-2016 (seasonality)",
          ylabel="Avg monthly sales ($)")
    plt.setp(ax.get_xticklabels(), rotation=0)
    return save(fig, "08_seasonality.png")


def bridge():
    rows = {r["State"]: r for r in qrows("Q01")}
    tx = rows["Texas"]["TotalProfit"]
    il = rows["Illinois"]["TotalProfit"]
    other = sum(r["TotalProfit"] for s, r in rows.items() if s not in ("Texas", "Illinois"))
    total = other + tx + il
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    labels = ["Other 11 states", "Texas", "Illinois", "Company total"]
    ax.bar(0, other, color=GREEN)
    ax.bar(1, tx, bottom=other, color=RED)
    ax.bar(2, il, bottom=other + tx, color=RED)
    ax.bar(3, total, color=NAVY)
    for x0, x1, y in [(0, 1, other), (1, 2, other + tx), (2, 3, total)]:
        ax.plot([x0 + 0.4, x1 - 0.4], [y, y], color=GREY, linestyle="--", linewidth=1)
    ax.axhline(0, color="#333333", linewidth=0.8)
    ax.set_xticks(range(4))
    ax.set_xticklabels(labels)
    ax.yaxis.set_major_formatter(money_k)
    ax.set_ylim(-6000, 95000)
                                                                       
    ax.text(0, other - 7000, f"${other:,.0f}", ha="center", fontsize=11, fontweight="bold", color="white")
    ax.text(1, other + tx / 2, f"${tx:,.0f}", ha="center", va="center", fontsize=11, fontweight="bold", color="white")
    ax.text(2, total + abs(il) / 2, f"${il:,.0f}", ha="center", va="center", fontsize=11, fontweight="bold", color="white")
    ax.text(3, total + 3000, f"${total:,.0f}", ha="center", fontsize=11, fontweight="bold", color=NAVY)
    style(ax, "Profit bridge: two states erase the profit of the other eleven (Q01)", ylabel="Total profit ($)")
    return save(fig, "09_profit_bridge.png")


def product_classes():
    rows = qrows("Q12")
    colors_map = {"High Profit": GREEN, "Medium Profit": BLUE, "Low Profit": ORANGE, "Loss": RED}
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.0))
    labels = [r["ProfitClass"] for r in rows]
    cols = [colors_map.get(l, GREY) for l in labels]
    axes[0].bar(labels, [r["ProductCount"] for r in rows], color=cols)
    for i, r in enumerate(rows):
        axes[0].text(i, r["ProductCount"] + 18, str(r["ProductCount"]), ha="center", fontweight="bold")
    style(axes[0], "Products by profit class (count)", ylabel="Products")
    axes[1].bar(labels, [r["TotalProfit"] for r in rows], color=cols)
    axes[1].axhline(0, color="#333333", linewidth=0.8)
    axes[1].yaxis.set_major_formatter(money_k)
    for i, r in enumerate(rows):
        v = r["TotalProfit"]
        axes[1].text(i, v + (1200 if v >= 0 else -1200), f"${v:,.0f}", ha="center",
                     va="bottom" if v >= 0 else "top", fontsize=9.5, fontweight="bold")
    style(axes[1], "Profit by class ($)", ylabel="Total profit ($)")
    fig.suptitle("Product profitability classes across 1,310 products (Q12)", x=0.02, ha="left",
                 fontsize=13, fontweight="bold", color="#0F2A44")
    return save(fig, "10_product_classes.png")


def loss_cities():
    rows = sorted(M["top_loss_cities"], key=lambda r: r["Profit"])
    fig, ax = plt.subplots(figsize=(10, 4.8))
    labels = [f"{r['City']}, {r['State']}" for r in rows]
    ax.barh(labels, [r["Profit"] for r in rows], color=RED)
    ax.axvline(0, color="#333333", linewidth=0.8)
    ax.xaxis.set_major_formatter(money_k)
    for i, r in enumerate(rows):
        ax.text(r["Profit"] - 250, i, f"${r['Profit']:,.0f}", va="center", ha="right", fontsize=9.5)
    style(ax, "Deepest loss-making cities (all in Texas / Illinois)", xlabel="Total profit ($)")
    ax.grid(axis="x", alpha=0.25)
    ax.set_xlim(-13500, 1500)
    return save(fig, "11_loss_cities.png")


def yearly_aov():
    rows = M["yearly_aov"]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    years = [str(r["Year"]) for r in rows]
    bars = ax.bar(years, [r["Orders"] for r in rows], color=BLUE, alpha=0.85, label="Orders")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:,.0f}"))
    for b, r in zip(bars, rows):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 8, str(r["Orders"]), ha="center", fontsize=10)
    ax2 = ax.twinx()
    ax2.plot(years, [r["AvgOrderValue"] for r in rows], color=ORANGE, marker="o", linewidth=2.5, label="Avg order value")
    ax2.yaxis.set_major_formatter(money)
    ax2.spines[["top"]].set_visible(False)
    ax2.set_ylabel("Avg order value ($)", color="#7A3B00")
    for i, r in enumerate(rows):
        ax2.annotate(f"${r['AvgOrderValue']:,.0f}", (i, r["AvgOrderValue"]),
                     textcoords="offset points", xytext=(0, 10), ha="center", fontsize=10,
                     fontweight="bold", color="#7A3B00")
    handles = [plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Line2D([], [], color=ORANGE, linewidth=2, marker="o")]
    ax.legend(handles, ["Orders (bars)", "Avg order value (line)"], loc="upper left", fontsize=9, frameon=False)
    style(ax, "Orders grew in 2016 while average order value fell (Q11 + yearly AOV)", ylabel="Orders")
    ax.set_ylim(0, max(r["Orders"] for r in rows) * 1.22)
    return save(fig, "12_yearly_orders_aov.png")


def main():
    paths = [
        monthly_trend(), state_profit(), state_scatter(), category(), subcategory_profit(),
        discount_bands(), yearly_kpi(), seasonality(), bridge(), product_classes(),
        loss_cities(), yearly_aov(),
    ]
    print(f"Done: {len(paths)} charts -> {OUT}")


if __name__ == "__main__":
    main()
