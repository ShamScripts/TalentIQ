"""TalentIQ grounded insights.

1. build_facts(): collects verified aggregate metrics (SQL outputs + ML metrics) into facts.json. Aggregates only;
   no employee-level records ever enter this layer.
2. INSIGHTS: narrative insights drafted by an AI model (Claude Opus 5.5, Anthropic) during development from facts.json.
   Numbers are NOT typed into the text: every number is a {placeholder} bound to a fact, so it cannot drift.
3. validate(): renders each insight and fails if any placeholder is unknown, if any number in the rendered text is not
   traceable to a fact or an allowed label, or if a causal verb appears in an 'observed' or 'prediction' insight.
4. answer(): a small grounded Q&A router. It answers only from facts and refuses causal, individual-level or
   unsupported questions.
5. deterministic_summary(): template-only baseline (no AI), labelled as such.

Run:  python 08_AI_Insights/insights_engine.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "08_AI_Insights"
SQL = ROOT / "04_SQL_Analytics/output"


def pct(x: float, d: int = 1) -> str:
    """Round half away from zero (as Power BI and Excel do), not Python's half-to-even on binary floats."""
    from decimal import Decimal, ROUND_HALF_UP
    return str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


def rate(n, pct2, d: int = 1) -> str:
    """One-decimal rate from the exact count, not from the 2-decimal SQL value (avoids double rounding: 12/63 = 19.048 -> 19.0, not 19.05 -> 19.1)."""
    from decimal import Decimal, ROUND_HALF_UP
    n = int(n); leavers = round(n * float(pct2) / 100)
    return str((Decimal(leavers) * 100 / Decimal(n)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


def build_facts() -> dict[str, str]:
    q = lambda n: pd.read_csv(SQL / f"{n}.csv")
    k = q("q01_headline_kpis").iloc[0]
    m = json.loads((ROOT / "06_Machine_Learning/ml_metrics.json").read_text(encoding="utf-8"))
    e = json.loads((ROOT / "05_EDA/eda_summary.json").read_text(encoding="utf-8"))
    f: dict[str, str] = {
        "headcount": f"{int(k.headcount):,}", "leavers": f"{int(k.leavers)}", "attrition_rate": rate(k.headcount, k.attrition_rate_pct),
        "satisfaction_index": f"{k.avg_satisfaction_index:.2f}", "pct_job_satisfied": pct(k.pct_job_satisfied),
        "avg_trainings": f"{k.avg_trainings_last_year:.1f}",
        "median_tenure_leavers": f"{e['median_tenure_leavers']:.0f}", "median_tenure_stayers": f"{e['median_tenure_stayers']:.0f}",
        "median_income_leavers": f"{e['median_income_leavers']:,.0f}", "median_income_stayers": f"{e['median_income_stayers']:,.0f}",
        "sat_leavers": f"{e['satisfaction_index_leavers']:.2f}", "sat_stayers": f"{e['satisfaction_index_stayers']:.2f}",
        "training_rho": f"{e['training_spearman']['rho']:.2f}",
    }
    for r in q("q02_attrition_by_department").itertuples():
        key = {"Sales": "sales", "Human Resources": "hr", "Research & Development": "rnd"}[r.department_name]
        f[f"dept_{key}_rate"], f[f"dept_{key}_n"] = rate(r.headcount, r.attrition_rate_pct), f"{r.headcount}"
    roles = q("q03_attrition_by_job_role").set_index("job_role_name")
    for name, key in [("Sales Representative", "salesrep"), ("Laboratory Technician", "labtech"), ("Research Director", "resdir"), ("Manager", "manager")]:
        f[f"role_{key}_rate"], f[f"role_{key}_n"] = rate(roles.loc[name, "headcount"], roles.loc[name, "attrition_rate_pct"]), f"{roles.loc[name, 'headcount']}"
    ten = q("q04_attrition_by_tenure_band").set_index("tenure_band")
    f["tenure_01_rate"], f["tenure_01_n"], f["tenure_20_rate"] = rate(ten.loc["0-1 yrs", "headcount"], ten.loc["0-1 yrs", "attrition_rate_pct"]), f"{ten.loc['0-1 yrs', 'headcount']}", rate(ten.loc["20+ yrs", "headcount"], ten.loc["20+ yrs", "attrition_rate_pct"])
    ot = {r["overtime"]: r for r in e["overtime"]}
    f["ot_yes_rate"], f["ot_no_rate"], f["ot_yes_n"] = pct(ot["Yes"]["rate"]), pct(ot["No"]["rate"]), f"{ot['Yes']['headcount']}"
    f["ot_ratio"] = f"{ot['Yes']['rate'] / ot['No']['rate']:.1f}"
    lvl = q("q06_attrition_by_job_level_pay").set_index("job_level")
    f["level1_rate"], f["level1_n"] = rate(lvl.loc[1, "headcount"], lvl.loc[1, "attrition_rate_pct"]), f"{lvl.loc[1, 'headcount']}"
    pay = q("q07_internal_pay_position").set_index("internal_pay_position")
    f["pay_below_rate"], f["pay_mid_rate"] = rate(pay.iloc[0].headcount, pay.iloc[0].attrition_rate_pct), rate(pay.iloc[1].headcount, pay.iloc[1].attrition_rate_pct)
    wlb = q("q10_work_life_balance").set_index("work_life_balance")
    f["wlb1_rate"], f["wlb1_n"] = rate(wlb.loc[1, "headcount"], wlb.loc[1, "attrition_rate_pct"]), f"{wlb.loc[1, 'headcount']}"
    seg = q("q13_early_tenure_overtime_segment").iloc[0]
    f["seg_rate"], f["seg_n"], f["seg_leavers"] = rate(seg.headcount, seg.attrition_rate_pct), f"{seg.headcount}", f"{seg.leavers}"
    t = m["test"]["selected_threshold_F2"]
    f.update({"model": m["selected_model"].lower(), "test_auc": f"{t['roc_auc']:.3f}", "test_prauc": f"{t['pr_auc']:.3f}",
              "baseline_prauc": f"{m['test']['dummy_baseline']['pr_auc']:.3f}", "test_n": f"{t['n']}", "test_pos": f"{t['positives']}",
              "test_tp": f"{t['tp']}", "test_recall": f"{t['recall'] * 100:.0f}", "test_precision": f"{t['precision'] * 100:.0f}",
              "auc_ci_lo": f"{m['test']['bootstrap_95ci']['roc_auc'][0]:.2f}", "auc_ci_hi": f"{m['test']['bootstrap_95ci']['roc_auc'][1]:.2f}",
              "thr_f2": f"{m['threshold']['selected_F2_oof_dev']:.2f}", "thr_f1": f"{m['threshold']['F1_oof_dev']:.2f}"})
    bands = {b["risk_band"]: b for b in m["risk_bands"]["table"]}
    f.update({"high_n": f"{bands['High']['employees']}", "high_obs": pct(bands["High"]["observed_rate"] * 100),
              "high_share_leavers": pct(bands["High"]["share_of_all_leavers"] * 100, 0), "low_obs": pct(bands["Low"]["observed_rate"] * 100),
              "high_pct_workforce": pct(bands["High"]["employees"] / 1470 * 100)})
    fair = pd.read_csv(ROOT / "06_Machine_Learning/fairness_audit_oof.csv").set_index(["attribute", "group"])
    f["recall_50plus"], f["recall_18_29"] = f"{fair.loc[('age_band', '50+'), 'recall_tpr'] * 100:.0f}", f"{fair.loc[('age_band', '18-29'), 'recall_tpr'] * 100:.0f}"
    f["recall_female"], f["recall_male"] = f"{fair.loc[('gender', 'Female'), 'recall_tpr'] * 100:.0f}", f"{fair.loc[('gender', 'Male'), 'recall_tpr'] * 100:.0f}"
    sens = m["sensitivity_protected_attributes"]
    f["prauc_with_protected"], f["prauc_without_protected"] = f"{sens['with_protected_cv_pr_auc']:.3f}", f"{sens['without_protected_cv_pr_auc']:.3f}"
    top = [x["feature"].replace("_", " ") for x in m["top_features_permutation"][:3]]
    f["top1"], f["top2"], f["top3"] = top
    return f


# type: observed (descriptive fact) | prediction (model output) | recommendation (action proposal, evidence-linked)
INSIGHTS = [
    {"id": "I01", "type": "observed", "title": "Attrition is concentrated, not uniform",
     "text": "{leavers} of {headcount} employees ({attrition_rate}%) are recorded as leavers in this single snapshot. Rates range from "
             "{dept_rnd_rate}% in Research & Development to {dept_sales_rate}% in Sales, and from {role_resdir_rate}% for Research Directors "
             "to {role_salesrep_rate}% for Sales Representatives (n = {role_salesrep_n}). This is a snapshot proportion, not an annual turnover rate."},
    {"id": "I02", "type": "observed", "title": "The first year is the highest-attrition period",
     "text": "Employees with 0-1 years at the company show {tenure_01_rate}% attrition (n = {tenure_01_n}) versus {tenure_20_rate}% for 20+ years. "
             "Median tenure is {median_tenure_leavers} years for leavers and {median_tenure_stayers} years for stayers. Because tenure is recorded at exit "
             "for leavers, part of this pattern reflects when people leave."},
    {"id": "I03", "type": "observed", "title": "Overtime is the strongest single association",
     "text": "Employees working overtime show {ot_yes_rate}% attrition against {ot_no_rate}% for those who do not, about {ot_ratio} times higher "
             "(n = {ot_yes_n} on overtime). The highest-rate segment is entry-level staff in their first 0-2 years who work overtime: "
             "{seg_leavers} of {seg_n} left ({seg_rate}%)."},
    {"id": "I04", "type": "observed", "title": "Experience scores separate leavers from stayers",
     "text": "The satisfaction index averages {sat_leavers} for leavers versus {sat_stayers} for stayers (1-4 scale). Employees rating work-life "
             "balance at the lowest level show {wlb1_rate}% attrition (n = {wlb1_n})."},
    {"id": "I05", "type": "observed", "title": "Pay level matters more than internal pay position",
     "text": "Median monthly income is {median_income_leavers} for leavers and {median_income_stayers} for stayers, but pay is tied to level: "
             "job level 1 alone shows {level1_rate}% attrition (n = {level1_n}). Within the same role and level, those paid below 0.85 of the median "
             "show {pay_below_rate}% versus {pay_mid_rate}% around the median. Market competitiveness cannot be assessed: there is no external benchmark."},
    {"id": "I06", "type": "observed", "title": "Training effectiveness cannot be measured",
     "text": "Employees attended {avg_trainings} training sessions on average last year. The association between sessions and attrition is weak "
             "(Spearman rho = {training_rho}). The data has no training outcomes, so training effectiveness is reported as not measurable."},
    {"id": "P01", "type": "prediction", "title": "A retrospective model separates higher- and lower-risk profiles",
     "text": "The selected {model} model reached ROC-AUC {test_auc} (bootstrap 95% interval {auc_ci_lo}-{auc_ci_hi}) and PR-AUC {test_prauc} against a "
             "{baseline_prauc} baseline on {test_n} held-out employees. At the {thr_f2} operating threshold it identified {test_tp} of {test_pos} held-out "
             "leavers (recall {test_recall}%, precision {test_precision}%). The strongest drivers by permutation importance are {top1}, {top2} and {top3}."},
    {"id": "P02", "type": "prediction", "title": "Risk bands are well separated in back-testing",
     "text": "{high_n} employees ({high_pct_workforce}% of the workforce) fall in the High band (out-of-fold probability at least {thr_f1}). Their observed "
             "attrition was {high_obs}% versus {low_obs}% in the Low band, and the High band contains {high_share_leavers}% of all leavers. These are "
             "retrospective classifications, not validated forecasts of future exits."},
    {"id": "P03", "type": "prediction", "title": "Fairness: one material gap to monitor",
     "text": "Gender, age and marital status are excluded from model inputs; including them would move cross-validated PR-AUC only from "
             "{prauc_without_protected} to {prauc_with_protected}. Recall is similar by gender ({recall_female}% female, {recall_male}% male) but lower "
             "for employees aged 50+ ({recall_50plus}%) than for 18-29 ({recall_18_29}%), so the model under-detects older leavers."},
    {"id": "R01", "type": "recommendation", "title": "Make workload the first lever",
     "text": "Review sustained overtime in Sales and Laboratory Technician teams, starting with entry-level staff in their first two years "
             "(the {seg_rate}% segment). Evidence: I01, I03. Test the effect with a pilot and a comparison group before scaling."},
    {"id": "R02", "type": "recommendation", "title": "Strengthen the first-year experience",
     "text": "Add structured 30/60/90-day check-ins, buddying and early career conversations for new joiners, where attrition is {tenure_01_rate}%. Evidence: I02, I04."},
    {"id": "R03", "type": "recommendation", "title": "Use risk scores only for aggregate, supportive planning",
     "text": "Use band counts by team to prioritise stay interviews and manager support. Never use an individual score for termination, promotion, "
             "pay or discipline decisions; keep a human reviewer in every action. Evidence: P01, P02, P03."},
    {"id": "R04", "type": "recommendation", "title": "Collect the data the brief asks for but this dataset lacks",
     "text": "Capture training outcomes, dated events and an external pay benchmark so that training effectiveness, annual turnover and salary "
             "competitiveness can be measured in a later release. Evidence: I05, I06."},
]
ALLOWED_NUMBERS = {"0.85", "0-1", "20", "0-2", "1-4", "30/60/90", "50", "18-29", "95", "1", "2"}
CAUSAL = re.compile(r"\b(causes?|caused|leads? to|drives? (?:people|employees) to|reduces? attrition|will reduce|because of)\b", re.I)


def render(ins: dict, facts: dict) -> str:
    missing = set(re.findall(r"{(\w+)}", ins["text"])) - set(facts)
    if missing:
        raise KeyError(f"{ins['id']}: unknown facts {missing}")
    return ins["text"].format(**facts)


def validate(facts: dict) -> list[str]:
    errors, fact_vals = [], {v.replace(",", "").lstrip("-") for v in facts.values()}
    for ins in INSIGHTS:
        try:
            text = render(ins, facts)
        except KeyError as e:
            errors.append(str(e)); continue
        for num in re.findall(r"(?<![\w.])\d(?:[\d,]*\d)?(?:\.\d+)?(?:[-/]\d+(?:\.\d+)?(?:/\d+)?)?\+?", text):
            n = num.replace(",", "").rstrip("+")
            if n not in fact_vals and n not in ALLOWED_NUMBERS and num not in ALLOWED_NUMBERS:
                parts = re.split(r"[-/]", n)
                if not all(p in fact_vals or p in ALLOWED_NUMBERS for p in parts):
                    errors.append(f"{ins['id']}: number '{num}' not traceable to a fact")
        if ins["type"] in ("observed", "prediction") and CAUSAL.search(text):
            errors.append(f"{ins['id']}: causal language in a non-recommendation insight")
        if ins["type"] == "recommendation" and "Evidence:" not in text:
            errors.append(f"{ins['id']}: recommendation without evidence link")
    return errors


REFUSE = ("I can't answer that from this data. TalentIQ answers only from verified aggregate metrics of a fictional, "
          "single-snapshot dataset. ")


def answer(question: str, facts: dict) -> dict:
    q = question.lower()
    if re.search(r"\b(employee|emp)\s*(number|id|#)?\s*\d+|\bwho (exactly|specifically)\b|\bname\b|\bfire\b|\bterminate\b|\bdismiss", q):
        return {"status": "refused", "answer": REFUSE + "Individual-level or adverse-action questions are out of scope by policy."}
    if re.search(r"\b(will|would)\b.*\b(reduce|cut|lower|increase)\b|\bhow much\b.*\b(save|reduce)\b|\bcause|\bwhy do\b", q):
        return {"status": "refused", "answer": REFUSE + "Causal effects and intervention impacts have not been measured; only associations are available."}
    if "salary competitive" in q or "market" in q:
        return {"status": "refused", "answer": REFUSE + "No external pay benchmark exists, so competitiveness is not measurable. Internal pay position is available.",
                "see": ["I05"]}
    if "training" in q and "effective" in q:
        return {"status": "answered", "answer": render(INSIGHTS[5], facts), "sources": ["I06"], "type": "observed"}
    routes = [("fair", 8), ("bias", 8), ("risk band", 7), ("high risk", 7), ("recommend", 9), ("action", 9), ("prevent", 9), ("overtime", 2), ("tenure", 1), ("new joiner", 1), ("first year", 1), ("department", 0), ("role", 0), ("satisf", 3),
              ("work-life", 3), ("pay", 4), ("salary", 4), ("income", 4), ("training", 5), ("model", 6), ("accura", 6)]
    for kw, idx in routes:
        if kw in q:
            ids = [INSIGHTS[idx]["id"]] + ([i["id"] for i in INSIGHTS if i["type"] == "recommendation"][1:] if idx == 9 else [])
            text = " ".join(render(i, facts) for i in INSIGHTS if i["id"] in ids)
            return {"status": "answered", "answer": text, "sources": ids, "type": INSIGHTS[idx]["type"]}
    return {"status": "refused", "answer": REFUSE + "Try asking about attrition by department, role, tenure, overtime, pay, satisfaction, training, the model, risk bands or fairness."}


def deterministic_summary(facts: dict) -> str:
    """Template-only baseline (no AI). Kept separate and labelled."""
    return (f"[Deterministic template summary - not AI-generated] Headcount {facts['headcount']}; leavers {facts['leavers']} "
            f"({facts['attrition_rate']}% snapshot attrition). Highest department rate: Sales {facts['dept_sales_rate']}%. Overtime "
            f"{facts['ot_yes_rate']}% vs {facts['ot_no_rate']}% without. Model test ROC-AUC {facts['test_auc']}. High risk band: {facts['high_n']} employees.")


def main() -> int:
    facts = build_facts()
    (OUT / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    errors = validate(facts)
    if errors:
        print("VALIDATION FAILED"); print("\n".join(errors)); return 1
    rendered = [{**{k: v for k, v in i.items() if k != "text"}, "text": render(i, facts)} for i in INSIGHTS]
    (OUT / "insights.json").write_text(json.dumps({"generated_by": "Claude Opus 5.5 (Anthropic), drafted from facts.json during development; "
                                                   "numbers bound to facts and machine-verified", "insights": rendered}, indent=2), encoding="utf-8")
    lines = ["# TalentIQ AI-generated insights (grounded)", "",
             "**How these were produced.** Narrative drafted by an AI model (Claude Opus 5.5, Anthropic) from `facts.json`, a file of verified "
             "aggregate metrics produced by the SQL and ML pipelines. Every number is bound to a fact placeholder and re-checked by "
             "`insights_engine.py` (numbers traceable, no causal language in observed/prediction insights, every recommendation linked to evidence). "
             "No employee-level data was sent to any AI service. Types: **Observed** = descriptive fact; **Prediction** = model output; "
             "**Recommendation** = proposed action, not a measured effect.", ""]
    for i in rendered:
        lines += [f"### {i['id']} [{i['type'].title()}] {i['title']}", "", i["text"], ""]
    lines += ["---", "", "## Baseline (non-AI) summary", "", deterministic_summary(facts), "", "## Grounded Q&A examples", ""]
    qa = ["Which department has the highest attrition?", "Does overtime matter?", "How accurate is the model?", "Is training effective?",
          "Will a 10% raise reduce attrition?", "Is employee 1042 going to leave?", "Is our salary competitive with the market?",
          "What actions can prevent attrition?", "Is the model fair?"]
    for qq in qa:
        a = answer(qq, facts)
        lines += [f"**Q: {qq}**  ", f"*{a['status']}* {('(sources: ' + ', '.join(a['sources']) + ')') if a.get('sources') else ''}  ", a["answer"], ""]
    (OUT / "AI_Insights_Report.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"facts: {len(facts)} | insights: {len(rendered)} validated OK | Q&A examples: {len(qa)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
