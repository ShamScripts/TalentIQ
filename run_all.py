"""Rebuild everything from the raw file. Usage (repository root):  python run_all.py
The pipeline recreates the warehouse and overwrites every derived output, so each run starts from the raw file.
Steps: pipeline -> executed notebooks -> risk load -> synthetic training demo -> STTM -> model registry ->
insights -> assistant evaluation -> docs -> tests."""
import os
import subprocess
import sys

# UTF-8 mode for every child process (Windows defaults to a legacy code page otherwise).
ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}

PY = sys.executable
steps = [
    [PY, "02_Data_Engineering/run_pipeline.py"],
    [PY, "tools/py2nb.py", "02_Data_Engineering/01_data_engineering.py", "05_EDA/02_eda.py", "06_Machine_Learning/03_ml_attrition_model.py"],
    [PY, "02_Data_Engineering/load_risk_scores.py"],
    [PY, "tools/py2nb.py", "06_Machine_Learning/04_fairness_investigation.py"],
    [PY, "02_Data_Engineering/load_training_demo.py"],
    [PY, "02_Data_Engineering/load_benchmarks.py"],
    [PY, "03_Data_Modelling/build_sttm.py"],
    [PY, "-c", "import sys; sys.path.insert(0, 'src'); from talentiq import registry; registry.main()"],
    [PY, "08_AI_Insights/insights_engine.py"],
    [PY, "08_AI_Insights/eval_assistant.py"],
    [PY, "-c", "import sys; sys.path.insert(0, 'src'); from talentiq import rag; rag.build(); print(rag.evaluate()['recall_at_k'])"],
    [PY, "mlops/monitor.py"],
    [PY, "10_Documentation/build_docs.py"],
    [PY, "10_Documentation/build_team_guides.py"],
    [PY, "00_Project_Management/build_contribution_register.py"],
    [PY, "-m", "pytest", "-q", "tests"],
    [PY, "00_Project_Management/build_trackers.py"],
]
for s in steps:
    print(">>", " ".join(s[1:]), flush=True)
    if subprocess.run(s, env=ENV).returncode:
        sys.exit(f"step failed: {' '.join(s)}")
print("ALL STEPS OK")
