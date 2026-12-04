// TalentIQ final presentation (20 slides). Data from deck_data.json (generated from executed evidence).
// Run from repo root: node 11_Presentation/build/build_deck.js
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
// Vendored (Apache-2.0) so the deck builds from this repo alone; see vendor/README.md.
const { applyTheme } = require(path.join(__dirname, "vendor", "apply_theme.js"));
const D = JSON.parse(fs.readFileSync("11_Presentation/build/deck_data.json"));
const F = D.facts;
const OUT = "11_Presentation/TalentIQ_Final_Presentation.pptx";
const TEAM = JSON.parse(fs.readFileSync("00_Project_Management/team.json"));
const PRESENTERS = JSON.parse(fs.readFileSync("11_Presentation/build/presenters.json"));
const NAMES = TEAM.members.map(m => m.name);
const PERSPECTIVES = TEAM.members.map(m => m.name + ": " + (m.background_confirmed ? m.background : "perspective to be confirmed")).join(". ") + ".";
const PBI_DIR = "07_PowerBI/exports";
const PBI_PAGES = fs.existsSync(PBI_DIR) ? fs.readdirSync(PBI_DIR).filter(f => /^page-\d+\.png$/.test(f)).sort() : [];
const FABRIC_OK = fs.existsSync("fabric/FABRIC_RUN_LOG.md") && /Status:\s*verified/i.test(fs.readFileSync("fabric/FABRIC_RUN_LOG.md", "utf8"));
const PBI_OK = PBI_PAGES.length > 0 && fs.existsSync("07_PowerBI/verification.json") && JSON.parse(fs.readFileSync("07_PowerBI/verification.json")).status === "verified";

const THEME = { name: "TalentIQ", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1B2A41", lt1: "FFFFFF", dk2: "14324F", lt2: "EEF3F8", accent1: "1A9E8F", accent2: "2E6DB4", accent3: "D9822B",
            accent4: "7A5BA6", accent5: "5B6B7F", accent6: "8FB8DE", hlink: "2E6DB4", folHlink: "7A5BA6" } };
const HEX = { navy: "14324F", ink: "1B2A41", teal: "1A9E8F", blue: "2E6DB4", orange: "D9822B", muted: "5B6B7F", grid: "E3E8EE", tint: "EEF3F8" };

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "TalentIQ: Workforce Intelligence & Retention Analytics";
pres.author = NAMES.slice(0, -1).join(", ") + " and " + NAMES[NAMES.length - 1];
let SLIDE_NO = 0;
const _addSlide = pres.addSlide.bind(pres);
pres.addSlide = (o) => { SLIDE_NO++; const no = SLIDE_NO; const sl = _addSlide(o); const _n = sl.addNotes.bind(sl);
  sl.addNotes = (t) => _n("Presenter (provisional, see Contribution_Register.xlsx): " + (PRESENTERS[no] || "to be assigned") + ". " + t.replace(/^Suggested speakers?:[^.]*\.\s*/, ""));
  return sl; };
const C = pres.SchemeColor;

pres.defineSlideMaster({ title: "DARK", background: { color: HEX.navy },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.5, w: 8.8, h: 1.2, fontSize: 40, bold: true, color: C.background1, fontFace: "Cambria", valign: "bottom", align: "left" }, text: "" } },
            { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 2.8, w: 8.8, h: 1.6, fontSize: 16, color: "CFE3F0", valign: "top" }, text: "" } }] });
pres.defineSlideMaster({ title: "CONTENT", background: { color: "FFFFFF" },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.25, w: 9.0, h: 0.7, fontSize: 26, bold: true, color: C.text1, fontFace: "Cambria", valign: "middle", align: "left", margin: 0 }, text: "" } },
            { text: { text: "TalentIQ | Project 9 | Fictional IBM HR data", options: { x: 0.5, y: 5.25, w: 6, h: 0.25, fontSize: 9, color: HEX.muted, margin: 0 } } }],
  slideNumber: { x: 9.0, y: 5.25, w: 0.5, h: 0.25, fontSize: 9, color: HEX.muted, align: "right" } });

const sec = (t) => pres.addSection({ title: t });
function content(section, title, notes) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
}
function txt(s, text, o) { s.addText(text, Object.assign({ isTextBox: true, fontSize: 14, color: HEX.ink, valign: "top", margin: 0 }, o)); }
function card(s, x, y, w, h, fill) { s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill || HEX.tint }, line: { color: fill || HEX.tint }, rectRadius: 0.08 }); }
function stat(s, x, y, w, big, label, color) {
  card(s, x, y, w, 1.25);
  txt(s, big, { x: x + 0.15, y: y + 0.12, w: w - 0.3, h: 0.6, fontSize: 30, bold: true, color: color || HEX.navy, fontFace: "Cambria" });
  txt(s, label, { x: x + 0.15, y: y + 0.75, w: w - 0.3, h: 0.45, fontSize: 11, color: HEX.muted });
}
function bullets(s, items, o) {
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
            Object.assign({ isTextBox: true, fontSize: 14, color: HEX.ink, valign: "top", paraSpaceAfter: 6, margin: 0.05 }, o));
}
const chartBase = (title, color) => ({ showTitle: true, title, titleFontSize: 12, titleColor: HEX.ink, titleFontFace: "+mn-lt", showLegend: false,
  chartColors: [color || HEX.blue], showValue: true, dataLabelFontSize: 10, dataLabelColor: HEX.ink, dataLabelFontFace: "+mn-lt", dataLabelFormatCode: "0.0",
  catAxisLabelColor: HEX.muted, valAxisLabelColor: HEX.muted, catAxisLabelFontSize: 10, valAxisLabelFontSize: 9, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  valGridLine: { color: HEX.grid, size: 0.5 }, catGridLine: { style: "none" }, barGapWidthPct: 60 });
function img(s, file, x, y, w, h) { s.addImage({ path: file, x, y, w, h, sizing: { type: "contain", w, h }, altText: path.basename(file) }); }

// 1 Title
sec("Introduction");
let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Introduction" });
s.addText("TalentIQ", { placeholder: "title" });
s.addText([{ text: "AI-Powered Workforce Intelligence & Retention Analytics Platform", options: { breakLine: true, bold: true, color: "FFFFFF" } },
           { text: "Techoholic Capstone | Project 9: Workforce Analytics & Employee Attrition Prediction", options: { breakLine: true } },
           { text: NAMES.join("  |  ") + "  |  December 2026" }], { placeholder: "body" });
s.addNotes("Suggested speaker: Shambhavi. Introduce TalentIQ in one line: a workforce intelligence prototype that helps HR leaders understand attrition and act supportively. State up front that it uses a fictional public IBM dataset.");

// 2 Why
s = content("Introduction", "Why we chose this project",
  "Suggested speakers: both. Acknowledge that attrition prediction is a common topic; explain we chose it because it combines our three perspectives (each member introduces their own; Siddhi's to be confirmed), builds our portfolios, and let us learn data engineering, ML and AI on a real workforce problem. Close on the philosophy.");
const why = [["A familiar topic, chosen deliberately", "Attrition prediction is a commonly explored problem. We chose it because it brings together our team's professional interests and technical perspectives."],
             ["Three perspectives", PERSPECTIVES],
             ["Our philosophy", "Predictive analytics should help organizations understand and support their employees, not simply predict who might leave."]];
why.forEach((w, i) => { card(s, 0.5 + i * 3.05, 1.25, 2.85, 3.6); txt(s, w[0], { x: 0.7 + i * 3.05, y: 1.45, w: 2.45, h: 0.8, fontSize: 17, bold: true, color: i == 2 ? HEX.teal : HEX.navy, fontFace: "Cambria" });
  txt(s, w[1], { x: 0.7 + i * 3.05, y: 2.35, w: 2.45, h: 2.4, fontSize: 14 }); });

// 3 Problem
s = content("Introduction", "The business problem",
  "Suggested speaker: Shambhavi. Read the official success question. Explain that we answer 'who' at segment level and 'what actions' as testable hypotheses, because the data cannot measure intervention effects.");
card(s, 0.5, 1.2, 4.4, 3.7, HEX.navy);
txt(s, "Official success question", { x: 0.75, y: 1.4, w: 4, h: 0.4, fontSize: 13, color: "CFE3F0" });
txt(s, "Which employees are likely to leave, and what actions can prevent it?", { x: 0.75, y: 1.85, w: 3.9, h: 1.6, fontSize: 22, bold: true, color: "FFFFFF", fontFace: "Cambria" });
txt(s, "Brief: organizations face workforce attrition and talent retention challenges.", { x: 0.75, y: 3.7, w: 3.9, h: 0.9, fontSize: 13, color: "CFE3F0" });
bullets(s, ["Exits are seen after they happen, across fragmented HRMS, payroll, review, training and exit records",
            "Leaders need to know where risk concentrates, not just the headline rate",
            "Our answer: segment-level risk from a validated model, plus evidence-linked actions to test",
            "Constraint: associations are not causes, so actions are hypotheses, not promises"], { x: 5.2, y: 1.25, w: 4.3, h: 3.6 });

// 4 Objectives & scope
s = content("Introduction", "Scope and delivery status",
  "Suggested speaker: Jessica. Walk the table quickly. Be explicit that training effectiveness is not measurable from this data and we say so rather than invent a proxy.");
const scope = [["Mandatory task (brief)", "Delivered in TalentIQ"],
  ["Employee analytics warehouse", "DuckDB Bronze / Silver / Gold star schema, 28 DQ checks"],
  ["Analyze workforce trends", "20 SQL queries + 4 executed notebooks"],
  ["Attrition risk model + risk scoring", "Logistic regression; out-of-fold scores and bands for all 1,470"],
  ["CHRO dashboard", "Native Power BI project: 6 pages, 27 DAX measures" + (PBI_OK ? " (opened, refreshed, reconciled)" : " (Desktop verification pending)")],
  ["KPIs", "Attrition, satisfaction, retention risk observed; training effectiveness shown on a labelled synthetic demo"],
  ["Beyond the brief", "Streamlit app (8 modules), guarded AI assistant, real external benchmarks (UCI, BLS)"]];
s.addTable(scope.map((r, i) => r.map(c => ({ text: c, options: { bold: i == 0, color: i == 0 ? "FFFFFF" : HEX.ink, fill: { color: i == 0 ? HEX.navy : (i % 2 ? "FFFFFF" : HEX.tint) } } }))),
  { x: 0.5, y: 1.15, w: 9.0, colW: [3.0, 6.0], fontSize: 12, fontFace: "Calibri", border: { type: "solid", color: HEX.grid, pt: 0.5 }, rowH: 0.5 });

// 5 Dataset
sec("Data and engineering");
s = content("Data and engineering", "Dataset and provenance",
  "Emphasise honesty: fictional IBM data, one snapshot, logical split into source extracts from one file; HRDataset was rejected (no-derivatives licence); no employer data used. Then separate the synthetic training module clearly: generated outcomes that demonstrate a KPI the IBM data cannot measure, kept in its own schema and never used by the model.");
stat(s, 0.5, 1.2, 2.1, "1,470", "employees (one undated snapshot)");
stat(s, 2.75, 1.2, 2.1, "35", "fields, 0 missing values");
stat(s, 5.0, 1.2, 2.1, F.attrition_rate + "%", "recorded attrition (237 leavers)", HEX.orange);
stat(s, 7.25, 1.2, 2.25, "ODbL", "IBM GitHub; SHA-256 verified", HEX.teal);
txt(s, "Original IBM dataset (observed)", { x: 0.5, y: 2.6, w: 5.6, h: 0.35, fontSize: 14, bold: true, color: HEX.navy });
bullets(s, ["Fictional data created by IBM data scientists, not real employees; no employer data used",
            "Split into 6 logical extracts (HRMS, payroll, reviews, survey, training, exit) from one common file, disclosed",
            "Gaps stated: no dates (no annual turnover), no training outcomes, no market pay benchmark",
            "Used for every KPI, the model and all findings"], { x: 0.5, y: 2.95, w: 5.6, h: 2.15, fontSize: 13 });
card(s, 6.35, 2.6, 3.15, 2.45, "FBE9D7");
txt(s, "Separate SYNTHETIC module", { x: 6.5, y: 2.7, w: 2.9, h: 0.35, fontSize: 14, bold: true, color: HEX.orange });
txt(s, [{ text: "Training-effectiveness demo only: " + D.td.enrolments.toLocaleString("en-US") + " generated enrolments, 8 programmes.", options: { breakLine: true } },
        { text: "Own schema (demo), labelled everywhere, never used by the model or findings.", options: { breakLine: true } },
        { text: "Only real input: each employee's training count." }], { x: 6.5, y: 3.1, w: 2.9, h: 1.9, fontSize: 12, paraSpaceAfter: 4 });

// 6 Architecture
s = content("Data and engineering", "Implemented architecture",
  "Suggested speaker: Jessica. Local medallion architecture in Python, DuckDB and Parquet. Walk left to right: hash-gated source, Bronze, Silver with the DQ gate, Gold star schema plus the separate synthetic demo schema, ML, then Power BI, the Streamlit app and the assistant. Fabric was the preferred target but no eligible non-employer account was available, so the local implementation is what is diagrammed.");
img(s, "03_Data_Modelling/diagrams/01_architecture.png", 0.4, 1.05, 9.2, 3.3);
txt(s, "Bronze, Silver, Gold in DuckDB + Parquet; 20 SQL queries; Power BI (6 pages); Streamlit (8 modules); separate synthetic demo schema. One command rebuilds it: python run_all.py. Microsoft Fabric: " + (FABRIC_OK ? "run verified in a Fabric workspace (bonus)." : "Spark notebooks match DuckDB locally; cloud run is a bonus in progress."),
    { x: 0.5, y: 4.5, w: 9.0, h: 0.6, fontSize: 13, color: HEX.muted });

// 7 Data flow
s = content("Data and engineering", "Data flow: sources to outputs",
  "Trace one field, e.g. OverTime: Bronze HRMS extract, Silver trim and validate, Gold work-pattern dimension, then DAX, the app and the model. Point out the orange branch: the synthetic generator reads only the real training count and joins back by employee and department keys.");
img(s, "03_Data_Modelling/diagrams/02_data_flow.png", 1.6, 1.0, 6.8, 4.15);

// 8 DQ
s = content("Data and engineering", "Data quality: 28 checks, zero failures",
  "Suggested speaker: Jessica. Mention the negative tests: we injected defects and confirmed the checks catch them. A check that has only ever passed proves little.");
card(s, 0.5, 1.2, 3.0, 3.7, HEX.navy);
txt(s, "27 / 27", { x: 0.7, y: 1.5, w: 2.6, h: 0.9, fontSize: 44, bold: true, color: "FFFFFF", fontFace: "Cambria" });
txt(s, "checks passed, plus 1 informational profile. Injected defects were detected in negative tests.", { x: 0.7, y: 2.5, w: 2.6, h: 1.6, fontSize: 14, color: "CFE3F0" });
bullets(s, ["Reconciliation: row counts across all layers; leavers and payroll totals Silver = Gold",
            "Uniqueness, nulls, allowed values and ranges on every field",
            "Tenure logic: role, manager and promotion years never exceed company tenure",
            "Referential integrity of every fact key",
            "Issues handled: 3 constant columns dropped; 3 undocumented rate fields excluded; coded values decoded"], { x: 3.8, y: 1.2, w: 5.7, h: 3.7 });

// 9 Model
s = content("Data and engineering", "Dimensional model: star schema plus demo tables",
  "Suggested speaker: Jessica. Grain: one row per employee in the snapshot. No date dimension, because inventing dates would fabricate history. The risk fact shares conformed dimensions so slicers filter both. The synthetic demo tables sit in their own schema: one row per programme and one row per enrolment, linked to the employee and department dimensions only.");
img(s, "03_Data_Modelling/diagrams/03_star_schema.png", 0.4, 1.0, 6.3, 3.85);
txt(s, "gold (observed)", { x: 6.9, y: 1.1, w: 2.6, h: 0.3, fontSize: 13, bold: true, color: HEX.teal });
bullets(s, ["6 dimensions incl. junk work-pattern", "2 facts, grain 1 row per employee", "No date dimension: no dates in source"], { x: 6.9, y: 1.4, w: 2.6, h: 1.5, fontSize: 12 });
txt(s, "demo (SYNTHETIC)", { x: 6.9, y: 2.95, w: 2.6, h: 0.3, fontSize: 13, bold: true, color: HEX.orange });
bullets(s, ["dim_training_programme: 1 row per programme (8)", "fact_training_enrolment: 1 row per enrolment (" + D.td.enrolments.toLocaleString("en-US") + ")",
            "Links to dim_employee, dim_department, programme"], { x: 6.9, y: 3.25, w: 2.6, h: 1.7, fontSize: 12 });

// 10 EDA
sec("Analysis and modelling");
s = content("Analysis and modelling", "Attrition peaks early in tenure and at entry level",
  "Suggested speaker: Shambhavi. 0-1 year tenure shows " + F.tenure_01_rate + "% attrition vs " + F.tenure_20_rate + "% at 20+ years. Caveat: leavers' tenure is recorded at exit, which partly explains the pattern. Associations only.");
s.addChart(pres.charts.BAR, [{ name: "Attrition %", labels: D.tenure.map(r => r[0]), values: D.tenure.map(r => r[1]) }],
  Object.assign(chartBase("Attrition rate by years at company (%)", HEX.teal), { x: 0.5, y: 1.1, w: 4.4, h: 3.9, barDir: "col" }));
s.addChart(pres.charts.BAR, [{ name: "Attrition %", labels: D.level.map(r => "Level " + r[0]), values: D.level.map(r => r[1]) }],
  Object.assign(chartBase("Attrition rate by job level (%)", HEX.blue), { x: 5.1, y: 1.1, w: 4.4, h: 3.9, barDir: "col" }));

// 11 Findings
s = content("Analysis and modelling", "Workload and role concentrate attrition",
  "Suggested speaker: Shambhavi. Overtime is the strongest single association. The highest-rate segment is entry-level staff in their first two years on overtime: " + F.seg_leavers + " of " + F.seg_n + " left. These are associations, not causes.");
stat(s, 0.5, 1.15, 2.2, F.ot_yes_rate + "%", "attrition with overtime vs " + F.ot_no_rate + "% without", HEX.orange);
stat(s, 0.5, 2.55, 2.2, F.seg_rate + "%", "entry-level, 0-2 yrs, overtime (n=" + F.seg_n + ")", HEX.orange);
stat(s, 0.5, 3.95, 2.2, F.sat_leavers, "satisfaction index of leavers (stayers " + F.sat_stayers + ")", HEX.navy);
const roles = D.role.slice().reverse();
s.addChart(pres.charts.BAR, [{ name: "Attrition %", labels: roles.map(r => r[0]), values: roles.map(r => r[1]) }],
  Object.assign(chartBase("Attrition rate by job role (%)", HEX.blue), { x: 3.0, y: 1.1, w: 6.5, h: 4.05, barDir: "bar" }));

// Training effectiveness
s = content("Analysis and modelling", "Training effectiveness: honest gap, shown capability",
  "Suggested speaker: Shambhavi. The IBM data records participation only, so observed training effectiveness is not measurable and we say so. To show the KPI capability we built a reproducible SYNTHETIC module: enrolment counts equal the real participation; outcomes are generated without attrition data and never used by the model.");
card(s, 0.5, 1.15, 3.2, 1.7, HEX.navy);
txt(s, "Observed data", { x: 0.7, y: 1.28, w: 2.9, h: 0.35, fontSize: 13, color: "CFE3F0" });
txt(s, "Not measurable", { x: 0.7, y: 1.62, w: 2.9, h: 0.5, fontSize: 22, bold: true, color: "FFFFFF", fontFace: "Cambria" });
txt(s, "Participation only: " + F.avg_trainings + " sessions per employee", { x: 0.7, y: 2.2, w: 2.9, h: 0.55, fontSize: 12, color: "CFE3F0" });
card(s, 0.5, 3.0, 3.2, 1.95, "FBE9D7");
txt(s, "SYNTHETIC DEMO", { x: 0.7, y: 3.1, w: 2.9, h: 0.3, fontSize: 12, bold: true, color: HEX.orange });
txt(s, [{ text: D.td.completion_rate_pct.toFixed(1) + "% completion", options: { breakLine: true } }, { text: D.td.pass_rate_pct_of_completers.toFixed(1) + "% pass rate", options: { breakLine: true } },
        { text: D.td.avg_learning_gain.toFixed(1) + " pts avg learning gain" }], { x: 0.7, y: 3.45, w: 2.9, h: 1.4, fontSize: 15, bold: true, color: HEX.ink });
const tdp = D.tdp.slice().reverse();
s.addChart(pres.charts.BAR, [{ name: "Gain", labels: tdp.map(r => r[0]), values: tdp.map(r => r[1]) }],
  Object.assign(chartBase("[SYNTHETIC] Avg learning gain by programme (points)", HEX.orange), { x: 3.95, y: 1.1, w: 5.55, h: 3.9, barDir: "bar" }));

// 12 ML method
s = content("Analysis and modelling", "ML method: no leakage, no overclaiming",
  "Suggested speaker: Jessica for the pipeline, Shambhavi for why protected attributes are excluded. Threshold chosen on development data only; the test set was used once.");
const steps = [["1", "Split first", "80/20 stratified; test used once"], ["2", "Pipelines", "Scaling, encoding, pay ratio fit on train folds only"],
               ["3", "Compare", "Dummy, logistic, random forest, LightGBM by 5-fold CV PR-AUC"], ["4", "Threshold", "F2 / F1 chosen on out-of-fold dev predictions"],
               ["5", "Audit", "Calibration, permutation importance, subgroup fairness"]];
steps.forEach((st, i) => { const x = 0.5 + i * 1.82;
  s.addShape(pres.shapes.OVAL, { x: x + 0.55, y: 1.2, w: 0.6, h: 0.6, fill: { color: HEX.teal }, line: { color: HEX.teal } });
  txt(s, st[0], { x: x + 0.55, y: 1.2, w: 0.6, h: 0.6, fontSize: 18, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
  txt(s, st[1], { x: x, y: 1.95, w: 1.7, h: 0.4, fontSize: 15, bold: true, align: "center", fontFace: "Cambria" });
  txt(s, st[2], { x: x, y: 2.4, w: 1.7, h: 1.2, fontSize: 12, align: "center", color: HEX.muted }); });
card(s, 0.5, 3.75, 9.0, 1.2);
txt(s, "Excluded from model inputs: gender, age and marital status (used only to audit fairness). Including them would lift CV PR-AUC only from " + F.prauc_without_protected + " to " + F.prauc_with_protected + ".",
    { x: 0.7, y: 3.9, w: 8.6, h: 0.9, fontSize: 14 });

// 13 Evaluation
s = content("Analysis and modelling", "Logistic regression beats the baselines",
  "Suggested speaker: Jessica. Held-out test ROC-AUC " + F.test_auc + " with a bootstrap interval of " + F.auc_ci_lo + " to " + F.auc_ci_hi + "; PR-AUC " + F.test_prauc + " vs " + F.baseline_prauc + " for a dummy. Accuracy is not the selection metric: predicting everyone stays scores 84%.");
s.addChart(pres.charts.BAR, [{ name: "CV PR-AUC", labels: D.cv.map(r => r[0]), values: D.cv.map(r => r[1]) }],
  Object.assign(chartBase("5-fold CV PR-AUC (development set)", HEX.blue), { x: 0.5, y: 1.1, w: 5.0, h: 3.9, barDir: "bar", dataLabelFormatCode: "0.000" }));
stat(s, 5.8, 1.15, 1.75, F.test_auc, "test ROC-AUC", HEX.navy);
stat(s, 7.7, 1.15, 1.8, F.test_prauc, "test PR-AUC (baseline " + F.baseline_prauc + ")", HEX.navy);
stat(s, 5.8, 2.55, 1.75, F.test_recall + "%", "recall at 0.20 threshold", HEX.teal);
stat(s, 7.7, 2.55, 1.8, F.test_precision + "%", "precision at 0.20", HEX.teal);
txt(s, F.test_tp + " of " + F.test_pos + " held-out leavers identified (n=" + F.test_n + " test employees).", { x: 5.8, y: 3.95, w: 3.7, h: 0.9, fontSize: 13, color: HEX.muted });

// 14 Risk + explainability
s = content("Analysis and modelling", "Risk scoring and explainability",
  "Suggested speaker: Shambhavi. Bands back-test well: High band observed attrition " + F.high_obs + "% vs " + F.low_obs + "% in Low. Scores are out-of-fold and retrospective. Known gap: recall for 50+ is " + F.recall_50plus + "%.");
s.addChart(pres.charts.BAR, [{ name: "Observed attrition %", labels: D.bands.map(r => r[0] + " (n=" + r[1] + ")"), values: D.bands.map(r => r[2]) }],
  Object.assign(chartBase("Observed attrition by risk band (%)", HEX.orange), { x: 0.5, y: 1.1, w: 4.3, h: 3.9, barDir: "col" }));
const imp = D.imp.slice().reverse();
s.addChart(pres.charts.BAR, [{ name: "Importance", labels: imp.map(r => r[0].replace(/_/g, " ")), values: imp.map(r => r[1]) }],
  Object.assign(chartBase("Permutation importance (drop in PR-AUC, test)", HEX.blue), { x: 5.0, y: 1.1, w: 4.5, h: 3.9, barDir: "bar", dataLabelFormatCode: "0.00" }));

// 15 Power BI
sec("Dashboard and AI");
s = content("Dashboard and AI", "CHRO dashboard in Power BI",
  (PBI_OK ? "Live demo from Power BI Desktop. Show slicers filtering both facts, the KPI definitions panel and the risk page model card. KPI cards were reconciled to SQL (see 07_PowerBI/verification.json)." : "Walk the six pages. State the status plainly: the report definition is schema-valid, and the Desktop refresh and KPI reconciliation against SQL are still to be completed and recorded. Do not claim reconciled figures until 07_PowerBI/verification.json says verified."));
if (PBI_PAGES.length) {
  [0, 4].forEach((k, i) => { if (PBI_PAGES[k]) img(s, path.join(PBI_DIR, PBI_PAGES[k]), 0.5 + i * 4.6, 1.1, 4.4, 2.6); });
  txt(s, "Genuine exports from Power BI Desktop: 6 pages, 27 DAX measures" + (PBI_OK ? "; KPIs reconciled to SQL (headcount 1,470; leavers 237; attrition " + F.attrition_rate + "%)." : "; KPI reconciliation pending."),
      { x: 0.5, y: 3.95, w: 9.0, h: 0.8, fontSize: 13 });
} else {
const pages = [["Executive Workforce Overview", "Headcount, leavers, attrition, satisfaction, high-risk share"], ["Attrition Intelligence", "Role, overtime, travel, level, age band"],
               ["Compensation & Career Growth", "Pay by level and role; internal pay position; promotion"], ["Employee Experience & Development", "Satisfaction, work-life balance, training participation"],
               ["Predictive Retention Intelligence", "Risk bands, back-test, segment risk, model card"], ["Training Effectiveness (Synthetic Demo)", "Labelled synthetic completion, pass rate, learning gain"]];
pages.forEach((p, i) => { const y = 1.1 + i * 0.66; card(s, 0.5, y, 5.2, 0.58, i == 5 ? "FBE9D7" : HEX.tint);
  txt(s, (i + 1) + "  " + p[0], { x: 0.65, y: y + 0.04, w: 4.9, h: 0.28, fontSize: 13, bold: true, color: i == 5 ? HEX.orange : HEX.ink });
  txt(s, p[1], { x: 0.65, y: y + 0.31, w: 4.9, h: 0.25, fontSize: 11, color: HEX.muted }); });
bullets(s, ["Native Power BI project (PBIP): TMDL model, 10 tables, 15 relationships, 27 DAX measures, 6 pages",
            "Slicers: department, level band, overtime, tenure band",
            "Reconciliation targets from SQL: headcount 1,470, leavers 237, attrition " + F.attrition_rate + "%",
            "Status: report definition schema-valid; Desktop open, refresh and reconciliation pending"], { x: 6.0, y: 1.15, w: 3.5, h: 3.8, fontSize: 13 });
}

// 16 AI + governance
s = content("Dashboard and AI", "Grounded AI insights and governance",
  "Suggested speaker: Shambhavi. Insights are AI-drafted from aggregate facts only; every number is bound to a verified metric and machine-checked. Show a refused question: 'Will a 10% raise reduce attrition?'");
card(s, 0.5, 1.15, 4.35, 3.8);
txt(s, "Grounded insights", { x: 0.7, y: 1.3, w: 4, h: 0.4, fontSize: 18, bold: true, color: HEX.teal, fontFace: "Cambria" });
bullets(s, ["13 insights typed Observed / Prediction / Recommendation", "Every number bound to a verified fact; validator blocks untraceable numbers and causal wording",
            "Refuses causal, individual and market-pay questions", "No employee-level data sent to any AI service"], { x: 0.7, y: 1.8, w: 4.0, h: 3.0, fontSize: 13 });
card(s, 5.15, 1.15, 4.35, 3.8);
txt(s, "Governance", { x: 5.35, y: 1.3, w: 4, h: 0.4, fontSize: 18, bold: true, color: HEX.navy, fontFace: "Cambria" });
bullets(s, ["Licensed public data, hash-verified provenance, lineage and STTM", "Model card, fairness audit, human oversight",
            "Prohibited: termination, promotion denial, pay or discipline decisions from scores", "AI assistance disclosed"], { x: 5.35, y: 1.8, w: 4.0, h: 3.0, fontSize: 13 });

// App + assistant
s = content("Dashboard and AI", "TalentIQ web app and AI workforce assistant",
  "Suggested speaker: Jessica for the app, Shambhavi for the assistant. The app reads the same warehouse and model; nothing is hard-coded. The assistant answers only via whitelisted read-only tools; it is rule-based by default (not generative AI), with an optional Claude tool-use planner not run live. Quote the honest hold-out results.");
img(s, "13_Portfolio/screenshots/app/hero/01_executive_overview.png", 0.5, 1.1, 4.4, 2.75);
img(s, "13_Portfolio/screenshots/app/hero/07_ai_assistant.png", 5.1, 1.1, 4.4, 2.75);
txt(s, "8 modules on the Gold warehouse and saved model: filters, drill-down tables, CSV downloads, hypothetical-profile explorer.", { x: 0.5, y: 4.0, w: 4.4, h: 1.0, fontSize: 12 });
txt(s, "Assistant: guarded tools, numeric validation. Dev bank " + D.as.passed + "/" + D.as.questions + "; unseen hold-outs " + D.as.holdout_recorded_before_fixes.v1 + " and " + D.as.holdout_recorded_before_fixes.v2 + " before fixes.",
    { x: 5.1, y: 4.0, w: 4.4, h: 1.0, fontSize: 12 });

// 17 Recommendations
sec("Recommendations");
s = content("Recommendations", "Recommendations, status and roadmap",
  "Suggested speaker: Shambhavi for actions, Jessica for roadmap. Each action is a hypothesis to test with a comparison group, not a promised saving. On the right, separate what is completed and tested from what is still to finish before submission and what is future work.");
const recs = [["Workload review", "Start with entry-level staff in years 0-2 on overtime"], ["First-year experience", "30/60/90-day check-ins, buddying, career talks"],
              ["Role focus", "Sales Representatives and Laboratory Technicians: pathways, level-1 pay review"], ["Governed scores", "Aggregate bands for stay interviews; human review"]];
recs.forEach((r, i) => { const x = 0.5 + (i % 2) * 2.65, y = 1.15 + Math.floor(i / 2) * 1.9; card(s, x, y, 2.5, 1.75);
  txt(s, r[0], { x: x + 0.15, y: y + 0.12, w: 2.2, h: 0.45, fontSize: 15, bold: true, color: HEX.teal, fontFace: "Cambria" });
  txt(s, r[1], { x: x + 0.15, y: y + 0.6, w: 2.2, h: 1.1, fontSize: 12 }); });
const road = [["Completed and tested", "Warehouse, 28 DQ checks, model, risk bands, app, assistant, synthetic demo, benchmarks; CI green", HEX.navy, "FFFFFF", "CFE3F0"],
              ["To finish before submission", (PBI_OK ? "" : "Power BI Desktop verification; ") + "team reviews, rehearsal, registration check", "FBE9D7", HEX.orange, HEX.ink],
              ["Portfolio v1.1 (after submission)", "Fabric run, app and AI enhancements on team branches, demo video", HEX.tint, HEX.navy, HEX.ink],
              ["Future v2.0", "Dated data, survival analysis, monitoring, intervention evaluation, live LLM evaluation", HEX.tint, HEX.navy, HEX.ink]];
road.forEach((r, i) => { const y = 1.1 + i * 0.98; card(s, 5.95, y, 3.55, 0.88, r[2]);
  txt(s, r[0], { x: 6.1, y: y + 0.06, w: 3.3, h: 0.28, fontSize: 13, bold: true, color: r[3] });
  txt(s, r[1], { x: 6.1, y: y + 0.35, w: 3.3, h: 0.5, fontSize: 11, color: r[4] }); });

// 18 Conclusion
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Recommendations" });
s.addText("Understand, then support", { placeholder: "title" });
s.addText([{ text: "Attrition concentrates in early-tenure, entry-level roles under overtime pressure.", options: { breakLine: true } },
           { text: "A transparent, fairness-audited model finds " + F.high_share_leavers + "% of leavers in the High band, for aggregate and supportive use only.", options: { breakLine: true } },
           { text: "Limits: fictional single-snapshot data; associations, not causes.", options: { breakLine: true } },
           { text: "Thank you. Questions?", options: { bold: true, color: "FFFFFF" } }], { placeholder: "body" });
s.addNotes("Suggested speakers: both. Close with the philosophy and the honest limits. Invite questions; viva preparation is in 11_Presentation/Speaker_Script_and_Viva.md.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
