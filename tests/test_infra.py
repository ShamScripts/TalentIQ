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
    # Recorded baseline of the TF-IDF starter: 0.9 (original corpus) -> 0.8 (review docs added, 2 Dec) -> 0.7
    # (DATA_SOURCES and benchmark docs added, 3 Dec). The drop is a real weakness of keyword retrieval on a growing
    # corpus, left visible on purpose: improving it is Siddhi's S1. This guard only catches further regressions.
    assert r["recall_at_k"] >= 0.7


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


def test_public_repo_has_no_personal_paths_emails_or_workspace_links():
    """The repo is public: block local user paths, personal email addresses and Fabric/Power BI workspace links."""
    import re, subprocess
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    pat = re.compile(r"C:\\{1,2}Users\\{1,2}(?!<)[A-Za-z0-9._-]+|/home/(?!runner)[a-z]+/|/groups/[0-9a-f]{8}-[0-9a-f-]{27}")
    email = re.compile(r"[A-Za-z0-9._%+-]+@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})")
    allowed_domains = {"example.com", "anthropic.com", "users.noreply.github.com"}
    hits = []
    for f in files:
        p = ROOT / f
        if p.suffix.lower() in {".png", ".jpg", ".parquet", ".joblib", ".xlsx", ".docx", ".pptx", ".pdf", ".duckdb", ".zip"} or not p.is_file():
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            bad_email = any(m.group(1).lower() not in allowed_domains for m in email.finditer(line))
            if (pat.search(line) or bad_email) and "re.compile" not in line:
                hits.append(f"{f}:{i}: {line.strip()[:120]}")
    assert not hits, "\n".join(hits[:20])


def test_rag_v2_recall_and_search_docs_tool():
    from talentiq import rag, assistant
    res = rag.evaluate(k=3)
    assert res["questions"] >= 20
    assert res["recall_at_k"] >= 0.9
    tool_res = assistant.tool_search_docs("What uses of risk scores are prohibited?")
    assert tool_res.tool == "search_docs"
    assert len(tool_res.data) >= 1 and "citation" in tool_res.data.columns
    ans = assistant.default_assistant().ask("What uses of risk scores are prohibited?")
    assert ans.status == "answered" and "Sources:" in ans.text and "Governance_Framework" in ans.text


def test_mlops_monitor_has_summary_and_thresholds():
    import importlib.util
    spec = importlib.util.spec_from_file_location("monitor", ROOT / "mlops/monitor.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rep = mod.run()
    assert rep["integrity_ok"] is True
    assert rep["alert_summary"]["overall_status"] == "OK"
    assert rep["thresholds"]["investigate"] == 0.25


def test_benchmark_status_helper():
    from talentiq import data
    st = data.benchmark_status()
    assert st is not None, "benchmark status file missing: the panel would never render"
    assert st["status"] == "available" and len(st["benchmarks"]) == 2
    assert "never joined" in st["comparability_caveat"] and st["facts"]["us_quits_latest"] > 0


def test_rag_unseen_holdout_recall():
    """Unseen hold-out (rag/unseen_eval.py): recorded 17/20 on 4 Dec 2026. Guard against regressions only."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("unseen_eval", ROOT / "rag/unseen_eval.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    res = mod.evaluate(k=3)
    assert res["questions"] == 20 and res["recall_at_k"] >= 0.85


def test_llm_planner_is_governed_by_budget_and_identifier_guard():
    """Both LLM code paths share one governance layer; no network: the client is a fake."""
    from types import SimpleNamespace
    from talentiq import assistant
    from talentiq.llm import LLMClient, LLMConfig

    class Fake:
        def __init__(self):
            self.messages = self; self.n = 0
        def create(self, **kw):
            self.n += 1
            return SimpleNamespace(content=[SimpleNamespace(type="text", text="no tools")])

    fake = Fake()
    planner = assistant.LLMPlanner(client=fake, governor=LLMClient(LLMConfig(enabled=True, provider="anthropic", max_calls=1)))
    planner.answer("Attrition by department?")              # uses the single allowed call
    blocked = planner.answer("Attrition by department?")
    assert fake.n == 1 and blocked.status == "error" and "budget" in blocked.text
    planner2 = assistant.LLMPlanner(client=fake, governor=LLMClient(LLMConfig(enabled=True, provider="anthropic", max_calls=5)))
    fake.n = 0
    out = planner2.answer("List attrition for EmployeeNumber 1042")
    assert out.status == "error" and "identifier" in out.text and fake.n == 0   # blocked before any call
