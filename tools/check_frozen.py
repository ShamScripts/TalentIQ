"""Check a team branch against the frozen core before committing or opening a pull request.

Usage (from the repo root):
  python tools/check_frozen.py            # report frozen/shared files changed vs origin/main (committed + uncommitted)
  python tools/check_frozen.py --restore  # discard UNCOMMITTED changes to frozen paths (e.g. rebuild noise from run_all.py)

Exit code 1 if any frozen path differs from origin/main. Shared files are reported for review but do not fail.
Running `python run_all.py` rewrites ~20 frozen files with run-specific noise (batch IDs, timings, model bytes);
that noise is expected and must not be committed: use --restore after a rebuild.
See 00_Project_Management/Handover/FINAL_HANDOVER.md.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Frozen core: change only via a reviewed bug-fix pull request approved by Shambhavi.
FROZEN = [
    "01_Raw_Datasets/", "02_Data_Engineering/", "03_Data_Modelling/", "04_SQL_Analytics/", "05_EDA/",
    "06_Machine_Learning/", "09_Governance/", "10_Documentation/", "data/", "DATA_SOURCES.md",
    "08_AI_Insights/insights_engine.py", "08_AI_Insights/facts.json", "08_AI_Insights/AI_Insights_Report.md",
    "src/talentiq/config.py", "src/talentiq/log.py", "src/talentiq/features.py", "src/talentiq/training_demo.py",
    "src/talentiq/benchmarks.py", "src/talentiq/registry.py", "src/talentiq/bootstrap.py",
    "tests/test_talentiq.py", "tests/test_benchmarks.py", "run_all.py", ".gitattributes",
    "11_Presentation/", "12_Final_Submission/", "logs/", "00_Project_Management/TalentIQ_Compliance_Tracker.xlsx",
]
# Shared: allowed on team branches, but say why in the pull request; Shambhavi reviews.
SHARED = ["requirements.txt", "README.md", ".gitignore", ".github/", "tests/test_infra.py", "CONTRIBUTING.md",
          "00_Project_Management/"]


def _git(*args: str) -> list[str]:
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [line for line in out.splitlines() if line.strip()]


def _match(path: str, rules: list[str]) -> bool:
    return any(path == r or (r.endswith("/") and path.startswith(r)) for r in rules)


def changed_files(base: str) -> set[str]:
    merge_base = _git("merge-base", base, "HEAD")[0]
    committed = set(_git("diff", "--name-only", merge_base, "HEAD"))
    uncommitted = set(_git("diff", "--name-only", "HEAD")) | set(_git("diff", "--name-only", "--cached"))
    return committed | uncommitted


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--restore", action="store_true", help="discard uncommitted changes to frozen paths")
    a = ap.parse_args()
    if a.restore:
        dirty = sorted(p for p in set(_git("diff", "--name-only", "HEAD")) if _match(p, FROZEN))
        if dirty:
            subprocess.run(["git", "restore", "--staged", "--worktree", "--source=HEAD", "--", *dirty], cwd=ROOT, check=True)
        print(f"restored {len(dirty)} frozen file(s) to HEAD")
    files = changed_files(a.base)
    frozen = sorted(p for p in files if _match(p, FROZEN))
    shared = sorted(p for p in files if _match(p, SHARED) and p not in frozen)
    for title, items in [("FROZEN (must not change on a team branch)", frozen), ("SHARED (explain in the PR)", shared)]:
        print(f"{title}: {len(items)}")
        for p in items:
            print(f"  {p}")
    if frozen:
        print("If these are only rebuild noise, run: python tools/check_frozen.py --restore")
    return 1 if frozen else 0


if __name__ == "__main__":
    sys.exit(main())
