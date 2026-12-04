"""TalentIQ UI: page functions, styling and filters (imported by app/TalentIQ.py).
Reads the Gold warehouse, SQL outputs and saved model artifacts. No hard-coded results. Aggregate views only."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import joblib  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from talentiq import __version__  # noqa: E402
from talentiq import data as D  # noqa: E402
from talentiq.assistant import MIN_GROUP, default_assistant  # noqa: E402
from talentiq.features import CAT, NUM  # noqa: E402

NAVY, BLUE, TEAL, ORANGE, INK, MUTED, GRID, TINT = "#14324F", "#2E6DB4", "#1A9E8F", "#D9822B", "#1B2A41", "#5B6B7F", "#E3E8EE", "#EEF3F8"
def hero(title: str, sub: str):
    st.markdown(f"<div class='tiq-hero'><h1>{title}</h1><p>{sub}</p></div>", unsafe_allow_html=True)


def kpi(col, value, label, sub=""):
    col.markdown(f"<div class='tiq-kpi'><div class='v'>{value}</div><div class='l'>{label}</div><div class='s'>{sub}</div></div>", unsafe_allow_html=True)


def note(text: str):
    st.markdown(f"<div class='tiq-note'>{text}</div>", unsafe_allow_html=True)


def style(fig, h=360, legend=False):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=40, b=10), plot_bgcolor="white", paper_bgcolor="white",
                      font=dict(family="Segoe UI, system-ui, sans-serif", color=INK, size=12), showlegend=legend,
                      title_font=dict(size=14), hoverlabel=dict(bgcolor="white"))
    fig.update_xaxes(gridcolor=GRID, zeroline=False); fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig


def bar(df, x, y, title, color=BLUE, horizontal=False, fmt=".1f", base=None, h=360):
    d = df.dropna(subset=[y])
    if base is not None:
        title = f"{title}  ·  dashed line = overall {base:.1f}"
    if horizontal:
        d = d.sort_values(y)
        fig = px.bar(d, x=y, y=x, orientation="h", title=title, text=d[y].map(lambda v: f"{v:{fmt}}"), custom_data=["headcount"] if "headcount" in d else None)
    else:
        fig = px.bar(d, x=x, y=y, title=title, text=d[y].map(lambda v: f"{v:{fmt}}"), custom_data=["headcount"] if "headcount" in d else None)
    fig.update_traces(marker_color=color, textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}<br>%{x}<br>n = %{customdata[0]}<extra></extra>" if horizontal else "%{x}<br>%{y}<br>n = %{customdata[0]}<extra></extra>")
    if base is not None:
        (fig.add_vline if horizontal else fig.add_hline)(base, line_dash="dash", line_color=MUTED)
    fig.update_layout(xaxis_title=None, yaxis_title=None)
    return style(fig, h)


def download(df: pd.DataFrame, name: str, label="Download this view (aggregate CSV)"):
    st.download_button(label, df.to_csv(index=False).encode("utf-8"), file_name=f"talentiq_{name}.csv", mime="text/csv", key=f"dl_{name}")


F: dict = {}
BASE = 0.0


def setup():
    """Inject CSS, render sidebar filters, set global filter state."""
    global F, BASE
    st.markdown(f"""<style>
    .block-container {{padding-top: 1.4rem; max-width: 1400px;}}
    h1, h2, h3 {{color: {INK}; font-family: 'Segoe UI', system-ui, sans-serif;}}
    .tiq-hero {{background: {NAVY}; color: white; padding: 18px 24px; border-radius: 10px; margin-bottom: 16px;}}
    .tiq-hero h1 {{color: white; margin: 0; font-size: 1.6rem;}} .tiq-hero p {{color: #CFE3F0; margin: 4px 0 0 0; font-size: .9rem;}}
    .tiq-kpi {{background: {TINT}; border-radius: 10px; padding: 14px 16px; min-height: 118px;}}
    .tiq-kpi .v {{font-size: 1.75rem; font-weight: 700; color: {NAVY};}} .tiq-kpi .l {{font-size: .82rem; color: {MUTED};}}
    .tiq-kpi .s {{font-size: .74rem; color: {MUTED};}}
    .tiq-note {{border-left: none; background: #FFF7E6; padding: 10px 14px; border-radius: 8px; font-size: .86rem; color: {INK};}}
    .tiq-syn {{background: {ORANGE}; color: white; padding: 8px 14px; border-radius: 8px; font-weight: 600; font-size: .9rem;}}
    </style>""", unsafe_allow_html=True)


    # ---------------- sidebar filters ----------------
    with st.sidebar:
        st.markdown(f"<h2 style='color:{NAVY};margin-bottom:0'>◆ TalentIQ</h2><div style='color:{MUTED};font-size:.8rem'>Workforce intelligence prototype v{__version__}</div>", unsafe_allow_html=True)
        st.markdown("---")
        st.caption("FILTERS (apply to analytics pages)")
        F = {d: st.multiselect(d.replace("_", " ").title(), D.distinct(d), key=f"f_{d}") for d in D.FILTER_DIMS}
        F = {k: v for k, v in F.items() if v}
        st.markdown("---")
        st.caption("Fictional IBM HR dataset (1,470 employees, one undated snapshot, ODbL). Aggregates only; groups under "
                   f"{MIN_GROUP} employees are suppressed.")



    BASE = float(D.summary().attrition_rate.iloc[0])


def scope_text():
    return "All employees" if not F else "Filtered: " + "; ".join(f"{k.replace('_', ' ')} = {', '.join(v)}" for k, v in F.items())


# ---------------- pages ----------------
def page_overview():
    hero("Executive Workforce Overview", "Understand where attrition concentrates, then support people. Snapshot data; associations, not causes.")
    s = D.summary(filters=F).iloc[0]
    if s.headcount < MIN_GROUP:
        st.warning("Selection too small to display."); return
    c = st.columns(5)
    kpi(c[0], f"{int(s.headcount):,}", "Headcount", scope_text())
    kpi(c[1], f"{s.attrition_rate:.1f}%", "Attrition rate (snapshot)", f"{int(s.leavers)} leavers; not annual turnover")
    kpi(c[2], f"{s.satisfaction_index:.2f} / 4", "Satisfaction index", f"{s.job_satisfied_pct:.1f}% job satisfied")
    kpi(c[3], f"{s.high_risk_pct:.1f}%", "Retention risk: High band", "out-of-fold probability ≥ 0.30")
    kpi(c[4], f"{s.training_sessions:.1f}", "Training sessions / employee", "participation, not effectiveness")
    st.write("")
    l, r = st.columns(2)
    dep = D.summary("department", F)
    l.plotly_chart(bar(dep, "department", "attrition_rate", "Attrition rate by department (%)", base=BASE), width="stretch")
    ten = D.summary("tenure_band", F)
    r.plotly_chart(bar(ten, "tenure_band", "attrition_rate", "Attrition rate by years at company (%)", TEAL, base=BASE), width="stretch")
    st.subheader("Key workforce insights")
    obs = [i for i in D.insights() if i["type"] == "observed"][:4]
    cols = st.columns(2)
    for k, i in enumerate(obs):
        with cols[k % 2].container(border=True):
            st.markdown(f"**{i['title']}**  \n{i['text']}")
    st.caption("Insights are AI-drafted from verified aggregate metrics (all employees); every number is machine-checked against the facts file.")
    download(pd.concat([dep.assign(view="department"), ten.assign(view="tenure_band")]), "overview")
    render_benchmark_panel()


def render_benchmark_panel():
    status = D.benchmark_status()
    if not status or status.get("status") == "awaiting_download":
        return
    with st.expander("External benchmarks (real data, context only; not joined to employees)", expanded=False):
        st.caption(status.get("comparability_caveat", "Context only; never joined to employee records or used in the model."))
        f = status.get("facts", {})
        if "us_quits_latest" in f:
            st.markdown(f"- U.S. total-nonfarm quits, sum of monthly rates, {f['us_quits_latest_year']}: **{f['us_quits_latest']}%** (BLS JOLTS; approximates the annual quits rate)")
        if "uci_long_absence_pct_hours" in f:
            st.markdown(f"- Share of absence hours from absences over 24 hours: **{f['uci_long_absence_pct_hours']}%** (UCI, one Brazilian company, 2007-2010)")
        for b in status.get("benchmarks", []):
            st.markdown(f"- Source: **{b.get('name', 'Benchmark')}**, {b.get('publisher', '')}; licence: {b.get('licence', 'n/a')}; {b.get('source', '')}")


def page_workforce():
    hero("Workforce Analytics", "Composition, tenure and segments of the current workforce.")
    l, r = st.columns(2)
    dep = D.summary("department", F); role = D.summary("job_role", F)
    l.plotly_chart(bar(dep, "department", "headcount", "Headcount by department", fmt=".0f"), width="stretch")
    r.plotly_chart(bar(role, "job_role", "headcount", "Headcount by job role", horizontal=True, fmt=".0f"), width="stretch")
    l, r = st.columns(2)
    lvl = D.summary("job_level", F); age = D.summary("age_band", F)
    l.plotly_chart(bar(lvl, "job_level", "headcount", "Headcount by job level", TEAL, fmt=".0f"), width="stretch")
    r.plotly_chart(bar(age, "age_band", "headcount", "Headcount by age band (descriptive)", TEAL, fmt=".0f"), width="stretch")
    st.subheader("Employee segments")
    dims = st.multiselect("Segment by", ["department", "level_band", "overtime", "tenure_band", "job_role", "business_travel"], default=["department", "level_band", "overtime"])
    if dims:
        seg = D.summary(dims, F)
        show = seg[dims + ["headcount", "attrition_rate", "satisfaction_index", "median_income", "overtime_pct", "high_risk_pct"]]
        st.dataframe(show, width="stretch", hide_index=True, column_config={
            "attrition_rate": st.column_config.ProgressColumn("Attrition %", min_value=0, max_value=100, format="%.1f"),
            "high_risk_pct": st.column_config.NumberColumn("High risk %", format="%.1f")})
        st.caption(f"Blank values: segment has fewer than {MIN_GROUP} employees (suppressed).")
        download(show, "segments")


def page_attrition():
    hero("Attrition Intelligence", "Where attrition concentrates. Every chart shows an association in one snapshot, not a cause.")
    dim = st.selectbox("Compare attrition by", ["job_role", "department", "job_level", "tenure_band", "overtime", "business_travel", "education_field", "age_band", "marital_status", "gender"],
                       format_func=lambda d: d.replace("_", " ").title())
    df = D.summary(dim, F)
    st.plotly_chart(bar(df, dim, "attrition_rate", f"Attrition rate by {dim.replace('_', ' ')} (%)", horizontal=dim in ("job_role", "education_field"), base=BASE, h=420), width="stretch")
    if dim in ("age_band", "marital_status", "gender"):
        note("Protected or sensitive characteristic: shown descriptively only. It is <b>not</b> a model input and must not be used for decisions.")
    st.subheader("Workload: overtime × tenure")
    hm = D.summary(["overtime", "tenure_band"], F)
    piv = hm.pivot(index="overtime", columns="tenure_band", values="attrition_rate").reindex(columns=[t for t in D.distinct("tenure_band") if t in hm.tenure_band.values])
    fig = go.Figure(go.Heatmap(z=piv.values, x=piv.columns, y=piv.index, colorscale=[[0, "#F3F7FB"], [1, NAVY]], text=piv.round(1).values,
                               texttemplate="%{text}", hovertemplate="Overtime %{y}, %{x}: %{z:.1f}%<extra></extra>", colorbar=dict(title="%")))
    fig.update_layout(title="Attrition rate (%) by overtime and tenure band")
    st.plotly_chart(style(fig, 300), width="stretch")
    trv = D.summary(["business_travel", "overtime"], F)
    fig = px.bar(trv.dropna(subset=["attrition_rate"]), x="business_travel", y="attrition_rate", color="overtime", barmode="group",
                 color_discrete_map={"Yes": ORANGE, "No": BLUE}, title="Attrition rate (%) by travel and overtime", text_auto=".1f")
    st.plotly_chart(style(fig, 340, legend=True), width="stretch")
    download(df, f"attrition_by_{dim}")


def page_comp():
    hero("Compensation & Career Growth", "Internal pay position and progression. No market benchmark exists, so competitiveness is not claimed.")
    s = D.summary(filters=F).iloc[0]
    c = st.columns(4)
    kpi(c[0], f"{s.median_income:,.0f}", "Median monthly income", "dataset currency units")
    kpi(c[1], f"{s.below_pay_median_pct:.1f}%", "Paid < 0.85 of role-level median", "internal equity view")
    kpi(c[2], f"{s.years_since_promotion:.1f}", "Avg years since promotion")
    kpi(c[3], f"{s.tenure_years:.1f}", "Avg tenure (years)")
    inc = D.income_distribution(F)
    if len(inc) >= MIN_GROUP:
        inc["status"] = inc.attrition_flag.map({1: "Left", 0: "Stayed"})
        fig = px.box(inc, x="job_level", y="monthly_income", color="status", color_discrete_map={"Left": ORANGE, "Stayed": BLUE}, points=False,
                     title="Monthly income by job level: leavers vs stayers")
        st.plotly_chart(style(fig, 380, legend=True), width="stretch")
    l, r = st.columns(2)
    role = D.summary("job_role", F)
    l.plotly_chart(bar(role, "job_role", "below_pay_median_pct", "Share paid < 0.85 of role-level median (%)", horizontal=True), width="stretch")
    r.plotly_chart(bar(role, "job_role", "years_since_promotion", "Avg years since last promotion", TEAL, horizontal=True), width="stretch")
    pay = D.sql_output("q07_internal_pay_position"); promo = D.sql_output("q08_promotion_stagnation")
    l, r = st.columns(2)
    l.dataframe(pay, hide_index=True, width="stretch"); r.dataframe(promo, hide_index=True, width="stretch")
    st.caption("Tables above are SQL outputs for all employees (q07, q08). Recent promotion overlaps with early tenure, so the promotion pattern is confounded.")
    download(role[["job_role", "headcount", "median_income", "below_pay_median_pct", "years_since_promotion", "attrition_rate"]], "compensation_by_role")


def page_experience():
    hero("Employee Experience & Learning", "Survey signals, work-life balance and training participation, plus a clearly labelled training-effectiveness demo.")
    s = D.summary(filters=F).iloc[0]
    c = st.columns(4)
    kpi(c[0], f"{s.satisfaction_index:.2f}", "Satisfaction index (1-4)")
    kpi(c[1], f"{s.job_satisfied_pct:.1f}%", "Job satisfied (3-4)")
    kpi(c[2], f"{s.work_life_balance:.2f}", "Work-life balance (1-4)")
    kpi(c[3], f"{s.training_sessions:.2f}", "Training sessions / employee", "participation")
    with D.con() as con:
        where, ps = D._where(F)
        rows = []
        for item in ["job_satisfaction", "environment_satisfaction", "relationship_satisfaction", "work_life_balance", "job_involvement"]:
            q = f"SELECT f.{item} AS score, COUNT(*) n, ROUND(AVG(f.attrition_flag)*100,1) rate {D.FROM} {where} GROUP BY 1 ORDER BY 1"
            d = con.execute(q, ps).df(); d["item"] = item.replace("_", " "); rows.append(d)
    ex = pd.concat(rows); ex.loc[ex.n < MIN_GROUP, "rate"] = None
    fig = px.line(ex, x="score", y="rate", color="item", markers=True, title="Attrition rate (%) by survey score (1 = lowest)",
                  color_discrete_sequence=[BLUE, TEAL, ORANGE, "#7A5BA6", MUTED])
    fig.update_xaxes(dtick=1)
    st.plotly_chart(style(fig, 360, legend=True), width="stretch")
    st.markdown("### Training effectiveness")
    note("<b>Observed data:</b> the IBM dataset records participation only. Training effectiveness is <b>not measurable</b> from observed data.")
    st.write("")
    st.markdown("<div class='tiq-syn'>SYNTHETIC DEMONSTRATION DATA: generated outcomes that show the KPI capability. Not observed evidence. Not used by the attrition model.</div>", unsafe_allow_html=True)
    ov = D.training_demo("overall").iloc[0]
    c = st.columns(4)
    kpi(c[0], f"{int(ov.enrolments):,}", "Enrolments (synthetic)")
    kpi(c[1], f"{ov.completion_rate_pct:.1f}%", "Completion rate (synthetic)")
    kpi(c[2], f"{ov.pass_rate_pct_of_completers:.1f}%", "Pass rate, completers (synthetic)")
    kpi(c[3], f"{ov.avg_learning_gain:.1f} pts", "Avg learning gain (synthetic)")
    pr = D.training_demo("programme")
    fig = px.bar(pr.sort_values("avg_learning_gain"), x="avg_learning_gain", y="programme_name", orientation="h", color="effectiveness_rating",
                 color_discrete_map={"Effective": TEAL, "Moderate": BLUE, "Review": ORANGE}, text_auto=".1f",
                 title="[SYNTHETIC] Average learning gain by programme (points)")
    st.plotly_chart(style(fig, 360, legend=True), width="stretch")
    st.dataframe(pr, hide_index=True, width="stretch")
    st.caption("Rating rule: Effective = gain ≥ 10 pts and pass rate ≥ 50%; Moderate = gain ≥ 6; else Review. Kirkpatrick level 2 (learning).")
    download(pr, "training_demo_synthetic")


@st.cache_resource
def model():
    return joblib.load(ROOT / "06_Machine_Learning/artifacts/attrition_model.joblib")


def page_risk():
    m = D.ml_metrics(); t = m["test"]["selected_threshold_F2"]
    hero("Predictive Retention Intelligence", "Out-of-fold retention risk from a logistic regression. Retrospective classification for aggregate, supportive planning; never for individual decisions.")
    c = st.columns(4)
    kpi(c[0], f"{t['roc_auc']:.3f}", "Held-out ROC-AUC", f"95% CI {m['test']['bootstrap_95ci']['roc_auc'][0]}-{m['test']['bootstrap_95ci']['roc_auc'][1]}")
    kpi(c[1], f"{t['pr_auc']:.3f}", "Held-out PR-AUC", f"baseline {m['test']['dummy_baseline']['pr_auc']:.3f}")
    kpi(c[2], f"{t['recall']:.0%}", f"Recall at {t['threshold']}", f"precision {t['precision']:.0%}")
    s = D.summary(filters=F).iloc[0]
    kpi(c[3], f"{s.high_risk_pct:.1f}%", "High band in selection", scope_text())
    rs = D.risk_scores(F)
    l, r = st.columns(2)
    rs["outcome"] = rs.attrition_flag.map({1: "Left", 0: "Stayed"})
    fig = px.histogram(rs, x="risk_probability", color="outcome", nbins=30, barmode="overlay", opacity=0.75,
                       color_discrete_map={"Left": ORANGE, "Stayed": BLUE}, title="Distribution of out-of-fold risk probability")
    for th, lab, pos in [(0.2, "Medium ≥ 0.20", "top left"), (0.3, "High ≥ 0.30", "top right")]:
        fig.add_vline(th, line_dash="dash", line_color=MUTED, annotation_text=lab, annotation_position=pos, annotation_font_color=MUTED)
    fig.update_layout(xaxis_title="Out-of-fold probability", yaxis_title="Employees")
    l.plotly_chart(style(fig, 360, legend=True), width="stretch")
    band = D.summary("risk_band", F)
    fig = px.bar(band, x="risk_band", y="attrition_rate", text_auto=".1f", title="Observed attrition by risk band (back-test, %)", custom_data=["headcount"])
    fig.update_traces(marker_color=ORANGE, hovertemplate="%{x}: %{y:.1f}%<br>n = %{customdata[0]}<extra></extra>")
    fig.update_layout(xaxis_title=None, yaxis_title="Observed attrition %")
    r.plotly_chart(style(fig, 360), width="stretch")
    st.subheader("Segment risk (aggregate)")
    seg = D.summary(["department", "job_role"], F)[["department", "job_role", "headcount", "high_risk_pct", "avg_risk_pct", "attrition_rate"]].sort_values("avg_risk_pct", ascending=False)
    st.dataframe(seg, hide_index=True, width="stretch")
    download(seg, "segment_risk")
    l, r = st.columns(2)
    imp = D.ml_csv("permutation_importance_test.csv").head(10).sort_values("importance_mean")
    fig = px.bar(imp, x="importance_mean", y="feature", orientation="h", error_x="importance_sd", title="What the model relies on (permutation importance, test set)")
    fig.update_traces(marker_color=BLUE)
    fig.update_layout(xaxis_title="Mean drop in PR-AUC", yaxis_title=None)
    l.plotly_chart(style(fig, 380), width="stretch")
    with r:
        st.markdown("**Evidence-linked retention actions**")
        for i in [i for i in D.insights() if i["type"] == "recommendation"]:
            st.markdown(f"- **{i['title']}**: {i['text']}")
    with st.expander("Explore the model with a hypothetical profile (not for real employees)"):
        note("This scores an <b>invented</b> profile to show how the model responds. It must never be used to score a real person.")
        base = D.gold_csv("fact_workforce_snapshot")
        a, b, c3 = st.columns(3)
        prof = {"department": a.selectbox("Department", D.distinct("department")), "job_role": b.selectbox("Job role", sorted(D.gold_csv("dim_job_role").job_role_name)),
                "job_level": c3.slider("Job level", 1, 5, 1), "overtime": a.radio("Overtime", ["Yes", "No"], horizontal=True),
                "business_travel": b.selectbox("Business travel", ["Non-Travel", "Travel Rarely", "Travel Frequently"]),
                "years_at_company": c3.slider("Years at company", 0, 40, 1), "job_satisfaction": a.slider("Job satisfaction", 1, 4, 3),
                "work_life_balance": b.slider("Work-life balance", 1, 4, 3), "monthly_income": c3.slider("Monthly income", 1000, 20000, 3000, 250)}
        med = pd.read_parquet(ROOT / "data/silver/employee_model_base.parquet")
        row = {c: med[c].median() if c in NUM else med[c].mode()[0] for c in NUM + CAT}
        row.update(prof)
        row["years_in_current_role"] = min(row["years_in_current_role"], prof["years_at_company"])
        row["years_since_last_promotion"] = min(row["years_since_last_promotion"], prof["years_at_company"])
        row["years_with_curr_manager"] = min(row["years_with_curr_manager"], prof["years_at_company"])
        row["total_working_years"] = max(row["total_working_years"], prof["years_at_company"])
        p = float(model().predict_proba(pd.DataFrame([row]))[:, 1][0])
        bandname = "High" if p >= 0.30 else "Medium" if p >= 0.20 else "Low"
        st.metric("Model probability for this hypothetical profile", f"{p:.0%}", bandname, delta_color="off")
        st.caption("Other inputs are held at workforce medians or modes. Retrospective classifier; not a forecast.")


def page_assistant():
    hero("AI Workforce Assistant", "Ask about workforce patterns. Answers come only from whitelisted, read-only aggregate tools, with evidence and numeric validation.")
    a = default_assistant()
    st.caption(f"Planner in use: **{a.planner.name}**. Set ANTHROPIC_API_KEY and TALENTIQ_USE_LLM=1 to enable the optional Claude tool-use planner (may incur API charges).")
    examples = ["Which department has the highest attrition?", "Attrition for employees on overtime in Sales", "How accurate is the model?",
                "Is the model fair across age groups?", "How effective are our training programmes?", "What should HR do next?",
                "Will a 10% raise reduce attrition?", "Is employee 1042 going to leave?"]
    cols = st.columns(4)
    for k, ex in enumerate(examples):
        if cols[k % 4].button(ex, key=f"ex{k}", width="stretch"):
            st.session_state["pending_q"] = ex
    if "chat" not in st.session_state:
        st.session_state.chat = []
    q = st.chat_input("Ask a workforce question (aggregates only)") or st.session_state.pop("pending_q", None)
    if q:
        st.session_state.chat.append(("user", q, None))
        st.session_state.chat.append(("assistant", q, a.ask(q)))
    for role, text, ans in st.session_state.chat:
        with st.chat_message(role):
            if role == "user":
                st.write(text)
            else:
                icon = {"answered": "✅", "refused": "⛔", "error": "⚠️"}[ans.status]
                st.markdown(f"{icon} **{ans.status.title()}**")
                st.markdown(ans.text)
                for cv in ans.caveats:
                    if not cv.startswith("refusal:"):
                        st.caption(cv)
                if ans.evidence:
                    with st.expander("Evidence"):
                        st.json(ans.evidence)


def page_governance():
    hero("Governance & Model Transparency", "Provenance, quality, performance, fairness, limitations and human oversight.")
    man = D.manifest(); m = D.ml_metrics()
    t1, t2, t3, t4 = st.tabs(["Data provenance & quality", "Model card & performance", "Fairness", "Responsible use"])
    with t1:
        st.markdown(f"""**Source:** IBM HR Analytics Employee Attrition & Performance (fictional data created by IBM data scientists)
**Obtained from:** {man['source_url']}
**Licence:** ODbL 1.0 / DbCL 1.0 · **Rows:** {man['source_rows']:,} · **SHA-256:** `{man['source_sha256']}` · **Ingested:** {man['ingested_at_utc']}""")
        dq = D.sql_output("dq_results")
        st.markdown(f"**Data quality:** {(dq.status == 'PASS').sum()} PASS, {(dq.status == 'FAIL').sum()} FAIL, {(dq.status == 'INFO').sum()} INFO")
        st.dataframe(dq, hide_index=True, width="stretch")
        td = D.sql_output("q17_training_demo_dq")
        st.markdown(f"**Synthetic training demo checks:** {(td.failed_records == 0).sum()} of {len(td)} pass")
    with t2:
        t = m["test"]["selected_threshold_F2"]
        st.markdown(f"""| | |
|---|---|
| Model | {m['selected_model']} (`{m['model_version']}`) |
| Training / test rows | {m['data']['dev_rows']} / {m['data']['test_rows']} (stratified, seed {m['seed']}) |
| Held-out ROC-AUC / PR-AUC | {t['roc_auc']:.3f} / {t['pr_auc']:.3f} (baseline PR-AUC {m['test']['dummy_baseline']['pr_auc']:.3f}) |
| Threshold (chosen on development data) | {t['threshold']} → recall {t['recall']:.2f}, precision {t['precision']:.2f} |
| Excluded inputs | gender, age, marital status (audit only); identifiers; undocumented rate fields |
| Type | Retrospective classification on one snapshot; not a validated forecast |""")
        st.dataframe(pd.DataFrame(m["cv_comparison"]).round(3), hide_index=True, width="stretch")
        st.image(str(ROOT / "06_Machine_Learning/figures/01_evaluation.png"))
    with t3:
        st.dataframe(D.ml_csv("fairness_audit_oof.csv").round(3), hide_index=True, width="stretch")
        st.image(str(ROOT / "06_Machine_Learning/figures/03_age_fairness.png"))
        note("Known gap: recall is lower for employees aged 50+ (23 leavers; wide interval). Older leavers look like stayers on tenure, level and pay. "
             "TalentIQ does not use age to close the gap; it discloses it and keeps scores out of individual decisions.")
    with t4:
        st.markdown("""- **Purpose:** help organisations understand and support employees, not simply predict who might leave.
- **Human oversight:** every action informed by TalentIQ is decided and reviewed by an HR professional.
- **Prohibited uses:** termination, promotion denial, pay decisions, discipline, surveillance, scoring real employees without fresh legal, privacy and fairness review.
- **AI assistance:** insights and assistant answers come only from aggregate, verified metrics; causal, individual and market questions are refused.
- **Synthetic data:** the training-effectiveness module is synthetic and labelled everywhere; it is never used by the model.
- **Data:** fictional public data only; no employer data.""")


