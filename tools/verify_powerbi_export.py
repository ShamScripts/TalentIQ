"""Verify a Power BI Desktop PDF export against SQL outputs, and produce page images.
Usage: python tools/verify_powerbi_export.py 07_PowerBI/exports/TalentIQ_report.pdf [--sales 20.6] [--overtime 30.5]
Writes 07_PowerBI/exports/page-N.png and 07_PowerBI/verification.json. Status is 'verified' only if every expected
value is found on its page and the user-reported slicer checks match SQL."""
import argparse, json
import pymupdf  # cross-platform PDF rendering/text (no Poppler needed on Windows)
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
q = lambda n: pd.read_csv(ROOT / f"04_SQL_Analytics/output/{n}.csv")
k = q("q01_headline_kpis").iloc[0]; td = q("q18_training_demo_kpis").iloc[0]
risk = q("q15_risk_band_summary").set_index("risk_band")
high_pct = risk.loc["High", "employees"] / risk.employees.sum() * 100
EXPECT = {  # page number -> strings that must appear (as Power BI formats them)
    1: [f"{int(k.headcount):,}", f"{int(k.leavers)}", f"{k.attrition_rate_pct:.1f}%", f"{k.avg_satisfaction_index:.2f}", f"{high_pct:.1f}%"],
    2: [f"{k.attrition_rate_pct:.1f}%", f"{int(k.leavers)}"],
    6: [f"{int(td.enrolments):,}", f"{td.completion_rate_pct:.1f}%", f"{td.pass_rate_pct_of_completers:.1f}%", f"{td.avg_learning_gain:.1f}"],
}
SQL_SALES = float(q("q02_attrition_by_department").set_index("department_name").loc["Sales", "attrition_rate_pct"])
SQL_OT = float(q("q05_attrition_by_overtime_travel").groupby("overtime").apply(lambda d: d.leavers.sum() / d.headcount.sum() * 100).loc["Yes"])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("pdf"); ap.add_argument("--sales", type=float); ap.add_argument("--overtime", type=float)
    a = ap.parse_args(); pdf = Path(a.pdf); out = pdf.parent
    doc = pymupdf.open(pdf)
    text = []
    for i, page in enumerate(doc, start=1):
        page.get_pixmap(dpi=110).save(str(out / f"page-{i:02d}.png"))
        text.append(page.get_text())
    pages = sorted(out.glob("page-*.png"))
    checks = []
    for pg, vals in EXPECT.items():
        t = text[pg - 1] if pg - 1 < len(text) else ""
        for v in vals:
            checks.append({"page": pg, "expected": v, "found": v in t})
    slicer = []
    if a.sales is not None:
        slicer.append({"check": "Department = Sales attrition", "reported": a.sales, "sql": round(SQL_SALES, 1), "match": abs(a.sales - SQL_SALES) < 0.06})
    if a.overtime is not None:
        slicer.append({"check": "Overtime = Yes attrition", "reported": a.overtime, "sql": round(SQL_OT, 1), "match": abs(a.overtime - SQL_OT) < 0.06})
    ok = len(pages) >= 6 and all(c["found"] for c in checks) and len(slicer) == 2 and all(s["match"] for s in slicer)
    res = {"status": "verified" if ok else "failed", "pdf": str(pdf), "pages": len(pages), "value_checks": checks,
           "slicer_checks": slicer, "note": "Values read from the Power BI Desktop PDF export; slicer values reported by the user from Desktop."}
    (ROOT / "07_PowerBI/verification.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "value_checks"}, indent=2))
    print("missing:", [c for c in checks if not c["found"]])


if __name__ == "__main__":
    main()
