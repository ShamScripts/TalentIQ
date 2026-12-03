"""Generate the TalentIQ Power BI project (PBIP: TMDL semantic model + PBIR report) from the Gold CSVs.

Usage:  python 07_PowerBI/build_pbip.py "C:\\path\\to\\TalentIQ\\data\\gold\\"
The argument becomes the default of the DataFolder Power Query parameter (editable later in Power BI:
Transform data > Edit parameters). Open 07_PowerBI/TalentIQ/TalentIQ.pbip in Power BI Desktop and Refresh.
"""
from __future__ import annotations

import json
import shutil
import sys
import uuid
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "data/gold"
# Neutral default committed to the public repo; each user sets DataFolder to their own clone in Power BI Desktop.
PLACEHOLDER_FOLDER = "C:\\TalentIQ\\data\\gold\\"
OUT = ROOT / "07_PowerBI/TalentIQ"
NS = uuid.UUID("6f1c1a52-7d0e-4c55-9a43-2d6b1b7f0a11")  # deterministic lineage tags


def tag(*parts: str) -> str:
    return str(uuid.uuid5(NS, "/".join(parts)))


TABLES = ["dim_employee", "dim_department", "dim_job_role", "dim_job_level", "dim_tenure_band",
          "dim_work_pattern", "fact_workforce_snapshot", "fact_retention_risk",
          "demo_dim_training_programme", "demo_fact_training_enrolment"]
HIDDEN = {"employee_key", "department_key", "job_role_key", "job_level_key", "tenure_band_key", "work_pattern_key",
          "risk_band_order", "min_years", "max_years", "programme_key", "generator_seed", "cohort_seq"}
# Model column names that differ from the CSV header (Power BI names are case-insensitive: a column "headcount"
# would clash with the measure "Headcount").
COLUMN_NAME = {("fact_workforce_snapshot", "headcount"): "headcount_flag"}
SORT_BY = {("dim_tenure_band", "tenure_band"): "tenure_band_key", ("fact_retention_risk", "risk_band"): "risk_band_order"}
RELATIONSHIPS = [(f, k, d) for f in ["fact_workforce_snapshot", "fact_retention_risk"] for k, d in [
    ("employee_key", "dim_employee"), ("department_key", "dim_department"), ("job_role_key", "dim_job_role"),
    ("job_level_key", "dim_job_level"), ("tenure_band_key", "dim_tenure_band"), ("work_pattern_key", "dim_work_pattern")]] + [
    ("demo_fact_training_enrolment", "employee_key", "dim_employee"), ("demo_fact_training_enrolment", "department_key", "dim_department"),
    ("demo_fact_training_enrolment", "programme_key", "demo_dim_training_programme")]

F, R, TD = "fact_workforce_snapshot", "fact_retention_risk", "demo_fact_training_enrolment"
# (table, name, DAX, format, description) -- definitions identical to 04_SQL_Analytics/05_analytics.sql
MEASURES = [
    (F, "Headcount", f"COUNTROWS({F})", "#,0", "Employees in the snapshot"),
    (F, "Leavers", f"SUM({F}[attrition_flag])", "#,0", "Employees with Attrition = Yes"),
    (F, "Attrition Rate", "DIVIDE([Leavers], [Headcount])", "0.0%", "Snapshot proportion: leavers / headcount. NOT an annual turnover rate."),
    (F, "Retained", "[Headcount] - [Leavers]", "#,0", "Employees who stayed"),
    (F, "Avg Satisfaction Index", f"AVERAGE({F}[satisfaction_index])", "0.00", "Mean of job, environment and relationship satisfaction (1-4)"),
    (F, "Job Satisfied %", f"DIVIDE(CALCULATE(COUNTROWS({F}), {F}[job_satisfaction] >= 3), [Headcount])", "0.0%", "Share with job satisfaction 3 or 4"),
    (F, "Low Work-Life Balance %", f"DIVIDE(CALCULATE(COUNTROWS({F}), {F}[work_life_balance] = 1), [Headcount])", "0.0%", "Share rating work-life balance 1 (Bad)"),
    (F, "Avg Training Sessions", f"AVERAGE({F}[training_times_last_year])", "0.00", "Participation only; training effectiveness is not measurable (no outcome data)"),
    (F, "No Training %", f"DIVIDE(CALCULATE(COUNTROWS({F}), {F}[training_times_last_year] = 0), [Headcount])", "0.0%", "Share with zero training sessions last year"),
    (F, "Avg Monthly Income", f"AVERAGE({F}[monthly_income])", "#,0", "Dataset currency units"),
    (F, "Median Monthly Income", f"MEDIAN({F}[monthly_income])", "#,0", "Dataset currency units"),
    (F, "Below Internal Pay Median %", f"DIVIDE(CALCULATE(COUNTROWS({F}), {F}[internal_pay_ratio] < 0.85), [Headcount])", "0.0%", "Paid < 0.85 x median of same role and level (internal equity, not market)"),
    (F, "Avg Years Since Promotion", f"AVERAGE({F}[years_since_last_promotion])", "0.0", ""),
    (F, "Avg Tenure (Years)", f"AVERAGE({F}[years_at_company])", "0.0", ""),
    (F, "Overtime %", f"DIVIDE(CALCULATE(COUNTROWS({F}), dim_work_pattern[overtime] = \"Yes\"), [Headcount])", "0.0%", ""),
    (R, "Scored Employees", f"COUNTROWS({R})", "#,0", "Employees with an out-of-fold risk score"),
    (R, "High Risk Employees", f"CALCULATE(COUNTROWS({R}), {R}[risk_band] = \"High\")", "#,0", "Probability >= 0.30 (F1-optimal, validated on development data)"),
    (R, "High Risk %", "DIVIDE([High Risk Employees], [Scored Employees])", "0.0%", "Retention Risk KPI"),
    (R, "Watch List (Medium+High) %", f"DIVIDE(CALCULATE(COUNTROWS({R}), {R}[risk_band] IN {{\"Medium\", \"High\"}}), [Scored Employees])", "0.0%", "Probability >= 0.20 (F2 operating threshold)"),
    (R, "Avg Retention Risk", f"AVERAGE({R}[risk_probability])", "0.0%", "Mean out-of-fold predicted probability"),
    (TD, "SYN Enrolments", f"COUNTROWS({TD})", "#,0", "SYNTHETIC DEMO: training enrolments"),
    (TD, "SYN Completion Rate", f"AVERAGE({TD}[completed_flag])", "0.0%", "SYNTHETIC DEMO: completed / enrolled"),
    (TD, "SYN Pass Rate", f"AVERAGE({TD}[passed_flag])", "0.0%", "SYNTHETIC DEMO: post score >= 70 among completers"),
    (TD, "SYN Avg Learning Gain", f"AVERAGE({TD}[learning_gain])", "0.0", "SYNTHETIC DEMO: post minus pre score (points), completers"),
    (TD, "SYN Avg Pre Score", f"AVERAGE({TD}[pre_score])", "0.0", "SYNTHETIC DEMO"),
    (TD, "SYN Avg Post Score", f"AVERAGE({TD}[post_score])", "0.0", "SYNTHETIC DEMO"),
    (R, "Observed Attrition in Band", f"DIVIDE(SUM({R}[attrition_flag]), [Scored Employees])", "0.0%", "Back-test: observed attrition among scored employees"),
]
TYPE_MAP = {"int64": ("int64", "Int64.Type", "0"), "float64": ("double", "type number", "0.00"),
            "object": ("string", "type text", None), "str": ("string", "type text", None), "string": ("string", "type text", None)}


def col_type(s: pd.Series) -> tuple[str, str, str | None]:
    if pd.api.types.is_bool_dtype(s) or set(s.dropna().astype(str).unique()) <= {"True", "False"} and s.notna().any():
        return ("boolean", "type logical", None)
    if pd.api.types.is_integer_dtype(s):
        return TYPE_MAP["int64"]
    if pd.api.types.is_float_dtype(s):
        if s.dropna().apply(float.is_integer).all():
            return TYPE_MAP["int64"]
        return TYPE_MAP["float64"]
    return TYPE_MAP["str"]


def build_model(base: Path, data_folder: str) -> None:
    d = base / "TalentIQ.SemanticModel"
    (d / "definition/tables").mkdir(parents=True)
    (d / "definition.pbism").write_text(json.dumps({"version": "4.0", "settings": {}}, indent=2), encoding="utf-8")
    (d / "definition/database.tmdl").write_text("database\n\tcompatibilityLevel: 1567\n", encoding="utf-8")
    model = ["model Model", "\tculture: en-US", "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
             "\tsourceQueryCulture: en-US", "\tdataAccessOptions", "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", ""]
    model += [f"ref table {t}" for t in TABLES] + ["", "ref expression DataFolder", ""]
    (d / "definition/model.tmdl").write_text("\n".join(model), encoding="utf-8")
    folder = data_folder.replace('"', '""')
    (d / "definition/expressions.tmdl").write_text(
        f'expression DataFolder = "{folder}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
        f"\tlineageTag: {tag('expr', 'DataFolder')}\n\n\tannotation PBI_ResultType = Text\n", encoding="utf-8")
    for t in TABLES:
        df = pd.read_csv(GOLD / f"{t}.csv")
        lines = [f"table {t}", f"\tlineageTag: {tag(t)}", ""]
        for (mt, name, dax, fmt, desc) in MEASURES:
            if mt != t:
                continue
            if desc:
                lines.append(f"\t/// {desc}")
            lines += [f"\tmeasure '{name}' = {dax}", f"\t\tformatString: {fmt}", f"\t\tlineageTag: {tag(t, 'm', name)}", ""]
        transforms = []
        for c in df.columns:
            dt, mtype, fmt = col_type(df[c])
            transforms.append(f'{{"{c}", {mtype}}}')
            cname = COLUMN_NAME.get((t, c), c)
            lines += [f"\tcolumn {cname}", f"\t\tdataType: {dt}"]
            if fmt:
                lines.append(f"\t\tformatString: {fmt}")
            if c in HIDDEN or (t, c) in COLUMN_NAME:
                lines.append("\t\tisHidden")
            lines += [f"\t\tlineageTag: {tag(t, c)}", "\t\tsummarizeBy: none", f"\t\tsourceColumn: {c}"]
            if (t, c) in SORT_BY:
                lines.append(f"\t\tsortByColumn: {SORT_BY[(t, c)]}")
            lines += ["", "\t\tannotation SummarizationSetBy = Automatic", ""]
        m = [
            "let",
            f'    Source = Csv.Document(File.Contents(DataFolder & "{t}.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
            "    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),",
            f"    Typed = Table.TransformColumnTypes(Promoted, {{{', '.join(transforms)}}}, \"en-US\")",
            "in",
            "    Typed",
        ]
        lines += [f"\tpartition {t} = m", "\t\tmode: import", "\t\tsource ="] + [f"\t\t\t\t{x}" for x in m] + [""]
        (d / f"definition/tables/{t}.tmdl").write_text("\n".join(lines), encoding="utf-8")
    rel = []
    for f, k, dim in RELATIONSHIPS:
        rel += [f"relationship {tag('rel', f, k)}", f"\tfromColumn: {f}.{k}", f"\ttoColumn: {dim}.{k}", ""]
    (d / "definition/relationships.tmdl").write_text("\n".join(rel), encoding="utf-8")


# ---------------- Report (PBIR) ----------------
SCH = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
NAVY, TEAL, BLUE, ORANGE, INK, BG = "#1B2A41", "#1A9E8F", "#2E6DB4", "#D9822B", "#1B2A41", "#F5F7FA"


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def field(kind: str, table: str, prop: str) -> dict:
    return {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": prop}}


def proj(kind, table, prop, display=None):
    p = {"field": field(kind, table, prop), "queryRef": f"{table}.{prop}", "nativeQueryRef": prop}
    if display:
        p["displayName"] = display
    return p


def title_obj(text):
    return {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{text}'"), "fontColor": {"solid": {"color": lit(f"'{INK}'")}}}}]}


class Page:
    def __init__(self, pid, name):
        self.pid, self.name, self.visuals, self.z = pid, name, [], 0

    def add(self, vtype, x, y, w, h, roles=None, title=None, objects=None, sort=None, container=None):
        self.z += 1
        v = {"visualType": vtype, "drillFilterOtherVisuals": True}
        if roles:
            v["query"] = {"queryState": {r: {"projections": p} for r, p in roles.items()}}
            if sort:
                v["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": True}
        if objects:
            v["objects"] = objects
        vco = {}
        if title:
            vco.update(title_obj(title))
        if container:
            vco.update(container)
        if vco:
            v["visualContainerObjects"] = vco
        self.visuals.append({"$schema": f"{SCH}/visualContainer/2.0.0/schema.json", "name": f"{self.pid}_v{self.z:02d}",
                             "position": {"x": x, "y": y, "z": self.z * 1000, "width": w, "height": h, "tabOrder": self.z * 1000},
                             "visual": v})

    def text(self, x, y, w, h, runs, bg=None):
        paras = [{"textRuns": [{"value": t, "textStyle": s}]} for t, s in runs]
        cont = {"background": [{"properties": {"show": lit("true"), "color": {"solid": {"color": lit(f"'{bg}'")}}, "transparency": lit("0D")}}]} if bg else None
        self.add("textbox", x, y, w, h, objects={"general": [{"properties": {"paragraphs": paras}}]}, container=cont)

    def header(self, subtitle):
        self.text(0, 0, 1280, 64, [(f"TalentIQ  |  {self.name}", {"fontSize": "18pt", "fontWeight": "bold", "color": "#FFFFFF"}),
                                   (subtitle, {"fontSize": "10pt", "color": "#CFE3F0"})], bg=NAVY)

    def card(self, x, y, table, measure, label, w=200, h=96):
        self.add("card", x, y, w, h, {"Values": [proj("Measure", table, measure)]}, title=label,
                 objects={"labels": [{"properties": {"color": {"solid": {"color": lit(f"'{NAVY}'")}}, "fontSize": lit("22D")}}],
                          "categoryLabels": [{"properties": {"show": lit("false")}}]})

    def bar(self, x, y, w, h, cat_t, cat_c, meas_t, meas, title, vtype="clusteredBarChart", sort_desc=True, color=BLUE):
        sort = (field("Measure", meas_t, meas), "Descending") if sort_desc else (field("Column", cat_t, cat_c), "Ascending")
        self.add(vtype, x, y, w, h, {"Category": [proj("Column", cat_t, cat_c)], "Y": [proj("Measure", meas_t, meas)]}, title=title, sort=sort,
                 objects={"dataPoint": [{"properties": {"fill": {"solid": {"color": lit(f"'{color}'")}}}}],
                          "labels": [{"properties": {"show": lit("true")}}]})

    def slicer(self, x, y, w, h, table, col, title):
        self.add("slicer", x, y, w, h, {"Values": [proj("Column", table, col)]}, title=title,
                 objects={"data": [{"properties": {"mode": lit("'Dropdown'")}}]})

    def table(self, x, y, w, h, cols, title):
        self.add("tableEx", x, y, w, h, {"Values": [proj(k, t, c) for k, t, c in cols]}, title=title)

    def slicers(self):
        self.slicer(1060, 76, 210, 60, "dim_department", "department_name", "Department")
        self.slicer(1060, 142, 210, 60, "dim_job_level", "level_band", "Level band")
        self.slicer(1060, 208, 210, 60, "dim_work_pattern", "overtime", "Overtime")
        self.slicer(1060, 274, 210, 60, "dim_tenure_band", "tenure_band", "Tenure band")


def build_report(base: Path) -> None:
    d = base / "TalentIQ.Report"
    (d / "definition/pages").mkdir(parents=True)
    (d / "definition.pbir").write_text(json.dumps({"version": "4.0", "datasetReference": {"byPath": {"path": "../TalentIQ.SemanticModel"}}}, indent=2), encoding="utf-8")
    (d / "definition/version.json").write_text(json.dumps({"$schema": f"{SCH}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"}, indent=2), encoding="utf-8")
    res = d / "StaticResources/RegisteredResources"; res.mkdir(parents=True)
    shutil.copy(ROOT / "07_PowerBI/TalentIQ_Theme.json", res / "TalentIQ_Theme.json")
    (d / "definition/report.json").write_text(json.dumps({
        "$schema": f"{SCH}/report/1.0.0/schema.json", "layoutOptimization": "None",
        "themeCollection": {"customTheme": {"name": "TalentIQ_Theme.json", "reportVersionAtImport": "5.59", "type": "RegisteredResources"}},
        "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources",
                              "items": [{"name": "TalentIQ_Theme.json", "path": "TalentIQ_Theme.json", "type": "CustomTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True,
                     "useEnhancedTooltips": True}}, indent=2), encoding="utf-8")

    pages = []
    p = Page("p1_overview", "Executive Workforce Overview"); pages.append(p)
    p.header("Fictional IBM HR dataset, one undated snapshot (n = 1,470). Attrition rate = snapshot proportion, not annual turnover.")
    for i, (t, m, l) in enumerate([(F, "Headcount", "Headcount"), (F, "Leavers", "Leavers"), (F, "Attrition Rate", "Attrition rate (snapshot)"),
                                   (F, "Avg Satisfaction Index", "Satisfaction index (1-4)"), (R, "High Risk %", "Retention risk: high band %")]):
        p.card(10 + i * 208, 76, t, m, l)
    p.bar(10, 184, 520, 260, "dim_department", "department_name", F, "Attrition Rate", "Attrition rate by department")
    p.bar(540, 184, 510, 260, "dim_tenure_band", "tenure_band", F, "Attrition Rate", "Attrition rate by tenure band", vtype="clusteredColumnChart", sort_desc=False, color=TEAL)
    p.bar(10, 452, 520, 260, "dim_job_role", "job_role_name", F, "Headcount", "Headcount by job role")
    p.text(540, 452, 510, 260, [
        ("KPI definitions", {"fontSize": "12pt", "fontWeight": "bold", "color": INK}),
        ("Attrition rate = leavers / headcount in the snapshot (not annual).", {"fontSize": "9pt", "color": INK}),
        ("Satisfaction index = mean of job, environment and relationship satisfaction (1-4).", {"fontSize": "9pt", "color": INK}),
        ("Training effectiveness: NOT measurable (no training outcome data). Participation shown instead.", {"fontSize": "9pt", "color": INK}),
        ("Retention risk = share of employees in the High band (out-of-fold probability >= 0.30).", {"fontSize": "9pt", "color": INK}),
        ("Risk scores are retrospective classifications for aggregate planning; never for individual adverse decisions.", {"fontSize": "9pt", "fontWeight": "bold", "color": ORANGE}),
    ])
    p.slicers()

    p = Page("p2_attrition", "Attrition Intelligence"); pages.append(p)
    p.header("Where attrition is concentrated. All results are associations, not causes.")
    for i, (m, l) in enumerate([("Attrition Rate", "Attrition rate"), ("Leavers", "Leavers"), ("Overtime %", "Overtime share"), ("Avg Tenure (Years)", "Avg tenure (yrs)")]):
        p.card(10 + i * 260, 76, F, m, l, w=250)
    p.bar(10, 184, 520, 300, "dim_job_role", "job_role_name", F, "Attrition Rate", "Attrition rate by job role")
    p.bar(540, 184, 250, 300, "dim_work_pattern", "overtime", F, "Attrition Rate", "By overtime", vtype="clusteredColumnChart", color=ORANGE)
    p.bar(800, 184, 250, 300, "dim_work_pattern", "business_travel", F, "Attrition Rate", "By business travel", vtype="clusteredColumnChart", color=TEAL)
    p.bar(10, 492, 520, 220, "dim_job_level", "job_level", F, "Attrition Rate", "By job level", vtype="clusteredColumnChart", sort_desc=False)
    p.bar(540, 492, 510, 220, "dim_employee", "age_band", F, "Attrition Rate", "By age band (descriptive only; age is not a model input)", vtype="clusteredColumnChart", sort_desc=False, color=TEAL)
    p.slicers()

    p = Page("p3_comp", "Compensation & Career Growth"); pages.append(p)
    p.header("Internal pay position only: no external market benchmark exists, so salary competitiveness is not claimed.")
    for i, (m, l) in enumerate([("Median Monthly Income", "Median monthly income"), ("Below Internal Pay Median %", "Paid < 0.85 of role-level median"),
                                ("Avg Years Since Promotion", "Avg yrs since promotion"), ("Attrition Rate", "Attrition rate")]):
        p.card(10 + i * 260, 76, F, m, l, w=250)
    p.bar(10, 184, 520, 260, "dim_job_level", "job_level", F, "Median Monthly Income", "Median monthly income by job level", vtype="clusteredColumnChart", sort_desc=False)
    p.bar(540, 184, 510, 260, "dim_job_role", "job_role_name", F, "Avg Monthly Income", "Average monthly income by job role")
    p.table(10, 452, 1040, 260, [("Column", "dim_job_role", "job_role_name"), ("Measure", F, "Headcount"), ("Measure", F, "Attrition Rate"),
                                 ("Measure", F, "Median Monthly Income"), ("Measure", F, "Below Internal Pay Median %"), ("Measure", F, "Avg Years Since Promotion")],
            "Role scorecard: pay and progression")
    p.slicers()

    p = Page("p4_experience", "Employee Experience & Development"); pages.append(p)
    p.header("Survey scores and learning participation. Training effectiveness cannot be measured from this data.")
    for i, (m, l) in enumerate([("Avg Satisfaction Index", "Satisfaction index (1-4)"), ("Job Satisfied %", "Job satisfied (3-4)"),
                                ("Low Work-Life Balance %", "Work-life balance = 1"), ("Avg Training Sessions", "Avg training sessions"), ("No Training %", "No training last year")]):
        p.card(10 + i * 208, 76, F, m, l)
    p.bar(10, 184, 520, 260, "dim_department", "department_name", F, "Avg Satisfaction Index", "Satisfaction index by department")
    p.table(540, 184, 510, 260, [("Column", "dim_job_role", "job_role_name"), ("Measure", F, "Avg Satisfaction Index"), ("Measure", F, "Job Satisfied %"),
                                 ("Measure", F, "Avg Training Sessions"), ("Measure", F, "Attrition Rate")], "Experience by role")
    p.bar(10, 452, 1040, 260, "dim_tenure_band", "tenure_band", F, "Avg Training Sessions", "Training participation by tenure band (participation, not effectiveness)", vtype="clusteredColumnChart", sort_desc=False, color=TEAL)
    p.slicers()

    p = Page("p5_risk", "Predictive Retention Intelligence"); pages.append(p)
    p.header("Logistic regression, out-of-fold scores. Retrospective classification, not a validated forecast. Aggregate use only.")
    for i, (m, l) in enumerate([("Scored Employees", "Scored employees"), ("High Risk %", "High risk band %"), ("Watch List (Medium+High) %", "Watch list (>= 0.20)"),
                                ("Avg Retention Risk", "Avg predicted risk"), ("Observed Attrition in Band", "Observed attrition (back-test)")]):
        p.card(10 + i * 208, 76, R, m, l)
    p.bar(10, 184, 330, 260, "fact_retention_risk", "risk_band", R, "Scored Employees", "Employees by risk band", vtype="clusteredColumnChart", sort_desc=False)
    p.bar(350, 184, 330, 260, "fact_retention_risk", "risk_band", R, "Observed Attrition in Band", "Observed attrition by band (calibration check)", vtype="clusteredColumnChart", sort_desc=False, color=ORANGE)
    p.bar(690, 184, 360, 260, "dim_job_role", "job_role_name", R, "Avg Retention Risk", "Average predicted risk by job role", color=TEAL)
    p.table(10, 452, 640, 260, [("Column", "dim_department", "department_name"), ("Column", "dim_job_role", "job_role_name"), ("Measure", R, "Scored Employees"),
                                ("Measure", R, "High Risk Employees"), ("Measure", R, "High Risk %"), ("Measure", R, "Avg Retention Risk")], "Segment risk (aggregate)")
    p.text(660, 452, 390, 260, [
        ("Model card (summary)", {"fontSize": "12pt", "fontWeight": "bold", "color": INK}),
        ("Held-out test (n=294): ROC-AUC 0.804, PR-AUC 0.592 vs 0.160 baseline.", {"fontSize": "9pt", "color": INK}),
        ("Bands: High >= 0.30, Medium 0.20-0.30, Low < 0.20 (chosen on development data).", {"fontSize": "9pt", "color": INK}),
        ("Gender, age and marital status are excluded from model inputs and used only for fairness audit.", {"fontSize": "9pt", "color": INK}),
        ("Known gap: recall is lower for employees aged 50+ (small sample).", {"fontSize": "9pt", "color": INK}),
        ("Use for supportive, aggregate workforce planning. No automated termination, promotion denial or discipline.", {"fontSize": "9pt", "fontWeight": "bold", "color": ORANGE}),
    ])
    p.slicers()

    p = Page("p6_training_demo", "Training Effectiveness (Synthetic Demo)"); pages.append(p)
    p.header("SYNTHETIC DEMONSTRATION DATA. Not observed outcomes. Shows the KPI capability the IBM data cannot support. Not used by the model.")
    for i, (m, l) in enumerate([("SYN Enrolments", "Enrolments (synthetic)"), ("SYN Completion Rate", "Completion rate (synthetic)"),
                                ("SYN Pass Rate", "Pass rate, completers (synthetic)"), ("SYN Avg Learning Gain", "Avg learning gain, pts (synthetic)")]):
        p.card(10 + i * 260, 76, TD, m, l, w=250)
    p.bar(10, 184, 520, 300, "demo_dim_training_programme", "programme_name", TD, "SYN Avg Learning Gain", "Avg learning gain by programme (synthetic)", color=ORANGE)
    p.bar(540, 184, 510, 300, "demo_dim_training_programme", "programme_name", TD, "SYN Pass Rate", "Pass rate by programme (synthetic)", color=ORANGE)
    p.table(10, 492, 640, 220, [("Column", "demo_dim_training_programme", "programme_name"), ("Column", "demo_dim_training_programme", "scope"),
                                ("Measure", TD, "SYN Enrolments"), ("Measure", TD, "SYN Completion Rate"), ("Measure", TD, "SYN Avg Pre Score"),
                                ("Measure", TD, "SYN Avg Post Score"), ("Measure", TD, "SYN Pass Rate")], "Programme scorecard (synthetic)")
    p.text(660, 492, 390, 220, [
        ("About this page", {"fontSize": "12pt", "fontWeight": "bold", "color": ORANGE}),
        ("Enrolment counts per employee equal the real IBM TrainingTimesLastYear; everything else is generated.", {"fontSize": "9pt", "color": INK}),
        ("Effectiveness = Kirkpatrick level 2: pre/post assessment gain and pass rate (pass mark 70).", {"fontSize": "9pt", "color": INK}),
        ("Generated without attrition, pay, satisfaction or performance data, so it cannot explain attrition.", {"fontSize": "9pt", "color": INK}),
        ("Observed KPI status: training effectiveness is NOT measurable in the IBM data.", {"fontSize": "9pt", "fontWeight": "bold", "color": ORANGE}),
    ])
    p.slicer(1060, 76, 210, 60, "dim_department", "department_name", "Department")
    p.slicer(1060, 142, 210, 60, "demo_fact_training_enrolment", "completion_status", "Completion status")

    for pg in pages:
        pd_ = d / "definition/pages" / pg.pid
        (pd_ / "visuals").mkdir(parents=True)
        (pd_ / "page.json").write_text(json.dumps({"$schema": f"{SCH}/page/2.0.0/schema.json", "name": pg.pid, "displayName": pg.name,
                                                   "displayOption": "FitToPage", "height": 720, "width": 1280}, indent=2), encoding="utf-8")
        for v in pg.visuals:
            vd = pd_ / "visuals" / v["name"]; vd.mkdir()
            (vd / "visual.json").write_text(json.dumps(v, indent=2), encoding="utf-8")
    (d / "definition/pages/pages.json").write_text(json.dumps({"$schema": f"{SCH}/pagesMetadata/1.0.0/schema.json",
                                                               "pageOrder": [p.pid for p in pages], "activePageName": pages[0].pid}, indent=2), encoding="utf-8")


def main():
    data_folder = sys.argv[1] if len(sys.argv) > 1 else PLACEHOLDER_FOLDER
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "TalentIQ.pbip").write_text(json.dumps({"version": "1.0", "artifacts": [{"report": {"path": "TalentIQ.Report"}}],
                                                   "settings": {"enableAutoRecovery": True}}, indent=2), encoding="utf-8")
    (OUT / ".gitignore").write_text("**/.pbi/localSettings.json\n**/.pbi/cache.abf\n", encoding="utf-8")
    build_model(OUT, data_folder)
    build_report(OUT)
    n = sum(1 for _ in OUT.rglob("visual.json"))
    print(f"PBIP written to {OUT} | tables {len(TABLES)} | measures {len(MEASURES)} | relationships {len(RELATIONSHIPS)} | visuals {n} | DataFolder={data_folder}")


if __name__ == "__main__":
    main()
