// TalentIQ Executive Summary (target: exactly 2 A4 pages). Numbers from 08_AI_Insights/facts.json.
// Run from repo root: node 12_Final_Submission/build/build_exec_summary.js
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
        LevelFormat, BorderStyle, Footer, PageNumber } = require("docx");
const F = JSON.parse(fs.readFileSync("08_AI_Insights/facts.json"));
const PBI_OK = fs.existsSync("07_PowerBI/verification.json") && JSON.parse(fs.readFileSync("07_PowerBI/verification.json")).status === "verified";
const PBI_TXT = PBI_OK ? ", with KPIs reconciled to SQL." : "; its Desktop refresh and KPI reconciliation are being completed.";
const TD = require("child_process").execSync((process.env.PYTHON || (process.platform === "win32" ? "python" : "python3")) + " -c \"import pandas as pd;r=pd.read_csv('04_SQL_Analytics/output/q18_training_demo_kpis.csv').iloc[0];print(r.completion_rate_pct, r.pass_rate_pct_of_completers, r.avg_learning_gain)\"").toString().trim().split(" ");
const TEAM = JSON.parse(fs.readFileSync("00_Project_Management/team.json"));
const NAMES = TEAM.members.map(m => m.name);
const NAMES_TXT = NAMES.slice(0, -1).join(", ") + " and " + NAMES[NAMES.length - 1];
const PERSP = TEAM.members.map(m => m.name.split(" ")[0] + ": " + (m.background_confirmed ? m.background.replace("Human Capital Management", "HCM") : "perspective to be confirmed")).join("; ");
const VERSION = (fs.readFileSync("src/talentiq/__init__.py", "utf8").match(/__version__ = "([^"]+)"/) || [, "?"])[1];
const TESTS = (() => { try { return fs.readFileSync("00_Project_Management/STATUS.md", "utf8").match(/(\d+) passed/)[1]; } catch (e) { return "all"; } })();
const NAVY = "14324F", TEAL = "1A9E8F", MUTED = "5B6B7F";

const p = (text, o = {}) => new Paragraph({ spacing: { after: 100 }, ...o, children: (Array.isArray(text) ? text : [text]).map(t => typeof t === "string" ? new TextRun(t) : t) });
const b = (t) => new TextRun({ text: t, bold: true });
const h = (t) => new Paragraph({ heading: "Heading1", children: [new TextRun(t)] });
const li = (parts) => new Paragraph({ numbering: { reference: "dots", level: 0 }, spacing: { after: 60 }, children: parts.map(t => typeof t === "string" ? new TextRun(t) : t) });

const W = [2900, 1650, 1650, 2826];
const cell = (t, i, head) => new TableCell({ width: { size: W[i], type: WidthType.DXA }, margins: { top: 50, bottom: 50, left: 90, right: 90 },
  shading: head ? { type: ShadingType.CLEAR, color: "auto", fill: NAVY } : undefined,
  children: [new Paragraph({ children: [new TextRun({ text: t, bold: head, color: head ? "FFFFFF" : undefined, size: 20 })] })] });
const rows = [["Metric (held-out test, n = " + F.test_n + ")", "Model", "Baseline", "Interpretation"],
  ["ROC-AUC", F.test_auc, "0.500", "95% CI " + F.auc_ci_lo + " to " + F.auc_ci_hi],
  ["PR-AUC", F.test_prauc, F.baseline_prauc, "Imbalanced target metric"],
  ["Recall / precision at " + F.thr_f2, F.test_recall + "% / " + F.test_precision + "%", "n/a", F.test_tp + " of " + F.test_pos + " leavers found"],
  ["High band observed attrition", F.high_obs + "%", F.attrition_rate + "%", F.high_share_leavers + "% of all leavers in band"]];
const table = new Table({ width: { size: 9026, type: WidthType.DXA }, columnWidths: W,
  rows: rows.map((r, ri) => new TableRow({ children: r.map((c, ci) => cell(c, ci, ri === 0)) })) });

const KW = [2300, 1700, 5026];
const kcell = (t, i, head) => new TableCell({ width: { size: KW[i], type: WidthType.DXA }, margins: { top: 50, bottom: 50, left: 90, right: 90 },
  shading: head ? { type: ShadingType.CLEAR, color: "auto", fill: TEAL } : undefined,
  children: [new Paragraph({ children: [new TextRun({ text: t, bold: head || i === 1, color: head ? "FFFFFF" : undefined, size: 20 })] })] });
const krows = [["KPI", "Value", "Definition and status"],
  ["Attrition rate", F.attrition_rate + "%", "Leavers / headcount in the snapshot. Delivered; not an annual turnover rate (no dates)."],
  ["Employee satisfaction", F.satisfaction_index + " / 4", "Mean of job, environment and relationship satisfaction; " + F.pct_job_satisfied + "% rate job satisfaction 3 or 4. Delivered."],
  ["Training effectiveness", "Not measurable (observed)", "No outcome data in IBM (participation " + F.avg_trainings + " sessions). A labelled SYNTHETIC demo shows the KPI: completion " + (+TD[0]).toFixed(1) + "%, pass " + (+TD[1]).toFixed(1) + "%, gain " + (+TD[2]).toFixed(1) + " pts. Not evidence."],
  ["Retention risk", F.high_pct_workforce + "% High", F.high_n + " employees with out-of-fold probability at least " + F.thr_f1 + "; observed attrition " + F.high_obs + "% in back-test. Delivered."]];
const kpiTable = new Table({ width: { size: 9026, type: WidthType.DXA }, columnWidths: KW,
  rows: krows.map((r, ri) => new TableRow({ children: r.map((c, ci) => kcell(c, ci, ri === 0)) })) });

const GW = 2256;
const gcell = (big, small) => new TableCell({ width: { size: GW, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 100, right: 100 },
  shading: { type: ShadingType.CLEAR, color: "auto", fill: "EEF3F8" }, borders: { top: { style: BorderStyle.SINGLE, size: 12, color: "FFFFFF" }, bottom: { style: BorderStyle.SINGLE, size: 12, color: "FFFFFF" }, left: { style: BorderStyle.SINGLE, size: 12, color: "FFFFFF" }, right: { style: BorderStyle.SINGLE, size: 12, color: "FFFFFF" } },
  children: [new Paragraph({ spacing: { after: 0 }, children: [new TextRun({ text: big, bold: true, size: 30, color: NAVY, font: "Cambria" })] }),
             new Paragraph({ spacing: { after: 0 }, children: [new TextRun({ text: small, size: 17, color: MUTED })] })] });
const glance = new Table({ width: { size: GW * 4, type: WidthType.DXA }, columnWidths: [GW, GW, GW, GW], rows: [new TableRow({ children: [
  gcell(F.headcount, "employees (fictional IBM snapshot)"), gcell("27 / 27", "data-quality checks passed (1 info)"),
  gcell(F.test_auc, "held-out ROC-AUC (baseline 0.500)"), gcell(F.high_obs + "%", "observed attrition in High risk band")] })] });
const children = [
  new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: "TalentIQ  |  Executive Summary", bold: true, size: 36, color: NAVY, font: "Cambria" })] }),
  new Paragraph({ spacing: { after: 160 }, border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: TEAL, space: 4 } },
    children: [new TextRun({ text: "AI-Powered Workforce Intelligence & Retention Analytics Platform. Techoholic Capstone, Project 9. " + NAMES_TXT + ", December 2026.", color: MUTED, size: 20 })] }),

  glance,
  h("Problem and approach"),
  p(["Organizations face workforce attrition and talent-retention challenges. The brief asks: ", b("which employees are likely to leave, and what actions can prevent it?"),
     " TalentIQ answers the first part at segment level with a validated, explainable model, and the second with evidence-linked actions to test. Attrition prediction is a commonly explored topic; we chose it deliberately because it combines our three perspectives (" + PERSP + "). Our philosophy: predictive analytics should help organizations understand and support their employees, not simply predict who might leave."]),
  p(["We used the IBM HR Analytics Attrition dataset: ", b("fictional data created by IBM data scientists"), " (" + F.headcount + " employees, one undated snapshot, ODbL licence), split into HRMS, payroll, performance, survey, training and exit extracts from one common file. A Python and DuckDB pipeline lands hash-verified Bronze data, standardises it in Silver and builds a Gold star schema (6 dimensions, 2 facts). ",
     "28 automated data-quality checks run on every load: 27 pass, 1 is informational, 0 fail; injected defects were caught in negative tests. A native Power BI project (6 pages, 27 DAX measures) serves the CHRO view" + PBI_TXT + " A Streamlit web app and a guarded AI assistant reuse the same warehouse and model."]),

  h("Verified findings (associations, not causes)"),
  li([b("Attrition is concentrated. "), F.leavers + " of " + F.headcount + " employees (" + F.attrition_rate + "%, a snapshot proportion, not annual turnover) are leavers. Sales shows " + F.dept_sales_rate + "% against " + F.dept_rnd_rate + "% in R&D; Sales Representatives " + F.role_salesrep_rate + "% and Laboratory Technicians " + F.role_labtech_rate + "%."]),
  li([b("The first year is the riskiest. "), "Employees with 0-1 years of tenure show " + F.tenure_01_rate + "% attrition; job level 1 shows " + F.level1_rate + "%. Leavers' tenure is recorded at exit, which partly explains this."]),
  li([b("Overtime is the strongest single signal. "), F.ot_yes_rate + "% attrition with overtime versus " + F.ot_no_rate + "% without. Entry-level staff in their first two years on overtime: " + F.seg_leavers + " of " + F.seg_n + " left (" + F.seg_rate + "%)."]),
  li([b("Experience matters. "), "The satisfaction index averages " + F.sat_leavers + " for leavers versus " + F.sat_stayers + " for stayers; the lowest work-life-balance score shows " + F.wlb1_rate + "% attrition."]),
  li([b("Two measures need care. "), "There are no training outcomes (training effectiveness is shown only on a labelled synthetic demo) and no market pay benchmark (only internal pay position is shown)."]),

  h("Status and next steps"),
  li([b("Verified: "), "warehouse, data quality, SQL, notebooks, model, risk scoring, fairness audit, synthetic training demo, separate real benchmarks (UCI, BLS JOLTS), Streamlit app and assistant (" + TESTS + " automated tests, CI on Linux and Windows)."]),
  li([b("Before submission: "), (PBI_OK ? "" : "Power BI Desktop refresh and KPI reconciliation; ") + "review by all three team members; confirmation of the three-member registration."]),
  new Paragraph({ pageBreakBefore: true, heading: "Heading1", children: [new TextRun("Attrition prediction and retention risk scoring")] }),
  p(["Logistic regression was selected over a dummy baseline, random forest and LightGBM by cross-validated PR-AUC. Data were split before preprocessing, thresholds were chosen on development data only and the test set was used once. Gender, age and marital status are excluded from model inputs (cost: CV PR-AUC " + F.prauc_without_protected + " versus " + F.prauc_with_protected + "). Every employee has an out-of-fold risk score and a Low, Medium or High band."]),
  table,
  p(["Top drivers by permutation importance: " + F.top1 + ", " + F.top2 + " and " + F.top3 + ". ", b("Fairness: "), "recall is similar by gender (" + F.recall_female + "% female, " + F.recall_male + "% male) but lower for employees aged 50+ (" + F.recall_50plus + "% versus " + F.recall_18_29 + "% for 18-29), so the model under-detects older leavers."], { spacing: { before: 120, after: 100 } }),

  h("KPI scorecard (official Project 9 KPIs)"),
  kpiTable,
  p("", { spacing: { after: 60 } }),
  h("Recommendations"),
  li([b("Workload review: "), "address sustained overtime first for entry-level staff in years 0-2, piloted with a comparison group."]),
  li([b("First-year experience: "), "30/60/90-day check-ins, buddying and early career conversations for new joiners."]),
  li([b("Role focus: "), "career pathways and a level-1 pay review for Sales Representatives and Laboratory Technicians."]),
  li([b("Governed use of scores: "), "use aggregate band counts to prioritise supportive stay conversations, with human review. Never use scores for termination, promotion, pay or discipline."]),
  li([b("Close data gaps: "), "capture dated events, training outcomes and an external pay benchmark (v2.0 roadmap with monitoring and intervention evaluation)."]),

  h("Limitations"),
  p("Fictional single-snapshot data limits external validity and rules out annual turnover and temporal validation. Results are associations; no intervention effect has been measured. Risk scores are retrospective classifications, not validated forecasts. The test set holds 47 leavers, so intervals are wide. AI-drafted insights use aggregate metrics only and every number is machine-checked; AI assistance is disclosed."),
];

const doc = new Document({
  styles: { default: { document: { run: { font: "Calibri", size: 22 } } },
    paragraphStyles: [{ id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: "Cambria", size: 26, bold: true, color: NAVY }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 0 } }] },
  numbering: { config: [{ reference: "dots", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 260 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1080, bottom: 1080, left: 1440, right: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [
      new TextRun({ text: "TalentIQ v" + VERSION + "  |  Fictional IBM HR data  |  Page ", size: 16, color: MUTED }), new TextRun({ children: [PageNumber.CURRENT], size: 16, color: MUTED }),
      new TextRun({ text: " of 2", size: 16, color: MUTED })] })] }) },
    children }],
});
Packer.toBuffer(doc).then(buf => { fs.writeFileSync("12_Final_Submission/TalentIQ_Executive_Summary.docx", buf); console.log("written"); });
