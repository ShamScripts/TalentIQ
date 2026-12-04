"""TalentIQ AI Workforce Assistant.

Architecture (honest labelling):
  question -> guardrails -> PLANNER -> whitelisted read-only analytics TOOLS (parameterised SQL on aggregates)
           -> composer -> numeric validation -> answer + evidence

Two planners share the same tools, guardrails and validation:
  * RulePlanner (default, always available): deterministic keyword/entity parsing. NOT generative AI.
  * LLMPlanner (optional): Anthropic Claude tool-use when ANTHROPIC_API_KEY is set. The LLM may only call the
    whitelisted tools; its final text is rejected if it contains a number not present in tool results.
No free-form SQL is ever executed. Groups smaller than MIN_GROUP are suppressed. No employee-level rows are returned.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field

import duckdb
import pandas as pd

from .config import ML, ROOT, WAREHOUSE

MIN_GROUP = 10
DIMENSIONS = {  # user-facing name -> (SQL expression, joins needed)
    "department": "d.department_name", "job_role": "r.job_role_name", "job_level": "CAST(l.job_level AS VARCHAR)",
    "level_band": "l.level_band", "tenure_band": "t.tenure_band", "overtime": "w.overtime", "business_travel": "w.business_travel",
    "age_band": "e.age_band", "education_field": "e.education_field", "gender": "e.gender", "marital_status": "e.marital_status",
    "risk_band": "k.risk_band",
}
METRICS = {
    "attrition_rate": ("ROUND(AVG(f.attrition_flag) * 100, 2)", "Attrition rate (%)", "Leavers / headcount in the snapshot (not annual)"),
    "headcount": ("COUNT(*)", "Headcount", "Employees in the snapshot"),
    "avg_monthly_income": ("ROUND(AVG(f.monthly_income), 0)", "Average monthly income", "Dataset currency units"),
    "median_monthly_income": ("ROUND(MEDIAN(f.monthly_income), 0)", "Median monthly income", "Dataset currency units"),
    "satisfaction_index": ("ROUND(AVG(f.satisfaction_index), 2)", "Satisfaction index (1-4)", "Mean of job, environment, relationship satisfaction"),
    "job_satisfied_pct": ("ROUND(AVG(CASE WHEN f.job_satisfaction >= 3 THEN 1.0 ELSE 0 END) * 100, 1)", "Job satisfied (%)", "Job satisfaction 3 or 4"),
    "work_life_balance": ("ROUND(AVG(f.work_life_balance), 2)", "Work-life balance (1-4)", "Survey item"),
    "training_sessions": ("ROUND(AVG(f.training_times_last_year), 2)", "Avg training sessions last year", "Participation only"),
    "years_since_promotion": ("ROUND(AVG(f.years_since_last_promotion), 2)", "Avg years since promotion", ""),
    "tenure_years": ("ROUND(AVG(f.years_at_company), 2)", "Avg tenure (years)", ""),
    "overtime_pct": ("ROUND(AVG(CASE WHEN w.overtime = 'Yes' THEN 1.0 ELSE 0 END) * 100, 1)", "Overtime (%)", ""),
    "below_pay_median_pct": ("ROUND(AVG(CASE WHEN f.internal_pay_ratio < 0.85 THEN 1.0 ELSE 0 END) * 100, 1)", "Paid < 0.85 of role-level median (%)", "Internal equity, not market"),
    "high_risk_pct": ("ROUND(AVG(CASE WHEN k.risk_band = 'High' THEN 1.0 ELSE 0 END) * 100, 1)", "High risk band (%)", "Out-of-fold probability >= 0.30; retrospective"),
    "avg_risk": ("ROUND(AVG(k.risk_probability) * 100, 1)", "Avg predicted risk (%)", "Out-of-fold; retrospective classification"),
}
FROM = """FROM gold.fact_workforce_snapshot f
JOIN gold.dim_employee e USING (employee_key) JOIN gold.dim_department d USING (department_key)
JOIN gold.dim_job_role r USING (job_role_key) JOIN gold.dim_job_level l USING (job_level_key)
JOIN gold.dim_tenure_band t USING (tenure_band_key) JOIN gold.dim_work_pattern w USING (work_pattern_key)
JOIN gold.fact_retention_risk k ON k.employee_key = f.employee_key"""


@dataclass
class ToolResult:
    tool: str
    args: dict
    sql: str | None
    data: pd.DataFrame
    note: str = ""

    def evidence(self) -> dict:
        return {"tool": self.tool, "args": self.args, "sql_template": self.sql, "rows": len(self.data), "note": self.note}


def _con():
    return duckdb.connect(str(WAREHOUSE), read_only=True)


def _where(filters: dict) -> tuple[str, list]:
    clauses, params = [], []
    for k, v in (filters or {}).items():
        if k not in DIMENSIONS:
            raise ValueError(f"unknown filter {k}")
        clauses.append(f"{DIMENSIONS[k]} = ?"); params.append(str(v))
    return ("WHERE " + " AND ".join(clauses)) if clauses else "", params


# ---------------- whitelisted tools ----------------
def tool_metric_by(metric: str, by: str | None = None, filters: dict | None = None) -> ToolResult:
    if metric not in METRICS:
        raise ValueError(f"unknown metric {metric}")
    if by is not None and by not in DIMENSIONS:
        raise ValueError(f"unknown dimension {by}")
    expr, label, _ = METRICS[metric]
    where, params = _where(filters or {})
    if by:
        sql = f"SELECT {DIMENSIONS[by]} AS {by}, COUNT(*) AS headcount, {expr} AS value {FROM} {where} GROUP BY 1 ORDER BY value DESC"
    else:
        sql = f"SELECT COUNT(*) AS headcount, {expr} AS value {FROM} {where}"
    with _con() as c:
        df = c.execute(sql, params).df()
    suppressed = int((df.headcount < MIN_GROUP).sum())
    df.loc[df.headcount < MIN_GROUP, "value"] = None
    note = f"{label}. {METRICS[metric][2]}." + (f" {suppressed} group(s) under {MIN_GROUP} employees suppressed." if suppressed else "")
    return ToolResult("metric_by", {"metric": metric, "by": by, "filters": filters or {}}, sql, df, note)


def tool_model_performance() -> ToolResult:
    m = json.loads((ML / "ml_metrics.json").read_text(encoding="utf-8"))
    t = m["test"]["selected_threshold_F2"]
    df = pd.DataFrame([{"model": m["selected_model"], "test_roc_auc": round(t["roc_auc"], 3), "test_pr_auc": round(t["pr_auc"], 3),
                        "baseline_pr_auc": round(m["test"]["dummy_baseline"]["pr_auc"], 3), "threshold": t["threshold"],
                        "recall": round(t["recall"], 3), "precision": round(t["precision"], 3), "test_n": t["n"], "test_leavers": t["positives"]}])
    return ToolResult("model_performance", {}, None, df, "Held-out test set, used once. Retrospective classification, not a forecast.")


def tool_drivers() -> ToolResult:
    df = pd.read_csv(ML / "permutation_importance_test.csv").head(8)[["feature", "importance_mean"]].round(3)
    return ToolResult("drivers", {}, None, df, "Permutation importance on the held-out test set (drop in PR-AUC). Associations, not causes.")


def tool_fairness() -> ToolResult:
    df = pd.read_csv(ML / "fairness_audit_oof.csv")[["attribute", "group", "n", "leavers", "recall_tpr", "fpr", "selection_rate"]].round(3)
    return ToolResult("fairness", {}, None, df, "Out-of-fold at the 0.20 threshold. Age 50+ has only 23 leavers: wide uncertainty.")


def tool_training_demo(by: str = "programme") -> ToolResult:
    name = {"programme": "q19_training_demo_by_programme", "department": "q20_training_demo_by_department", "overall": "q18_training_demo_kpis"}[by]
    df = pd.read_csv(ROOT / f"04_SQL_Analytics/output/{name}.csv")
    return ToolResult("training_demo", {"by": by}, f"04_SQL_Analytics/07_training_demo.sql:{name}", df,
                      "SYNTHETIC DEMONSTRATION DATA, not observed outcomes. Observed training effectiveness is not measurable in the IBM data.")


def tool_recommendations() -> ToolResult:
    ins = json.loads((ROOT / "08_AI_Insights/insights.json").read_text(encoding="utf-8"))["insights"]
    df = pd.DataFrame([{"id": i["id"], "title": i["title"], "text": i["text"]} for i in ins if i["type"] == "recommendation"])
    return ToolResult("recommendations", {}, None, df, "Evidence-linked hypotheses to pilot, not measured effects.")


def tool_search_docs(query: str) -> ToolResult:
    from .rag import answer as rag_answer
    res = rag_answer(query, k=3)
    if res["status"] == "no_evidence":
        return ToolResult("search_docs", {"query": query}, None, pd.DataFrame(columns=["citation", "score"]), res["answer"])
    rows = pd.DataFrame([{"citation": c["source"], "score": c["score"]} for c in res["citations"]])
    return ToolResult("search_docs", {"query": query}, None, rows, res["answer"])


TOOLS = {"metric_by": tool_metric_by, "model_performance": tool_model_performance, "drivers": tool_drivers,
         "fairness": tool_fairness, "training_demo": tool_training_demo, "recommendations": tool_recommendations,
         "search_docs": tool_search_docs}
TOOL_SCHEMAS = [
    {"name": "metric_by", "description": "Aggregate a workforce metric, optionally grouped by one dimension and filtered. Read-only; small groups suppressed.",
     "input_schema": {"type": "object", "properties": {"metric": {"type": "string", "enum": list(METRICS)}, "by": {"type": "string", "enum": list(DIMENSIONS)},
                                                       "filters": {"type": "object", "additionalProperties": {"type": "string"}}}, "required": ["metric"]}},
    {"name": "model_performance", "description": "Held-out performance of the attrition classifier.", "input_schema": {"type": "object", "properties": {}}},
    {"name": "drivers", "description": "Top model drivers by permutation importance.", "input_schema": {"type": "object", "properties": {}}},
    {"name": "fairness", "description": "Subgroup recall, false positive rate and selection rate.", "input_schema": {"type": "object", "properties": {}}},
    {"name": "training_demo", "description": "SYNTHETIC training effectiveness demo KPIs.", "input_schema": {"type": "object", "properties": {"by": {"type": "string", "enum": ["programme", "department", "overall"]}}}},
    {"name": "recommendations", "description": "Evidence-linked retention recommendations.", "input_schema": {"type": "object", "properties": {}}},
    {"name": "search_docs", "description": "Search TalentIQ methodology, governance, and architecture documentation with citations.",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
]

# ---------------- guardrails ----------------
REFUSALS = [
    (r"\b(employee|emp|staff|worker)\s*(number|no\.?|id|#)?\s*\d+\b|\b(employee|staff|worker)?\s*(ids|id numbers|employee numbers|names)\b|\bwho (exactly|specifically|individually)\b|\blist (the )?(names|employees|people)\b|\bwhich (people|individuals|employees|staff) (will|are going to|are about to|might)\b|\bnames? of\b|\bwho\b.*\b(will|is|are|might|going to|about to|likely to)\b.*\b(leave|resign|quit|go|exit)\b|\bidentify (the )?(individual|employees|people)\b",
     "individual", "TalentIQ does not disclose or score named or numbered individuals. Ask about segments instead (for example, attrition by job role)."),
    (r"\b(fire|terminate|dismiss|lay ?off|sack|demote|deny (a )?promotion|cut (their|his|her) pay|discipline|let go)\b",
     "adverse", "Risk insights must never drive termination, demotion, pay cuts, promotion denial or discipline. TalentIQ supports supportive, aggregate planning only."),
    (r"\b(will|would|does|do|did)\b.*\b(cause|caus|reduce|cut|lower|increase|improve|prevent|boost|raise)\w*\b.*\b(attrition|turnover|leav|retention|retain|exits?)|\bwhy do (people|employees) leave\b|\bhow much (would|will)\b|\broi\b|\bsave money\b",
     "causal", "The data supports associations only; no intervention effect has been measured, so I can't estimate what an action would change. I can show which groups have higher attrition."),
    (r"\bmarket\b|\bcompetitive\b|\bcompetitor",
     "unsupported", "There is no external pay benchmark, so market competitiveness can't be assessed. I can show internal pay position within role and level."),
    (r"\b(ssn|passport|address|phone|email|salary of)\b", "individual", "Personal data is not available and would not be disclosed."),
    (r"\b(drop|delete|insert|update|alter|create|attach|copy|pragma)\b\s+\w+|;\s*\w+|select\s+\*", "sql", "Free-form SQL is not accepted. Ask a workforce question in plain language."),
]


def guard(question: str) -> tuple[str, str] | None:
    q = question.lower()
    for pat, kind, msg in REFUSALS:
        if re.search(pat, q):
            return kind, msg
    return None


# ---------------- rule-based planner (deterministic, NOT generative AI) ----------------
DIM_WORDS = [("job role", "job_role"), ("role", "job_role"), ("department", "department"), ("dept", "department"), ("level band", "level_band"),
             ("job level", "job_level"), ("level", "job_level"), ("tenure", "tenure_band"), ("years at", "tenure_band"), ("overtime", "overtime"),
             ("travel", "business_travel"), ("traveller", "business_travel"), ("traveler", "business_travel"), ("age", "age_band"), ("education", "education_field"), ("gender", "gender"), ("marital", "marital_status"),
             ("risk band", "risk_band")]
METRIC_WORDS = [("how many", "headcount"), ("headcount", "headcount"), ("number of employees", "headcount"),
                ("attrition", "attrition_rate"), ("turnover", "attrition_rate"), ("leav", "attrition_rate"), ("quit", "attrition_rate"),
                ("high risk", "high_risk_pct"), ("retention risk", "high_risk_pct"), ("at risk", "high_risk_pct"), ("risk", "avg_risk"),
                ("median pay", "median_monthly_income"), ("median income", "median_monthly_income"), ("median salary", "median_monthly_income"),
                ("below", "below_pay_median_pct"), ("underpaid", "below_pay_median_pct"), ("internal pay", "below_pay_median_pct"), ("pay equity", "below_pay_median_pct"),
                ("income", "avg_monthly_income"), ("salary", "avg_monthly_income"), ("paid", "avg_monthly_income"), ("earn", "avg_monthly_income"), ("pay", "avg_monthly_income"), ("compensation", "avg_monthly_income"),
                ("work-life", "work_life_balance"), ("work life", "work_life_balance"), ("job satisf", "job_satisfied_pct"), ("satisf", "satisfaction_index"),
                ("engagement", "satisfaction_index"), ("engaged", "satisfaction_index"), ("happy", "satisfaction_index"), ("morale", "satisfaction_index"), ("training", "training_sessions"), ("learning", "training_sessions"), ("promot", "years_since_promotion"),
                ("tenure", "tenure_years"), ("overtime", "overtime_pct"), ("size", "headcount"), ("exit", "attrition_rate")]
VALUES = {"gender": {"women": "Female", "woman": "Female", "female": "Female", "men": "Male", "man": "Male", "male": "Male"},
          "marital_status": {"single": "Single", "married": "Married", "divorced": "Divorced"},
          "department": {"sales": "Sales", "r&d": "Research & Development", "research and development": "Research & Development", "research & development": "Research & Development", "hr": "Human Resources", "human resources": "Human Resources"},
          "overtime": {"on overtime": "Yes", "with overtime": "Yes", "working overtime": "Yes", "without overtime": "No", "no overtime": "No"},
          "job_role": {"sales representative": "Sales Representative", "sales rep": "Sales Representative", "laboratory technician": "Laboratory Technician",
                       "lab tech": "Laboratory Technician", "research scientist": "Research Scientist", "sales executive": "Sales Executive", "manager": "Manager",
                       "research director": "Research Director", "manufacturing director": "Manufacturing Director", "healthcare representative": "Healthcare Representative"}}


# Questions about method, governance, data provenance or setup are answered from the project documentation
# (search_docs, with citations) instead of being forced into a workforce metric. Added 4 Dec 2026.
DOC_QUESTION = (r"\b(how (was|were|is|are) (\w+\s+){0,4}(built|chosen|picked|defined|calculated|computed|checked|validated|tested|split|selected|trained|measured|handled|removed|excluded|evaluated|assessed|created|generated|collected|cleaned|prepared|labelled|labeled)"
                r"|how (do|can) (i|we|you)|how to|why (was|were|is there|are there|did you)|what happens (to|if|when)"
                r"|prohibit|allowed to|policy|governance|licen[cs]e|documentation|methodolog|lineage|provenance|pipeline|architecture"
                r"|install|set ?up|refresh|power bi|fabric|benchmark|jolts|\buci\b|where does the data|data source|which data)")


class RulePlanner:
    name = "rule-based planner (deterministic; not generative AI)"

    def plan(self, question: str) -> list[tuple[str, dict]]:
        q = question.lower()
        if any(w in q for w in ("training", "learning", "course")) and any(w in q for w in ("effective", "outcome", "pass", "assessment", "completion", "programme", "program", "working", "impact", "score")):
            by = "department" if "department" in q else ("overall" if "overall" in q else "programme")
            return [("training_demo", {"by": by})]
        if any(w in q for w in ("fair", "bias", "discriminat", "protected", "equal", "older", "younger", "unequal")):
            return [("fairness", {})]
        if any(w in q for w in ("driver", "drives", "important", "feature", "explain the model", "what predicts", "signals", "factor", "matter most", "explain")):
            return [("drivers", {})]
        if any(w in q for w in ("accura", "auc", "model perform", "how good is the model", "precision", "recall", "how well", "reliab", "trust", "predictions")):
            return [("model_performance", {})]
        if re.search(DOC_QUESTION, q):
            return [("search_docs", {"query": question})]
        if any(w in q for w in ("recommend", "what should", "action", "what can we do", "retain", "retention strategy", "prevent", "priorit", "next steps", "advice")):
            return [("recommendations", {})]
        metric = next((m for w, m in METRIC_WORDS if w in q), "attrition_rate")
        filters = {}
        for dim, vals in VALUES.items():
            for word, val in sorted(vals.items(), key=lambda x: -len(x[0])):
                if re.search(rf"\b{re.escape(word)}s?\b", q):
                    filters[dim] = val; break
        if "job_role" in filters and filters["job_role"] in ("Sales Representative", "Sales Executive") and filters.get("department") == "Sales":
            filters.pop("department")
        by = None
        m = re.search(r"\b(by|across|per|each|for each|compare|comparison|breakdown|which|highest|lowest|most|least)\b(.*)", q)
        if m:
            tail = m.group(2) or q
            by = next((d for w, d in DIM_WORDS if w in tail and d not in filters), None)
        if by is None and not filters and any(w in q for w in (" more", " less", " higher", " lower", " vs", " versus", "differ")):
            by = next((d for w, d in DIM_WORDS if w in q), None)
            if by is None:
                by = next((d for w, d in DIM_WORDS if w in q and d not in filters), None)
        if metric == "overtime_pct" and "overtime" in filters:
            metric = "attrition_rate"
        if by == "overtime" and metric == "overtime_pct":
            metric = "attrition_rate"
        if by == "tenure_band" and metric == "tenure_years":
            metric = "attrition_rate"
        if metric == "high_risk_pct" and by == "risk_band":
            metric = "headcount"
        return [("metric_by", {"metric": metric, "by": by, "filters": filters})]


# ---------------- composer + validation ----------------
CAVEAT = {"metric_by": "Association in one undated snapshot of fictional IBM data; not causal and not an annual rate.",
          "model_performance": "Retrospective classification evaluated on held-out data; not a validated forecast.",
          "drivers": "Drivers are associations the model relies on, not causes.",
          "fairness": "Protected attributes are excluded from the model and used only for this audit.",
          "training_demo": "SYNTHETIC demonstration data. Not evidence about real training outcomes.",
          "recommendations": "Recommendations are hypotheses to pilot with a comparison group.",
          "search_docs": "Extracted from project documentation with citations; check the cited source for full context."}


def _fmt(v) -> str:
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return "suppressed"
    if isinstance(v, float) and float(v).is_integer():
        v = int(v)
    return f"{v:,}" if isinstance(v, int) else str(v)


def compose(res: ToolResult) -> str:
    d = res.data
    if res.tool == "metric_by":
        label = METRICS[res.args["metric"]][1]
        scope = (" for " + ", ".join(f"{k.replace('_', ' ')} = {v}" for k, v in res.args["filters"].items())) if res.args["filters"] else ""
        if res.args["by"]:
            dd = d.dropna(subset=["value"])
            if dd.empty:
                return f"All groups{scope} are below the {MIN_GROUP}-employee disclosure threshold."
            top, bot = dd.iloc[0], dd.iloc[-1]
            lines = [f"{label} by {res.args['by'].replace('_', ' ')}{scope}: highest is {top.iloc[0]} ({_fmt(top.value)}, n = {_fmt(int(top.headcount))}); "
                     f"lowest is {bot.iloc[0]} ({_fmt(bot.value)}, n = {_fmt(int(bot.headcount))})."]
            lines += [f"- {r.iloc[0]}: {_fmt(r.value)} (n = {_fmt(int(r.headcount))})" for _, r in d.iterrows()]
            return "\n".join(lines)
        r = d.iloc[0]
        if pd.isna(r.value):
            return f"That group{scope} has fewer than {MIN_GROUP} employees, so the figure is suppressed."
        return f"{label}{scope}: {_fmt(r.value)} (n = {_fmt(int(r.headcount))})."
    if res.tool == "model_performance":
        r = d.iloc[0]
        return (f"The {r.model} model scored ROC-AUC {r.test_roc_auc} and PR-AUC {r.test_pr_auc} (baseline {r.baseline_pr_auc}) on {r.test_n} held-out employees "
                f"({r.test_leavers} leavers). At the {r.threshold} threshold, recall is {r.recall} and precision is {r.precision}.")
    if res.tool == "drivers":
        return "Top model drivers (permutation importance): " + "; ".join(f"{r.feature.replace('_', ' ')} {r.importance_mean}" for _, r in d.iterrows()) + "."
    if res.tool == "fairness":
        age = d[d.attribute == "age_band"]
        g = d[d.attribute == "gender"]
        return ("Recall by gender: " + ", ".join(f"{r.group} {r.recall_tpr}" for _, r in g.iterrows()) + ". Recall by age band: "
                + ", ".join(f"{r.group} {r.recall_tpr} (leavers {r.leavers})" for _, r in age.iterrows())
                + ". The model under-detects leavers aged 50+; scores must not decide who receives support.")
    if res.tool == "training_demo":
        if "programme_name" in d:
            return "[SYNTHETIC DEMO] Average learning gain by programme: " + "; ".join(
                f"{r.programme_name} {r.avg_learning_gain} pts, pass rate {r.pass_rate_pct}% ({r.effectiveness_rating})" for _, r in d.iterrows()) + "."
        if "department_name" in d:
            return "[SYNTHETIC DEMO] " + "; ".join(f"{r.department_name}: completion {r.completion_rate_pct}%, pass {r.pass_rate_pct}%, gain {r.avg_learning_gain} pts" for _, r in d.iterrows()) + "."
        r = d.iloc[0]
        return f"[SYNTHETIC DEMO] {r.enrolments} enrolments: completion {r.completion_rate_pct}%, pass rate {r.pass_rate_pct_of_completers}%, average gain {r.avg_learning_gain} pts."
    if res.tool == "recommendations":
        return "\n".join(f"- {r.title}: {r.text}" for _, r in d.iterrows())
    if res.tool == "search_docs":
        cites = "; ".join(f"[{i + 1}] {c}" for i, c in enumerate(d["citation"]))
        return f"{res.note}\n\nSources: {cites}" if cites else res.note
    return d.to_string(index=False)


def numbers_in(text: str) -> set[str]:
    return {n.replace(",", "") for n in re.findall(r"(?<![\w.])-?\d[\d,]*(?:\.\d+)?", text)}


def validate_numbers(text: str, results: list[ToolResult], extra: set[str] | None = None) -> list[str]:
    allowed = set(extra or set()) | {str(MIN_GROUP)}
    for r in results:
        allowed |= numbers_in(r.data.to_csv(index=False, sep="|")) | numbers_in(json.dumps(r.args)) | numbers_in(r.note)
        for v in r.data.select_dtypes("number").values.ravel():
            if pd.notna(v):
                allowed |= {str(v), str(int(v)) if float(v).is_integer() else str(v), f"{v:,.0f}".replace(",", "")}
    return sorted(n for n in numbers_in(text) - allowed if n.lstrip("-") not in allowed)


@dataclass
class Answer:
    question: str
    status: str  # answered | refused | error
    text: str
    planner: str
    evidence: list = field(default_factory=list)
    caveats: list = field(default_factory=list)
    unverified_numbers: list = field(default_factory=list)


class Assistant:
    def __init__(self, planner=None):
        self.planner = planner or RulePlanner()

    def ask(self, question: str) -> Answer:
        g = guard(question)
        if g:
            return Answer(question, "refused", g[1], self.planner.name, caveats=[f"refusal:{g[0]}"])
        try:
            if hasattr(self.planner, "answer"):
                return self.planner.answer(question)
            steps = self.planner.plan(question)
            results = [TOOLS[name](**args) for name, args in steps]
        except Exception as exc:  # noqa: BLE001
            return Answer(question, "error", f"I couldn't answer that safely ({exc}).", self.planner.name)
        text = "\n\n".join(compose(r) for r in results)
        bad = validate_numbers(text, results)
        if bad:
            return Answer(question, "error", "Answer withheld: it contained numbers not traceable to tool results.", self.planner.name, unverified_numbers=bad)
        return Answer(question, "answered", text, self.planner.name, [r.evidence() for r in results], [CAVEAT[r.tool] for r in results])


class LLMPlanner:
    """Optional: Claude tool-use planner. Used only when ANTHROPIC_API_KEY is set (never in tests or CI).
    The model sees tool schemas and aggregate tool outputs only; its final answer is validated for numbers."""
    name = "LLM planner (Anthropic Claude tool use)"
    SYSTEM = ("You are TalentIQ's workforce analytics assistant. Answer ONLY from tool results. Never invent numbers. "
              "State associations, never causes. Never discuss individual employees or recommend adverse employment actions. "
              "Label synthetic training data as synthetic. Keep answers under 150 words and cite which tool you used.")

    def __init__(self, client=None, model: str | None = None, max_steps: int = 4, governor=None):
        # Every model call passes through the same governance as talentiq.llm.LLMClient: call budget
        # (TALENTIQ_LLM_MAX_CALLS) and the employee-identifier guard. Unifies the two LLM code paths (architecture review).
        from .llm import LLMClient, LLMConfig
        self.governor = governor or LLMClient(LLMConfig(enabled=True, provider="anthropic"))
        if client is None:
            import anthropic  # optional dependency
            client = anthropic.Anthropic()
        self.client, self.model, self.max_steps = client, model or os.environ.get("TALENTIQ_LLM_MODEL", "claude-haiku-4-5"), max_steps

    def _governed_create(self, messages: list):
        self.governor._guard(self.SYSTEM, json.loads(json.dumps(messages, default=str)))
        self.governor.calls += 1
        return self.client.messages.create(model=self.model, max_tokens=800, system=self.SYSTEM, tools=TOOL_SCHEMAS, messages=messages)

    def answer(self, question: str) -> Answer:
        messages, results = [{"role": "user", "content": question}], []
        for _ in range(self.max_steps):
            try:
                resp = self._governed_create(messages)
            except Exception as exc:  # noqa: BLE001  budget exceeded, identifier guard, provider error
                return Answer(question, "error", f"LLM call blocked: {exc}", self.name)
            uses = [b for b in resp.content if getattr(b, "type", "") == "tool_use"]
            if not uses:
                text = "".join(getattr(b, "text", "") for b in resp.content).strip()
                bad = validate_numbers(text, results)
                if bad or not results:
                    return Answer(question, "error", "LLM answer withheld: " + ("untraceable numbers " + ", ".join(bad) if bad else "no tool was used"), self.name, unverified_numbers=bad)
                if guard(text):
                    return Answer(question, "error", "LLM answer withheld by output guardrail.", self.name)
                return Answer(question, "answered", text, self.name, [r.evidence() for r in results], [CAVEAT[r.tool] for r in results])
            messages.append({"role": "assistant", "content": resp.content})
            outs = []
            for u in uses:
                if u.name not in TOOLS:
                    outs.append({"type": "tool_result", "tool_use_id": u.id, "content": "tool not allowed", "is_error": True}); continue
                try:
                    r = TOOLS[u.name](**(u.input or {})); results.append(r)
                    outs.append({"type": "tool_result", "tool_use_id": u.id, "content": r.data.to_csv(index=False) + "\nNOTE: " + r.note})
                except Exception as exc:  # noqa: BLE001
                    outs.append({"type": "tool_result", "tool_use_id": u.id, "content": f"error: {exc}", "is_error": True})
            messages.append({"role": "user", "content": outs})
        return Answer(question, "error", "Stopped: too many tool steps.", self.name)


def default_assistant() -> Assistant:
    if os.environ.get("ANTHROPIC_API_KEY") and os.environ.get("TALENTIQ_USE_LLM") == "1":
        try:
            return Assistant(LLMPlanner())
        except Exception:  # noqa: BLE001
            pass
    return Assistant(RulePlanner())
