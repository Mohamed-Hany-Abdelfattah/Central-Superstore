                                                                                         
from pathlib import Path

ROOT = Path(r"C:\Users\ELmagic\Pictures\Mini 5\MiniProject5")
SQL = ROOT / "sql"
OUT = SQL / "MiniProject5_AllInOne.sql"
PARTS = [
    "1_Create.sql",
    "2_Load.sql",
    "3_Analytical.sql",
    "4_Views.sql",
]

header = ""

chunks = [header]
for name in PARTS:
    text = (SQL / name).read_text(encoding="utf-8-sig")
    chunks.append("\n\n")
    chunks.append(text.rstrip() + "\n")

OUT.write_text("".join(chunks), encoding="utf-8-sig")
print("Wrote", OUT, OUT.stat().st_size, "bytes from", ", ".join(PARTS))
