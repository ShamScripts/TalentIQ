"""Tests for handover infrastructure starters: RAG retrieval, LLM framework guards, MLOps monitor, secrets templates, Fabric parity file."""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "mlops"))
from talentiq import llm, rag  # noqa: E402


def test_rag_index_builds_and_cites():
    info = rag.build()
    assert info["chunks"] > 50 and info["sources"] >= 10
    a = rag.answer("What uses of risk scores are prohibited?")
    assert a["status"] == "retrieved" and any("Governance" in c["source"] for c in a["citations"])


def test_rag_refuses_low_evidence():
    assert rag.answer("recipe for chocolate cake with almonds")["status"] == "no_evidence"


def test_rag_retrieval_baseline_recorded():
    r = rag.evaluate()
    assert r["recall_at_k"] >= 0.8  # starter baseline 0.9; regressions below 0.8 fail


def test_llm_disabled_by_default(monkeypatch):
    monkeypatch.delenv("TALENTIQ_LLM_PROVIDER", raising=False); monkeypatch.delenv("TALENTIQ_LLM_ENABLED", raising=False)
    with pytest.raises(llm.LLMDisabled):
        llm.LLMClient().complete("s", [{"role": "user", "content": "hi"}])


def test_llm_budget_and_identifier_guard():
    c = llm.LLMClient(llm.LLMConfig(provider="mock", enabled=True, max_calls=1))
    assert c.complete("s", [{"role": "user", "content": "aggregate question"}]).startswith("MOCK")
    with pytest.raises(llm.BudgetExceeded):
        c.complete("s", [{"role": "user", "content": "again"}])
    c2 = llm.LLMClient(llm.LLMConfig(provider="mock", enabled=True))
    with pytest.raises(ValueError):
        c2.complete("s", [{"role": "user", "content": "employee_number 1042 risk"}])


def test_grounded_answer_rejects_fabrication_and_bad_citations():
    passages = ["The threshold 0.20 was chosen on out-of-fold development data."]
    good = llm.LLMClient(llm.LLMConfig(provider="mock", enabled=True), transport=lambda s, m, c: "The threshold was 0.20 [1].")
    assert llm.grounded_answer("threshold?", passages, good)["status"] == "answered"
    bad = llm.LLMClient(llm.LLMConfig(provider="mock", enabled=True), transport=lambda s, m, c: "The threshold was 0.35 [2].")
    r = llm.grounded_answer("threshold?", passages, bad)
    assert r["status"] == "rejected" and "0.35" in r["reason"]["untraceable_numbers"] and r["reason"]["bad_citations"] == [2]


def test_monitor_stable_on_reference_and_detects_injected_drift():
    import monitor
    assert monitor.run()["alerts"] == [] and monitor.run()["integrity_ok"]
    df = pd.read_parquet(ROOT / "data/silver/employee_model_base.parquet").copy()
    df["overtime"] = "Yes"; df["monthly_income"] = df["monthly_income"] * 2.5
    rep = monitor.run(df)
    assert {"overtime", "monthly_income"} <= set(rep["alerts"])
    monitor.run()  # restore baseline report


def test_secret_templates_contain_no_values_and_are_ignored():
    gi = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert ".env" in gi and ".streamlit/secrets.toml" in gi
    env = (ROOT / ".env.example").read_text(encoding="utf-8")
    for line in env.splitlines():
        if line.startswith(("ANTHROPIC_API_KEY", "TALENTIQ_LLM_API_KEY")):
            assert line.split("=", 1)[1].split("#")[0].strip() == ""


def test_fabric_local_parity_recorded():
    p = ROOT / "fabric/local_parity_results.csv"
    df = pd.read_csv(p)
    assert len(df) == 7 and (df.rows_spark == df.rows_duckdb).all() and (df.max_numeric_diff == 0).all() and df.text_equal.all()
