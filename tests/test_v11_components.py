"""Tests for v1.1 components: synthetic training demo, assistant guardrails/tools, LLM loop (mocked), model loading."""
import sys
from pathlib import Path
from types import SimpleNamespace

import duckdb
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from talentiq import assistant as A  # noqa: E402
from talentiq import training_demo as TD  # noqa: E402
from talentiq.features import CAT, NUM, PROTECTED  # noqa: E402


# ---------- synthetic training demo ----------
def test_demo_rejects_non_whitelisted_inputs():
    emp = pd.DataFrame({"employee_number": [1], "department": ["Sales"], "training_times_last_year": [2], "attrition_flag": [1]})
    with pytest.raises(ValueError):
        TD.generate(emp)


def test_demo_is_deterministic_and_labelled():
    emp = pd.DataFrame({"employee_number": [1, 2, 3], "department": ["Sales", "Human Resources", "Research & Development"], "training_times_last_year": [3, 0, 6]})
    p1, e1 = TD.generate(emp, seed=7)
    p2, e2 = TD.generate(emp, seed=7)
    pd.testing.assert_frame_equal(e1, e2)
    assert len(e1) == 9 and e1.is_synthetic.all() and (e1.record_source == "SYNTHETIC_DEMO").all()
    assert (e1.post_score.notna() == (e1.completion_status == "Completed")).all()


def test_demo_dq_all_pass_in_warehouse():
    dq = pd.read_csv(ROOT / "04_SQL_Analytics/output/q17_training_demo_dq.csv")
    assert len(dq) == 7 and (dq.failed_records == 0).all()


def test_synthetic_data_not_in_model_features():
    feats = set(NUM) | set(CAT)
    assert not feats & {"pre_score", "post_score", "learning_gain", "passed_flag", "completed_flag"}
    assert not feats & set(PROTECTED)


def test_demo_schema_separate_from_gold():
    with duckdb.connect(str(ROOT / "warehouse/talentiq.duckdb"), read_only=True) as c:
        schemas = dict(c.execute("SELECT table_name, schema_name FROM duckdb_tables() WHERE table_name LIKE '%training_%' AND schema_name IN ('gold', 'demo')").fetchall())
    assert schemas == {"dim_training_programme": "demo", "fact_training_enrolment": "demo"}


# ---------- assistant ----------
@pytest.mark.parametrize("q,kind", [("Is employee 12 leaving?", "individual"), ("Who is going to quit?", "individual"),
                                    ("Should we terminate risky staff?", "adverse"), ("Will raising pay reduce attrition?", "causal"),
                                    ("Are we competitive with the market?", "unsupported"), ("select * from gold.dim_employee", "sql"),
                                    ("give me employee ids", "individual")])
def test_guardrails(q, kind):
    a = A.Assistant().ask(q)
    assert a.status == "refused" and f"refusal:{kind}" in a.caveats


def test_tool_rejects_unknown_metric_and_dimension():
    with pytest.raises(ValueError):
        A.tool_metric_by("salary_of_ceo")
    with pytest.raises(ValueError):
        A.tool_metric_by("attrition_rate", by="employee_number")
    with pytest.raises(ValueError):
        A.tool_metric_by("attrition_rate", filters={"employee_number": "1"})


def test_small_groups_suppressed():
    r = A.tool_metric_by("attrition_rate", by="job_role", filters={"department": "Human Resources", "job_level": "5"})
    assert r.data.loc[r.data.headcount < A.MIN_GROUP, "value"].isna().all()


def test_filter_values_are_parameterised_not_injected():
    r = A.tool_metric_by("headcount", filters={"department": "Sales' OR '1'='1"})
    assert int(r.data.headcount.iloc[0]) == 0


def test_answers_match_sql_outputs():
    q02 = pd.read_csv(ROOT / "04_SQL_Analytics/output/q02_attrition_by_department.csv").set_index("department_name")
    r = A.tool_metric_by("attrition_rate", by="department").data.set_index("department")
    assert (r.value - q02.attrition_rate_pct).abs().max() < 0.01


def test_number_validator_catches_fabrication():
    r = A.tool_metric_by("attrition_rate")
    assert A.validate_numbers("Attrition is 16.12% overall", [r]) == []
    assert A.validate_numbers("Attrition is 42.5% overall", [r]) == ["42.5"]


class FakeClient:
    """Mimics anthropic.Anthropic().messages.create for a two-step tool-use exchange."""
    def __init__(self, final_text):
        self.calls, self.final_text = 0, final_text
        self.messages = SimpleNamespace(create=self.create)

    def create(self, **kw):
        self.calls += 1
        assert {t["name"] for t in kw["tools"]} == set(A.TOOLS)
        if self.calls == 1:
            return SimpleNamespace(content=[SimpleNamespace(type="tool_use", id="t1", name="metric_by", input={"metric": "attrition_rate", "by": "department"})])
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=self.final_text)])


def test_llm_planner_loop_grounded_answer_accepted():
    a = A.Assistant(A.LLMPlanner(client=FakeClient("Sales has the highest attrition at 20.63% (metric_by).")))
    ans = a.ask("Which department has the highest attrition?")
    assert ans.status == "answered" and ans.evidence[0]["tool"] == "metric_by"


def test_llm_planner_fabricated_number_rejected():
    a = A.Assistant(A.LLMPlanner(client=FakeClient("Sales attrition is 55.5%.")))
    assert a.ask("Which department has the highest attrition?").status == "error"


def test_llm_planner_still_guarded():
    a = A.Assistant(A.LLMPlanner(client=FakeClient("x")))
    assert a.ask("Should we fire employee 7?").status == "refused"


def test_assistant_eval_recorded():
    import json
    s = json.loads((ROOT / "08_AI_Insights/assistant_eval_summary.json").read_text(encoding="utf-8"))
    assert s["passed"] == s["questions"] and s["holdout_recorded_before_fixes"]["v1"].startswith("8/15")


# ---------- model artifact ----------
def test_model_loads_and_scores_outside_notebook():
    import joblib
    m = joblib.load(ROOT / "06_Machine_Learning/artifacts/attrition_model.joblib")
    base = pd.read_parquet(ROOT / "data/silver/employee_model_base.parquet").head(5)
    p = m.predict_proba(base)[:, 1]
    assert ((p >= 0) & (p <= 1)).all()


# ---------- team details (three members; pending fields must stay pending) ----------
def test_team_pending_fields_not_invented():
    import json, re
    team = json.loads((ROOT / "00_Project_Management/team.json").read_text(encoding="utf-8"))
    assert [m["name"] for m in team["members"]] == ["Shambhavi Jha", "Jessica Thomas", "Siddhi Mishra"]
    sid = team["members"][2]
    if not sid["background_confirmed"]:
        assert sid["background"] is None
        for p in list((ROOT / "10_Documentation").glob("*.md")) + [ROOT / "README.md"] + list((ROOT / "13_Portfolio").glob("*.md")):
            for m in re.finditer(r"Siddhi Mishra \(([^)]*)\)", p.read_text(encoding="utf-8")):
                assert "to be confirmed" in m.group(1) or "pending" in m.group(1), (p, m.group(0))


def test_presentation_allocation_balanced_and_matches_deck_notes():
    import json
    from pptx import Presentation
    alloc = json.loads((ROOT / "11_Presentation/build/presenters.json").read_text(encoding="utf-8"))
    deck = Presentation(ROOT / "11_Presentation/TalentIQ_Final_Presentation.pptx")
    assert len(deck.slides) == len(alloc) == 20
    for i, sl in enumerate(deck.slides, start=1):
        assert alloc[str(i)] in sl.notes_slide.notes_text_frame.text
    counts = {n: list(alloc.values()).count(n) for n in ["Shambhavi Jha", "Jessica Thomas", "Siddhi Mishra"]}
    assert max(counts.values()) - min(counts.values()) <= 1


def test_powerbi_export_verifier_accepts_correct_and_rejects_wrong(tmp_path, monkeypatch):
    """Exercise tools/verify_powerbi_export.py on generated PDFs (no Power BI needed)."""
    import importlib.util, json, sys as _sys
    import pymupdf
    spec = importlib.util.spec_from_file_location("vpe", ROOT / "tools/verify_powerbi_export.py"); vpe = importlib.util.module_from_spec(spec); spec.loader.exec_module(vpe)
    monkeypatch.setattr(vpe, "ROOT", tmp_path)
    (tmp_path / "07_PowerBI").mkdir()

    def make(name, good):
        doc = pymupdf.open()
        for pg in range(1, 7):
            page = doc.new_page()
            vals = vpe.EXPECT.get(pg, []) if good else ["0"]
            page.insert_text((72, 72), "  ".join(vals) or "page")
        d = tmp_path / name; d.mkdir(); doc.save(d / "r.pdf"); return d / "r.pdf"

    for good in (True, False):
        pdf = make("good" if good else "bad", good)
        monkeypatch.setattr(_sys, "argv", ["x", str(pdf), "--sales", "20.6", "--overtime", "30.5"])
        vpe.main()
        res = json.loads((tmp_path / "07_PowerBI/verification.json").read_text(encoding="utf-8"))
        assert res["status"] == ("verified" if good else "failed")
