                                                                                                 
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(r"C:\Users\ELmagic\Pictures\Mini 5\MiniProject5")
OUTDIR = ROOT / "schema"
OUTDIR.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

W, H = 1700, 1055
HEADER_H, ROW_H = 34, 25

TABLES = {
    "DimCustomer": {
        "kind": "dim", "x": 30, "y": 90, "w": 310,
        "cols": [("PK", "CustomerID", "VARCHAR(10)"), ("", "CustomerName", "NVARCHAR(100)"),
                 ("", "Segment", "NVARCHAR(30)")],
    },
    "DimShipMode": {
        "kind": "dim", "x": 30, "y": 235, "w": 310,
        "cols": [("PK", "ShipModeID", "INT"), ("", "ShipModeName", "VARCHAR(30)")],
    },
    "DimLocation": {
        "kind": "dim", "x": 30, "y": 590, "w": 310,
        "cols": [("PK", "PostalCode", "CHAR(5)"), ("", "City", "NVARCHAR(60)"),
                 ("FK", "StateID", "INT")],
    },
    "DimState": {
        "kind": "dim", "x": 30, "y": 750, "w": 310,
        "cols": [("PK", "StateID", "INT"), ("", "StateName", "NVARCHAR(50)"),
                 ("", "Region", "NVARCHAR(30)"), ("", "Country", "NVARCHAR(50)")],
    },
    "DimOrder": {
        "kind": "dim", "x": 430, "y": 330, "w": 340,
        "cols": [("PK", "OrderID", "VARCHAR(20)"), ("FK", "CustomerID", "VARCHAR(10)"),
                 ("FK", "OrderDateKey", "INT"), ("FK", "ShipDateKey", "INT"),
                 ("FK", "ShipModeID", "INT"), ("FK", "PostalCode", "CHAR(5)")],
    },
    "FactSales": {
        "kind": "fact", "x": 860, "y": 430, "w": 380,
        "cols": [("PK", "SalesLineID", "INT"), ("FK", "OrderID", "VARCHAR(20)"),
                 ("FK", "ProductID", "VARCHAR(15)"), ("", "Quantity", "INT"),
                 ("", "Sales", "DECIMAL(12,4)"), ("", "Discount", "DECIMAL(4,3)"),
                 ("", "Profit", "DECIMAL(12,4)")],
    },
    "DimDate": {
        "kind": "dim", "x": 1320, "y": 85, "w": 350,
        "cols": [("PK", "DateKey", "INT"), ("", "FullDate", "DATE"), ("", "Year", "SMALLINT"),
                 ("", "Quarter", "TINYINT"), ("", "Month", "TINYINT"), ("", "MonthName", "VARCHAR(12)"),
                 ("", "DayOfMonth", "TINYINT"), ("", "DayName", "VARCHAR(10)"), ("", "YearMonth", "CHAR(7)")],
    },
    "DimProduct": {
        "kind": "dim", "x": 1320, "y": 455, "w": 350,
        "cols": [("PK", "ProductID", "VARCHAR(15)"), ("", "ProductName", "NVARCHAR(200)"),
                 ("FK", "SubCategoryID", "INT")],
    },
    "DimSubCategory": {
        "kind": "dim", "x": 1320, "y": 615, "w": 350,
        "cols": [("PK", "SubCategoryID", "INT"), ("", "SubCategoryName", "NVARCHAR(50)"),
                 ("FK", "CategoryID", "INT")],
    },
    "DimCategory": {
        "kind": "dim", "x": 1320, "y": 765, "w": 350,
        "cols": [("PK", "CategoryID", "INT"), ("", "CategoryName", "NVARCHAR(50)")],
    },
}
for t in TABLES.values():
    t["h"] = HEADER_H + ROW_H * len(t["cols"]) + 4

                                                                                                    
CONNECTORS = [
                                        
    {"points": [(340, 146), (400, 146), (400, 401), (430, 401)],
     "one": (358, 146), "many": (412, 401), "label": None},
                                        
    {"points": [(340, 279), (385, 279), (385, 476), (430, 476)],
     "one": (358, 279), "many": (412, 476), "label": None},
                                        
    {"points": [(340, 646), (385, 646), (385, 501), (430, 501)],
     "one": (358, 646), "many": (412, 501), "label": None},
                                                           
    {"points": [(185, 703), (185, 750)],
     "one": (185, 738), "many": (185, 715), "label": None},
                                                                             
    {"points": [(1320, 180), (700, 180), (700, 330)],
     "one": (1302, 180), "many": (700, 314), "label": ("OrderDateKey", 1010, 168)},
                                                    
    {"points": [(1320, 235), (640, 235), (640, 330)],
     "one": (1302, 235), "many": (640, 314), "label": ("ShipDateKey", 980, 223)},
                                   
    {"points": [(770, 424), (815, 424), (815, 501), (860, 501)],
     "one": (790, 424), "many": (840, 501), "label": None},
                                       
    {"points": [(1240, 511), (1320, 511)],
     "one": (1302, 511), "many": (1258, 511), "label": None},
                                                
    {"points": [(1495, 568), (1495, 615)],
     "one": (1495, 605), "many": (1495, 583), "label": None},
                                              
    {"points": [(1495, 728), (1495, 765)],
     "one": (1495, 758), "many": (1495, 736), "label": None},
]


def build_html():
    boxes = []
    for name, t in TABLES.items():
        rows = []
        for kind, col, typ in t["cols"]:
            badge = ""
            if kind:
                badge = f'<span class="badge {kind.lower()}">{kind}</span>'
            rows.append(f'<div class="row"><div class="cname">{badge}<span>{col}</span></div>'
                        f'<div class="ctype">{typ}</div></div>')
        tag = "FACT" if t["kind"] == "fact" else "DIM"
        boxes.append(
            f'<div class="tbl {t["kind"]}" style="left:{t["x"]}px;top:{t["y"]}px;width:{t["w"]}px;height:{t["h"]}px">'
            f'<div class="thead"><span>{name}</span><span class="tag">{tag}</span></div>'
            f'<div class="tbody">{"".join(rows)}</div></div>'
        )

    paths, badges, labels = [], [], []
    for c in CONNECTORS:
        d = "M " + " L ".join(f"{x} {y}" for x, y in c["points"])
        paths.append(f'<path d="{d}" fill="none" stroke="#475569" stroke-width="2.2" '
                     f'stroke-linejoin="round" stroke-linecap="round"/>')
        for (x, y) in (c["points"][0], c["points"][-1]):
            paths.append(f'<circle cx="{x}" cy="{y}" r="3.6" fill="#475569"/>')
        x, y = c["one"]
        badges.append(f'<circle cx="{x}" cy="{y}" r="9.5" fill="#1d4ed8" stroke="#fff" stroke-width="2"/>'
                      f'<text x="{x}" y="{y + 3.6}" text-anchor="middle" class="btxt">1</text>')
        x, y = c["many"]
        badges.append(f'<circle cx="{x}" cy="{y}" r="9.5" fill="#c2410c" stroke="#fff" stroke-width="2"/>'
                      f'<text x="{x}" y="{y + 3.6}" text-anchor="middle" class="btxt">N</text>')
        if c["label"]:
            text, lx, ly = c["label"]
            lw = 8.2 * len(text) + 16
            labels.append(f'<rect x="{lx - lw / 2:.1f}" y="{ly - 10}" width="{lw:.1f}" height="17" rx="8" '
                          f'fill="#fff7ed" stroke="#fdba74" stroke-width="1"/>'
                          f'<text x="{lx}" y="{ly + 2.5}" text-anchor="middle" class="ltxt">{text}</text>')

    legend = f"""
    <div class="legend">
      <span class="lg"><span class="badge pk">PK</span> Primary Key</span>
      <span class="lg"><span class="badge fk">FK</span> Foreign Key</span>
      <span class="lg"><span class="dot one">1</span> One (parent side)</span>
      <span class="lg"><span class="dot many">N</span> Many (child side)</span>
      <span class="lg"><span class="sw dim"></span> Dimension table</span>
      <span class="lg"><span class="sw fact"></span> Fact table</span>
      <span class="lg note">10 foreign-key constraints &nbsp;·&nbsp; FactSales grain = 1 sales order line (2,323 rows) &nbsp;·&nbsp; DimOrder grain = 1 order header (1,175 rows)</span>
    </div>"""

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
* {{ box-sizing: border-box; }}
html, body {{ margin:0; padding:0; background:#eef2f7; font-family:'Segoe UI', Arial, sans-serif; }}
.canvas {{ position:relative; width:{W}px; height:{H}px; background:#f8fafc;
          background-image: radial-gradient(#dbe3ee 1px, transparent 1px); background-size: 22px 22px; overflow:hidden; }}
.title {{ position:absolute; left:40px; top:18px; font-size:25px; font-weight:700; color:#0f172a; letter-spacing:-.2px; }}
.subtitle {{ position:absolute; left:40px; top:52px; font-size:13.5px; color:#475569; }}
.badge-top {{ position:absolute; right:40px; top:24px; background:#0f172a; color:#e2e8f0; font-size:12.5px;
             padding:7px 14px; border-radius:8px; font-weight:600; letter-spacing:.2px; }}
svg {{ position:absolute; left:0; top:0; }}
.btxt {{ fill:#ffffff; font-size:11px; font-weight:700; font-family:'Segoe UI', Arial; }}
.ltxt {{ fill:#9a3412; font-size:10.5px; font-weight:700; font-family:'Segoe UI', Arial; }}
.tbl {{ position:absolute; background:#ffffff; border-radius:10px; overflow:hidden;
        box-shadow:0 6px 18px rgba(15,23,42,.12); border:1px solid #cbd5e1; }}
.tbl.fact {{ border:2px solid #c2410c; box-shadow:0 10px 26px rgba(194,65,12,.22); }}
.thead {{ height:{HEADER_H}px; display:flex; align-items:center; justify-content:space-between; padding:0 12px;
          color:#fff; font-weight:700; font-size:14px; letter-spacing:.2px; }}
.tbl.dim .thead {{ background:linear-gradient(90deg,#1e3a5f,#274c77); }}
.tbl.fact .thead {{ background:linear-gradient(90deg,#9a3412,#c2410c); }}
.thead .tag {{ font-size:9.5px; font-weight:700; letter-spacing:1px; opacity:.85; border:1px solid rgba(255,255,255,.45);
              padding:1px 6px; border-radius:4px; }}
.tbody .row {{ height:{ROW_H}px; display:flex; align-items:center; justify-content:space-between; padding:0 10px;
              border-top:1px solid #eef2f7; }}
.tbody .row:nth-child(even) {{ background:#f8fafc; }}
.cname {{ display:flex; align-items:center; font-size:12px; font-weight:600; color:#0f172a; white-space:nowrap; }}
.ctype {{ font-family:Consolas, monospace; font-size:10.3px; color:#64748b; white-space:nowrap; margin-left:8px; }}
.badge {{ display:inline-block; font-size:8.8px; font-weight:800; padding:1px 4px; border-radius:4px; margin-right:6px;
          letter-spacing:.3px; line-height:1.35; }}
.badge.pk {{ background:#fef3c7; color:#92400e; border:1px solid #f59e0b; }}
.badge.fk {{ background:#dbeafe; color:#1d4ed8; border:1px solid #93c5fd; }}
.legend {{ position:absolute; left:40px; top:1000px; right:40px; height:42px; background:#ffffff; border:1px solid #d7dfeb;
           border-radius:10px; display:flex; align-items:center; gap:20px; padding:0 16px; font-size:11.5px; color:#334155;
           box-shadow:0 2px 8px rgba(15,23,42,.06); }}
.lg {{ display:flex; align-items:center; gap:6px; white-space:nowrap; }}
.lg .badge {{ margin-right:0; }}
.lg.note {{ margin-left:auto; color:#64748b; font-size:11px; }}
.dot {{ display:inline-flex; width:17px; height:17px; border-radius:50%; color:#fff; font-size:9.5px; font-weight:700;
        align-items:center; justify-content:center; }}
.dot.one {{ background:#1d4ed8; }} .dot.many {{ background:#c2410c; }}
.sw {{ display:inline-block; width:16px; height:11px; border-radius:3px; }}
.sw.dim {{ background:#1e3a5f; }} .sw.fact {{ background:#c2410c; }}
</style></head>
<body>
<div class="canvas">
  <div class="title">CentralSuperstoreDB — Normalized Snowflake Schema Diagram</div>
  <div class="subtitle">Mini-Project 5 · Retail Sales &amp; Profitability Analysis (Central Superstore) · 10 tables = 9 dimensions + 1 fact</div>
  <div class="badge-top">SQL Server · T-SQL</div>
  <svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{''.join(paths)}{''.join(labels)}{''.join(badges)}</svg>
  {''.join(boxes)}
  {legend}
</div>
</body></html>"""
    out = OUTDIR / "Schema_Diagram.html"
    out.write_text(html, encoding="utf-8")
    return out


def render(html_path):
    tmp = Path(tempfile.gettempdir()) / "mini5_schema.png"
    subprocess.run([
        CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
        "--force-device-scale-factor=1.5", f"--window-size={W},{H}",
        f"--screenshot={tmp}", html_path.as_uri(),
    ], check=True, capture_output=True, timeout=90)
    im = Image.open(tmp).convert("RGB")
    bg = Image.new("RGB", im.size, im.getpixel((1, 1)))
    diff = ImageChops.difference(im, bg).convert("L").point(lambda p: 255 if p > 8 else 0)
    bbox = diff.getbbox()
    left, top, right, bottom = max(0, bbox[0] - 12), max(0, bbox[1] - 12), min(im.width, bbox[2] + 12), min(im.height, bbox[3] + 12)
    im.crop((left, top, right, bottom)).save(OUTDIR / "Schema_Diagram.png", optimize=True)
    tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    p = build_html()
    render(p)
    im = Image.open(OUTDIR / "Schema_Diagram.png")
    print("Schema diagram saved:", OUTDIR / "Schema_Diagram.png", im.size)
