"""Ensure the DuckDB warehouse exists (it is a build artifact, not committed to Git).
Builds it from the hash-verified raw CSV plus the committed model scores in a few seconds; notebooks are not re-executed.
Used by the Streamlit app at startup (local, Docker, Streamlit Community Cloud)."""
import os
import subprocess
import sys

from .config import ROOT, WAREHOUSE


def ensure_warehouse() -> bool:
    """Return True if the warehouse had to be built."""
    if WAREHOUSE.exists():
        return False
    env = {**os.environ, "PYTHONUTF8": "1"}
    for step in ["02_Data_Engineering/run_pipeline.py", "02_Data_Engineering/load_risk_scores.py", "02_Data_Engineering/load_training_demo.py"]:
        r = subprocess.run([sys.executable, str(ROOT / step)], cwd=ROOT, env=env, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"warehouse bootstrap failed at {step}: {r.stdout[-800:]} {r.stderr[-800:]}")
    return True
