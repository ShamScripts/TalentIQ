"""Rebuild everything from the raw file: pipeline -> notebooks (executed) -> risk load -> tests.
Usage (repository root):  python run_all.py"""
import subprocess, sys
steps = [
    [sys.executable, "02_Data_Engineering/run_pipeline.py"],
    [sys.executable, "tools/py2nb.py", "02_Data_Engineering/01_data_engineering.py", "05_EDA/02_eda.py",
     "06_Machine_Learning/03_ml_attrition_model.py"],
    [sys.executable, "02_Data_Engineering/load_risk_scores.py"],
    [sys.executable, "03_Data_Modelling/build_sttm.py"],
    [sys.executable, "08_AI_Insights/insights_engine.py"],
    [sys.executable, "10_Documentation/build_docs.py"],
    [sys.executable, "-m", "pytest", "-q", "tests"],
]
for s in steps:
    print(">>", " ".join(s[1:]), flush=True)
    r = subprocess.run(s)
    if r.returncode:
        sys.exit(f"step failed: {' '.join(s)}")
print("ALL STEPS OK")
