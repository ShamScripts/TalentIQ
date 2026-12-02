"""SYNTHETIC training-effectiveness demonstration module.

Why synthetic: Project 9 requires a Training Effectiveness KPI, but the IBM dataset only records participation
(TrainingTimesLastYear). Any external training-outcome dataset would describe different people, and joining it to IBM
employees by an arbitrary ID would fabricate records. So TalentIQ demonstrates the *capability* (model, SQL, KPIs,
dashboard) on clearly labelled synthetic outcomes.

Rules enforced here and tested:
- Every row carries is_synthetic = TRUE and record_source = 'SYNTHETIC_DEMO'.
- The number of enrolments per employee equals the real IBM TrainingTimesLastYear (the only real input).
- Generation uses ONLY employee_number, department and training count. It never reads attrition, satisfaction,
  performance or pay, so synthetic outcomes cannot create or echo attrition patterns.
- Synthetic data is never used by the attrition model.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .config import DEMO, ROOT, settings
from .log import get_logger

GENERATOR_VERSION = "training-demo-1.0"
PASS_MARK = 70.0
# programme_id, name, scope (department or 'All'), delivery, duration_hours, assumed mean learning gain (demo parameter)
PROGRAMMES = [
    ("TP01", "Onboarding Essentials", "All", "Blended", 8, 12.0),
    ("TP02", "Data Literacy Foundations", "All", "E-learning", 6, 9.0),
    ("TP03", "Wellbeing and Resilience", "All", "Workshop", 4, 5.0),
    ("TP04", "Leading Teams", "All", "Workshop", 12, 7.0),
    ("TP05", "Consultative Selling", "Sales", "Workshop", 10, 10.0),
    ("TP06", "Laboratory Quality and Safety", "Research & Development", "Blended", 8, 14.0),
    ("TP07", "Research Methods", "Research & Development", "E-learning", 10, 6.0),
    ("TP08", "People Analytics Basics", "Human Resources", "E-learning", 6, 11.0),
]
COMPLETION = {"Completed": 0.85, "In progress": 0.07, "Withdrawn": 0.08}


def generate(employees: pd.DataFrame, seed: int | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """employees: columns employee_number, department, training_times_last_year (real IBM values)."""
    allowed = {"employee_number", "department", "training_times_last_year"}
    if set(employees.columns) - allowed:
        raise ValueError(f"training demo may only use {allowed}; got {set(employees.columns)}")
    seed = settings()["random_seed"] + 2026 if seed is None else seed
    rng = np.random.default_rng(seed)
    prog = pd.DataFrame(PROGRAMMES, columns=["programme_id", "programme_name", "scope", "delivery_mode", "duration_hours", "demo_mean_gain"])
    rows = []
    for e in employees.sort_values("employee_number").itertuples(index=False):
        eligible = prog[(prog.scope == "All") | (prog.scope == e.department)].programme_id.tolist()
        n = int(e.training_times_last_year)
        picks = list(rng.choice(eligible, size=n, replace=n > len(eligible)))
        seen: dict[str, int] = {}
        for pid in picks:
            seen[pid] = seen.get(pid, 0) + 1
            status = rng.choice(list(COMPLETION), p=list(COMPLETION.values()))
            pre = float(np.clip(rng.normal(58, 12), 10, 95))
            post = None
            if status == "Completed":
                gain = rng.normal(prog.set_index("programme_id").loc[pid, "demo_mean_gain"], 8)
                post = float(np.clip(pre + gain, 0, 100))
            rows.append({"employee_number": int(e.employee_number), "programme_id": pid, "cohort_seq": seen[pid],
                         "completion_status": status, "pre_score": round(pre, 1), "post_score": None if post is None else round(post, 1)})
    enr = pd.DataFrame(rows)
    enr.insert(0, "enrolment_id", [f"SYN-ENR-{i:05d}" for i in range(1, len(enr) + 1)])
    enr["learning_gain"] = (enr.post_score - enr.pre_score).round(1)
    enr["passed"] = np.where(enr.post_score.isna(), None, enr.post_score >= PASS_MARK)
    for df in (enr, prog):
        df["is_synthetic"] = True
        df["record_source"] = "SYNTHETIC_DEMO"
        df["generator_version"] = GENERATOR_VERSION
    enr["generator_seed"] = seed
    return prog, enr


def main() -> int:
    log = get_logger("training_demo")
    base = pd.read_parquet(ROOT / "data/silver/employee_model_base.parquet",
                           columns=["employee_number", "department", "training_times_last_year"])
    prog, enr = generate(base)
    DEMO.mkdir(parents=True, exist_ok=True)
    prog.to_parquet(DEMO / "demo_training_programme.parquet", index=False)
    enr.to_parquet(DEMO / "demo_training_enrolment.parquet", index=False)
    meta = {"generator_version": GENERATOR_VERSION, "seed": int(enr.generator_seed.iloc[0]), "programmes": len(prog),
            "enrolments": len(enr), "employees_with_enrolments": int(enr.employee_number.nunique()),
            "inputs_used": ["employee_number", "department", "training_times_last_year"],
            "label": "SYNTHETIC DEMONSTRATION DATA - not observed outcomes"}
    (DEMO / "_demo_manifest.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    log.info("synthetic training demo: %s", meta)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
