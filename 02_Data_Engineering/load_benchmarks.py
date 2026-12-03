"""Prepare and load external benchmarks (UCI Absenteeism, BLS JOLTS) into the separate `benchmark` schema.
Run after run_pipeline.py. Usage: python 02_Data_Engineering/load_benchmarks.py

A source whose files are not yet available is reported as "awaiting manual download" and skipped; that is not
an error, so the core build never depends on the benchmarks. A source that IS present must pass every
FAIL_IF_NONZERO check, otherwise the step fails. See DATA_SOURCES.md for download links and licences."""
import json, os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); os.chdir(ROOT)
import duckdb
from talentiq import benchmarks
from talentiq.log import get_logger
log = get_logger("load_benchmarks")

status = {**benchmarks.prepare_uci(), **benchmarks.prepare_jolts()}
avail = benchmarks.available()
con = duckdb.connect("warehouse/talentiq.duckdb")
out = ROOT / "04_SQL_Analytics/output"; gold = ROOT / "data/gold"; ok = True
for src, sql, tables in [("uci", "08_benchmarks_uci.sql", ["uci_absence"]),
                         ("jolts", "09_benchmarks_jolts.sql", ["jolts_series", "jolts_rate"])]:
    if not avail[src]:
        log.info("%s: %s (skipped)", src, status[src]); continue
    parts = re.split(r"^-- name:\s*(\w+)\s*$", (ROOT / "04_SQL_Analytics" / sql).read_text(encoding="utf-8"), flags=re.M)
    con.execute(parts[0])
    for name, body in zip(parts[1::2], parts[2::2]):
        df = con.execute(body).df(); df.to_csv(out / f"{name}.csv", index=False, lineterminator="\n")
        log.info("%s\n%s", name, df.to_string(index=False))
        if name.endswith("_dq"):
            bad = df[(df["rule"] == "FAIL_IF_NONZERO") & (df["failed_records"] != 0)]
            if len(bad): ok = False; log.error("%s failed checks:\n%s", src, bad.to_string(index=False))
    for t in tables:
        df = con.execute(f"SELECT * FROM benchmark.{t}").df()
        df.to_csv(gold / f"benchmark_{t}.csv", index=False, lineterminator="\n")
    log.info("%s: %s", src, status[src])
(out / "benchmark_status.json").write_text(json.dumps({"status": status, "available": avail}, indent=2), encoding="utf-8")
log.info("benchmark load %s", "OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
