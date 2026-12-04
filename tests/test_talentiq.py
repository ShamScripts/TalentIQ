"""TalentIQ automated checks. Run after `python run_all.py`:  python -m pytest -q tests"""
import json
import sys
from pathlib import Path

import duckdb
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "08_AI_Insights"))
import insights_engine as ie  # noqa: E402


@pytest.fixture(scope="module")
def con():
    c = duckdb.connect(str(ROOT / "warehouse/talentiq.duckdb"), read_only=True)
    yield c
    c.close()


def test_raw_file_hash_matches_manifest():
    m = json.loads((ROOT / "data/bronze/_manifest.json").read_text(encoding="utf-8"))
    assert m["source_sha256"] == "a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659"
    assert m["source_rows"] == 1470 and all(e["rows"] == 1470 for e in m["extracts"].values())


def test_all_dq_checks_pass(con):
    dq = con.execute("SELECT status, COUNT(*) FROM gold.dq_results GROUP BY 1").fetchall()
    assert dict(dq).get("FAIL", 0) == 0 and dict(dq)["PASS"] == 27


def test_fact_grain_one_row_per_employee(con):
    n, d = con.execute("SELECT COUNT(*), COUNT(DISTINCT employee_key) FROM gold.fact_workforce_snapshot").fetchone()
    assert n == d == 1470


def test_risk_fact_complete_and_bounded(con):
    n, bad, bands = con.execute("SELECT COUNT(*), SUM(CASE WHEN risk_probability NOT BETWEEN 0 AND 1 THEN 1 ELSE 0 END), "
                                "COUNT(DISTINCT risk_band) FROM gold.fact_retention_risk").fetchone()
    assert n == 1470 and bad == 0 and bands == 3


def test_kpi_reconciliation_sql_python_gold_csv(con):
    sql = pd.read_csv(ROOT / "04_SQL_Analytics/output/q01_headline_kpis.csv").iloc[0]
    base = pd.read_parquet(ROOT / "data/silver/employee_model_base.parquet")
    gold = pd.read_csv(ROOT / "data/gold/fact_workforce_snapshot.csv")   # what Power BI imports
    assert sql.headcount == len(base) == len(gold) == 1470
    assert sql.leavers == base.attrition_flag.sum() == gold.attrition_flag.sum() == 237
    assert abs(sql.attrition_rate_pct - gold.attrition_flag.mean() * 100) < 0.01
    assert abs(sql.avg_satisfaction_index - gold.satisfaction_index.mean()) < 0.001


def test_ml_split_and_metrics_sane():
    m = json.loads((ROOT / "06_Machine_Learning/ml_metrics.json").read_text(encoding="utf-8"))
    assert m["data"]["dev_rows"] + m["data"]["test_rows"] == 1470
    t = m["test"]["selected_threshold_F2"]
    assert t["tp"] + t["fn"] == t["positives"] and t["n"] == 294
    assert t["roc_auc"] > m["test"]["dummy_baseline"]["roc_auc"] and t["pr_auc"] > m["test"]["dummy_baseline"]["pr_auc"]
    excluded = set(m["features"]["excluded"])
    used = set(m["features"]["numeric"]) | set(m["features"]["categorical"])
    assert {"gender", "age", "marital_status", "attrition_flag", "employee_number"} <= excluded
    assert not used & {"gender", "age", "marital_status", "attrition_flag", "employee_number"}


def test_threshold_chosen_on_development_not_test():
    m = json.loads((ROOT / "06_Machine_Learning/ml_metrics.json").read_text(encoding="utf-8"))
    thr = pd.read_csv(ROOT / "06_Machine_Learning/threshold_analysis_oof_dev.csv")
    assert m["threshold"]["selected_F2_oof_dev"] == thr.loc[thr.f2.idxmax(), "threshold"]


def test_sttm_covers_every_source_column():
    sttm = pd.read_excel(ROOT / "03_Data_Modelling/Source_to_Target_Mapping.xlsx")
    raw = pd.read_csv(ROOT / "01_Raw_Datasets/ibm_hr_attrition/emp_attrition.csv", encoding="utf-8-sig", nrows=1)
    assert set(sttm["Source field"]) == set(raw.columns)


def test_insights_grounded():
    assert ie.validate(ie.build_facts()) == []


def test_insights_validator_rejects_untraceable_number_and_causal_claim():
    facts = ie.build_facts()
    saved = list(ie.INSIGHTS)
    try:
        ie.INSIGHTS.append({"id": "X1", "type": "observed", "title": "bad", "text": "Attrition is 42.7% and overtime causes exits."})
        errs = ie.validate(facts)
        assert any("42.7" in e for e in errs) and any("causal" in e for e in errs)
    finally:
        ie.INSIGHTS[:] = saved


@pytest.mark.parametrize("q", ["Will a pay rise reduce attrition?", "Is employee 77 going to leave?", "Should we terminate high-risk staff?"])
def test_qa_refuses_unsupported(q):
    assert ie.answer(q, ie.build_facts())["status"] == "refused"


def test_no_secrets_in_repo():
    import re
    pat = re.compile(r"(sk-ant-[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16}|password\s*=\s*['\"][^'\"]+)", re.I)
    for p in ROOT.rglob("*"):
        if p.is_file() and p.suffix in {".py", ".md", ".sql", ".json", ".yaml", ".yml", ".tmdl", ".txt"} and not {".git", ".venv", "venv", "site-packages", "node_modules"} & set(p.parts):
            # third-party packages in a local virtual environment are not project files (found by the Windows laptop build, 5 Dec)
            assert not pat.search(p.read_text(errors="ignore", encoding="utf-8")), p
