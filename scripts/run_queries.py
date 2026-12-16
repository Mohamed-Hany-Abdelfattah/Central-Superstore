\
\
\
\
   
import json
import re
import sys
from decimal import Decimal
from pathlib import Path
from datetime import date, datetime

import pyodbc

ROOT = Path(r"C:\Users\ELmagic\Pictures\Mini 5\MiniProject5")
QUERY_FILE = ROOT / "sql" / "3_Analytical.sql"
OUT_DIR = ROOT / "results" / "queries"
OUT_DIR.mkdir(parents=True, exist_ok=True)

CONN_STR = (
    "DRIVER={ODBC Driver 18 for SQL Server};SERVER=.\\SQLEXPRESS;"
    "DATABASE=CentralSuperstoreDB;Trusted_Connection=yes;TrustServerCertificate=yes;"
)


def to_jsonable(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, (date, datetime)):
        return v.isoformat()
    return v


def parse_queries(text: str):
    batches = re.split(r"^\s*GO\s*$", text, flags=re.M)
    meta = {}
    index_path = OUT_DIR / "_index.json"
    if index_path.exists():
        meta = {r["id"]: r for r in json.loads(index_path.read_text(encoding="utf-8"))}
    queries = []
    for batch in batches:
        sql = batch.strip()
        while sql.startswith("--"):
            sql = sql.split("\n", 1)[1].strip() if "\n" in sql else ""
        if not sql:
            continue
        first = sql.upper().split()[0]
        if first not in ("SELECT", "WITH"):
            continue
        number = len(queries) + 1
        qid = f"Q{number:02d}"
        m = meta.get(qid, {})
        queries.append({"id": qid, "number": number,
                        "title": m.get("title", f"Query {qid}"),
                        "tags": m.get("tags", []),
                        "question": m.get("question", ""),
                        "sql": sql})
    return queries


def main():
    text = QUERY_FILE.read_text(encoding="utf-8-sig")
    queries = parse_queries(text)
    print(f"Parsed {len(queries)} queries")
    cn = pyodbc.connect(CONN_STR)
    cur = cn.cursor()
    for q in queries:
        cur.execute(q["sql"])
        cols = [d[0] for d in cur.description]
        rows = [[to_jsonable(v) for v in r] for r in cur.fetchall()]
        q["columns"] = cols
        q["rows"] = rows
        q["row_count"] = len(rows)
        (OUT_DIR / f"{q['id']}.json").write_text(
            json.dumps(q, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{q['id']} [{len(rows):>3} rows x {len(cols):>2} cols] {q['title']} :: cols={cols}")
        if rows:
            print("   first:", rows[0])
    (OUT_DIR / "_index.json").write_text(json.dumps(
        [{k: q[k] for k in ("id", "number", "title", "tags", "question", "columns", "row_count")} for q in queries],
        ensure_ascii=False, indent=1), encoding="utf-8")
    cn.close()


if __name__ == "__main__":
    main()
