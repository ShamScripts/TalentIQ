"""Run SQL against the TalentIQ warehouse (read-only by default) and print results. Works on Windows, macOS, Linux.
Usage:
  python tools/run_sql.py "SELECT COUNT(*) FROM gold.fact_workforce_snapshot"
  python tools/run_sql.py --file 04_SQL_Analytics/05_analytics.sql      (runs each '-- name:' block)
"""
import argparse, re
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("sql", nargs="?"); ap.add_argument("--file"); ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    con = duckdb.connect(str(ROOT / "warehouse/talentiq.duckdb"), read_only=not a.write)
    if a.file:
        text = (ROOT / a.file).read_text(encoding="utf-8")
        parts = re.split(r"^-- name:\s*(\w+)\s*$", text, flags=re.M)
        blocks = list(zip(parts[1::2], parts[2::2])) or [("script", text)]
        for name, body in blocks:
            if body.strip():
                rel = con.sql(body); print(f"\n== {name} =="); print(rel.df().to_string(index=False) if rel is not None else "(ok)")
    elif a.sql:
        print(con.sql(a.sql).df().to_string(index=False))
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
