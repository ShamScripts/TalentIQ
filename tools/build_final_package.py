"""Build the clean academic submission folder, its manifest and ZIP from the committed project.

Usage (repo root, clean working tree):
  python tools/build_submission.py                      # refresh 12_Final_Submission/TalentIQ_Submission first
  python tools/build_final_package.py --out DIR [--duckdb PATH] [--pbix PATH]

Everything in the package comes from HEAD (git archive) and the deliverables builder, so no stale or
uncommitted file can enter it. The manifest is regenerated from the final directory and verified.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "Brief 9 - Shambhavi Jha - Jessica Thomas - Siddhi Mishra"
TPL = ROOT / "tools/submission_package"

# Removed from the source-code copy: development logs, a superseded failed-run log and portfolio drafts
# (the academic package holds the project, not personal portfolio material).
DROP_SOURCE = ["02_Data_Engineering/logs", "00_Project_Management/evidence/windows_laptop/windows_laptop_build_run1_test_scope_failure.txt",
               "13_Portfolio/README.md", "13_Portfolio/Business_Case_Study.md", "13_Portfolio/Technical_Case_Study.md",
               "13_Portfolio/Demo_Guide.md", "13_Portfolio/Licensing_Options.md", "13_Portfolio/screenshots/app/hero"]
# Removed from the deliverables copy: presentation preparation notes, a superseded Power BI export, the builder's own
# manifest (replaced by SUBMISSION_MANIFEST.csv) and a duplicate PBIP folder (kept once in the source code).
DROP_DELIV = ["D11_Final_Presentation/Project_Demonstration_Guide.md", "D11_Final_Presentation/Project_Demonstration_Guide.docx",
              "D11_Final_Presentation/Project_Demonstration_Guide.pdf", "D10_Power_BI_Dashboard/exports/TalentIQ_report.pdf",
              "D10_Power_BI_Dashboard/TalentIQ", "submission_manifest.csv"]
JUNK_DIRS = {"__pycache__", ".pytest_cache", ".ipynb_checkpoints", ".venv", "venv", "node_modules", ".mypy_cache", ".ruff_cache"}
JUNK_FILES = {".DS_Store", "Thumbs.db", "desktop.ini", ".gitkeep"}
JUNK_SUFFIX = {".pyc", ".pyo", ".tmp", ".bak", ".log"}


def rm(p: Path):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--duckdb", help="verified warehouse/talentiq.duckdb built from HEAD")
    ap.add_argument("--pbix", help="standalone TalentIQ.pbix received from the Power BI owner")
    a = ap.parse_args()
    if subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, capture_output=True, text=True).stdout.strip():
        sys.exit("Working tree has uncommitted changes: commit first so the package matches HEAD.")
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    sub = ROOT / "12_Final_Submission/TalentIQ_Submission"
    if not sub.exists():
        sys.exit("Run python tools/build_submission.py first.")

    out = Path(a.out).resolve(); pkg = out / NAME
    rm(pkg); rm(out / (NAME + ".zip")); pkg.mkdir(parents=True)

    # 1. source code from HEAD
    src = pkg / "02_TalentIQ_Source_Code"; src.mkdir()
    tar = subprocess.run(["git", "archive", "--format=tar", "HEAD"], cwd=ROOT, capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", str(src)], input=tar, check=True)
    for rel in DROP_SOURCE:
        rm(src / rel)
    if a.duckdb:
        (src / "warehouse").mkdir(exist_ok=True)
        shutil.copy2(a.duckdb, src / "warehouse/talentiq.duckdb")

    # 2. mandatory deliverables
    deliv = pkg / "01_Mandatory_Deliverables"
    shutil.copytree(sub, deliv)
    for rel in DROP_DELIV:
        rm(deliv / rel)
    if (deliv / "README_SUBMISSION.md").exists():
        (deliv / "README_SUBMISSION.md").rename(deliv / "DELIVERABLES_INDEX.md")
    d10 = deliv / "D10_Power_BI_Dashboard"
    for old in ("WHERE_IS_THE_POWER_BI_PROJECT.md",):
        rm(d10 / old)
    if a.pbix:
        shutil.copy2(a.pbix, d10 / "TalentIQ.pbix")
        pbix_line, pbix_how = "`TalentIQ.pbix` (this folder)", "Double-click to open in Power BI Desktop; if the data path differs, set the `DataFolder` parameter as below and refresh"
    else:
        pbix_line = "Standalone `.pbix` requested from the Power BI owner; not yet included. The PBIP project below is the verified artefact."
        pbix_how = "Not yet included (requested from the Power BI owner); use the PBIP project or the verified PDF"
    (d10 / "POWER_BI_FILES.md").write_text((TPL / "D10_POWER_BI_FILES.md").read_text(encoding="utf-8").replace("{PBIX_LINE}", pbix_line), encoding="utf-8")
    for f, dst in (("11_Presentation/TalentIQ_Final_Presentation.pptx", "D11_Final_Presentation"), ("11_Presentation/TalentIQ_Final_Presentation.pdf", "D11_Final_Presentation"),
                   ("12_Final_Submission/TalentIQ_Executive_Summary.docx", "D12_Executive_Summary"), ("12_Final_Submission/TalentIQ_Executive_Summary.pdf", "D12_Executive_Summary")):
        if sha(ROOT / f) != sha(deliv / dst / Path(f).name):
            sys.exit(f"Stale deliverable: {dst}/{Path(f).name}; rerun tools/build_submission.py")

    # 3. project report and root README
    (pkg / "Project_Report").mkdir()
    for ext in ("docx", "pdf"):
        shutil.copy2(ROOT / f"12_Final_Submission/TalentIQ_Project_Report.{ext}", pkg / "Project_Report")
    readme = (TPL / "README.md").read_text(encoding="utf-8").replace("{PBIX_HOW}", pbix_how).replace(
        "{VALIDATION_STATUS}", "Members' validation entries are completed only by each named member; entries not yet confirmed are shown as Pending.")
    (pkg / "README.md").write_text(readme, encoding="utf-8")

    # 4. remove caches and temporary files
    for p in sorted(pkg.rglob("*"), key=lambda q: -len(q.parts)):
        if (p.is_dir() and p.name in JUNK_DIRS) or (p.is_file() and (p.name in JUNK_FILES or p.suffix in JUNK_SUFFIX)):
            rm(p)
    for p in sorted(pkg.rglob("*"), key=lambda q: -len(q.parts)):  # empty folders left behind
        if p.is_dir() and not any(p.iterdir()):
            p.rmdir()

    # 5. manifest from the final directory, then verify
    man = pkg / "SUBMISSION_MANIFEST.csv"
    files = sorted(p for p in pkg.rglob("*") if p.is_file())
    with open(man, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["path", "bytes", "sha256"])
        for p in files:
            w.writerow([p.relative_to(pkg).as_posix(), p.stat().st_size, sha(p)])
    rows = list(csv.DictReader(open(man, encoding="utf-8")))
    on_disk = {p.relative_to(pkg).as_posix() for p in pkg.rglob("*") if p.is_file()} - {"SUBMISSION_MANIFEST.csv"}
    listed = {r["path"] for r in rows}
    bad = [r["path"] for r in rows if sha(pkg / r["path"]) != r["sha256"] or (pkg / r["path"]).stat().st_size != int(r["bytes"])]
    if on_disk != listed or bad:
        sys.exit(f"Manifest mismatch: extra {sorted(on_disk - listed)[:5]}, missing {sorted(listed - on_disk)[:5]}, changed {bad[:5]}")
    deliverables = sorted(d.name for d in deliv.iterdir() if d.is_dir() and d.name[:1] == "D")
    total = sum(p.stat().st_size for p in pkg.rglob("*") if p.is_file())

    # 6. ZIP
    zp = out / (NAME + ".zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(pkg.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(out).as_posix())
    assert zipfile.ZipFile(zp).testzip() is None
    print(f"HEAD {head} | files {len(rows) + 1} (manifest {len(rows)} + itself) | {total / 1048576:.2f} MB | "
          f"deliverables {len(deliverables)}/13 | pbix {'included' if a.pbix else 'pending'} | manifest verified | zip {zp.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
