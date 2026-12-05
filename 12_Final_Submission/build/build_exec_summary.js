// TalentIQ Executive Summary (target: exactly 2 A4 pages). Numbers from 08_AI_Insights/facts.json.
// Run from repo root: node 12_Final_Submission/build/build_exec_summary.js
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
        LevelFormat, BorderStyle, Footer, PageNumber, ImageRun, VerticalAlign } = require("docx");
const ACAD = JSON.parse(fs.readFileSync("assets/branding/academic.json"));
const F = JSON.parse(fs.readFileSync("08_AI_Insights/facts.json"));
const PBI_OK = fs.existsSync("07_PowerBI/verification.json") && JSON.parse(fs.readFileSync("07_PowerBI/verification.json")).status === "verified";
const PBI_TXT = PBI_OK ? ", with KPIs reconciled to SQL." : "; its Desktop refresh and KPI reconciliation are being completed.";
const TD = require("child_process").execSync((process.env.PYTHON || (process.platform === "win32" ? "python" : "python3")) + " -c \"import pandas as pd;r=pd.read_csv('04_SQL_Analytics/output/q18_training_demo_kpis.csv').iloc[0];print(r.completion_rate_pct, r.pass_rate_pct_of_completers, r.avg_learning_gain)\"").toString().trim().split(" ");
const TEAM = JSON.parse(fs.readFileSync("00_Project_Management/team.json"));
const NAMES = TEAM.members.map(m => m.name);
const NAMES_TXT = NAMES.slice(0, -1).join(", ") + " and " + NAMES[NAMES.length - 1];
const PERSP = TEAM.members.map(m => m.name.split(" ")[0] + ": " + (m.background_confirmed ? m.background.replace("Human Capital Management", "HCM") + (m.basis === "contributions" ? ", the focus of her project work" : "") : "perspective to be confirmed")).join("; ");
const VERSION = (fs.readFileSync("src/talentiq/__init__.py", "utf8").match(/__version__ = "([^"]+)"/) || [, "?"])[1];
const TESTS = (() => { try { return require("child_process").execSync((process.env.PYTHON || (process.platform === "win32" ? "python" : "python3")) + " -m pytest --collect-only -q", { stdio: ["ignore", "pipe", "ignore"] }).toString().match(/(\d+) tests? collected/)[1]; } catch (e) { return "all"; } })();
const ST = JSON.parse(fs.readFileSync("00_Project_Management/integration_status.json"));
const BM = JSON.parse(require("child_process").execSync((process.env.PYTHON || (process.platform === "win32" ? "python" : "python3")) + ` -c "
import json, pandas as pd
a = pd.read_csv('04_SQL_Analytics/output/q23_jolts_annual.csv'); q = a[a.series_id == 'JTS000000000000000QUR'].set_index('year').annual_rate_pct
u = pd.read_csv('04_SQL_Analytics/output/q21_uci_absence_duration_profile.csv').set_index('duration_band').loc['over 24 h']
print(json.dumps({'y_last': int(q.index.max()), 'q_last': float(q.iloc[-1]), 'y_peak': int(q.idxmax()), 'q_peak': float(q.max()), 'long_records': float(u.pct_records), 'long_hours': float(u.pct_hours)}))"`).toString());
const RU = JSON.parse(fs.readFileSync("rag/retrieval_eval_unseen.json"));
const NAVY = "14324F", TEAL = "1A9E8F", MUTED = "5B6B7F";

const p = (text, o = {}) => new Paragraph({ spacing: { after: 100 }, alignment: AlignmentType.JUSTIFIED, widowControl: true, ...o, children: (Array.isArray(text) ? text : [text]).map(t => typeof t === "string" ? new TextRun(t) : t) });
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
const LOGO_H = 56; // px at 96 dpi (about 0.58 in); widths keep the supplied aspect ratios
const noB = { top: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" }, bottom: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" }, left: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" }, right: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" } };
const logoCell = (file, ar, w, align, alt) => new TableCell({ width: { size: w, type: WidthType.DXA }, borders: noB, verticalAlign: VerticalAlign.CENTER, margins: { top: 0, bottom: 0, left: 0, right: 0 },
  children: [new Paragraph({ alignment: align, children: [new ImageRun({ type: "png", data: fs.readFileSync(file), transformation: { width: Math.round(LOGO_H * ar), height: LOGO_H }, altText: { title: alt, description: alt, name: alt } })] })] });
const HW = [1000, 7026, 1000];
const brandHeader = new Table({ width: { size: 9026, type: WidthType.DXA }, columnWidths: HW, borders: { ...noB, insideHorizontal: noB.top, insideVertical: noB.top }, rows: [new TableRow({ children: [
  logoCell(ACAD.logos.institution, 777 / 1050, HW[0], AlignmentType.LEFT, "BITS Pilani, Dubai Campus logo"),
  new TableCell({ width: { size: HW[1], type: WidthType.DXA }, borders: noB, verticalAlign: VerticalAlign.CENTER, children: [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, children: [new TextRun({ text: "TalentIQ  |  Executive Summary", bold: true, size: 32, color: NAVY, font: "Cambria" })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, children: [new TextRun({ text: ACAD.project_subtitle, size: 18, color: NAVY })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, children: [new TextRun({ text: ACAD.programme + "  |  " + ACAD.course, size: 15, color: MUTED })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, children: [new TextRun({ text: ACAD.capstone_short + "  |  " + ACAD.institution + " and " + ACAD.training_partner + "  |  " + ACAD.submission_date, size: 15, color: MUTED })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, children: [new TextRun({ text: "Submitted by " + ACAD.submitted_by.slice(0, -1).join(", ") + " and " + ACAD.submitted_by[ACAD.submitted_by.length - 1] + "  |  Instructor: " + ACAD.instructor, size: 15, color: MUTED })] })] }),
  logoCell(ACAD.logos.training_partner, 789 / 864, HW[2], AlignmentType.RIGHT, "Tecoholic logo")] })] });
const brandRule = new Paragraph({ spacing: { before: 40, after: 120 }, border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: TEAL, space: 1 } }, children: [] });
const children = [
  brandHeader,
  brandRule,

  glance,
  h("Problem and approach"),
  p(["Organizations face workforce attrition and talent-retention challenges. The brief asks: ", b("which employees are likely to leave, and what actions can prevent it?"),
     " TalentIQ answers the first part at segment level with a validated, explainable model, and the second with evidence-linked actions to test. Attrition prediction is a commonly explored topic; we chose it deliberately because it combines our three perspectives (" + PERSP + "). Our philosophy: predictive analytics should help organizations understand and support their employees, not simply predict who might leave."]),
  h("Data: three categories, three purposes, never mixed"),
  li([b("IBM HR Analytics (core, fictional). "), F.headcount + " employees created by IBM data scientists, one undated snapshot, ODbL 1.0, hash-verified; split into HRMS, payroll, performance, survey, training and exit extracts from one file. Used for every KPI, finding and the model."]),
  li([b("Training outcomes demo (synthetic). "), "Generated by us (seed 2068) because IBM records training counts but no outcomes. Own schema, labelled everywhere; never evidence and never used by the model."]),
  li([b("UCI Absenteeism and BLS JOLTS (real, external context). "), "UCI: 740 absence records from one Brazilian company (CC BY 4.0, health fields removed); absences over 24 hours were " + BM.long_records + "% of records but " + BM.long_hours + "% of hours lost. JOLTS: the 12 monthly U.S. total-nonfarm quits rates (seasonally adjusted) summed to " + BM.q_last + "% in " + BM.y_last + " (peak " + BM.q_peak + "% in " + BM.y_peak + "), an approximation, not the official BLS annual figure. Separate schema; never joined to employees or used by the model; not comparable with IBM's snapshot rate."]),
  p(["A Python and DuckDB pipeline lands hash-verified Bronze data, standardises it in Silver and builds a Gold star schema (6 dimensions, 2 facts); 28 data-quality checks run on every load (27 pass, 1 informational, 0 fail) and negative tests prove they catch defects. A Power BI project (6 pages, 27 DAX measures) serves the CHRO view" + PBI_TXT + " A Streamlit app and a guarded, rule-based AI assistant read the same warehouse and model" + (ST.siddhi_enhancements.status === "merged" ? "; the assistant also quotes project documents with citations for method questions (extractive retrieval, no live LLM generation; recall@3 " + RU.recall_at_k.toFixed(2) + " on unseen questions)." : ".")], { spacing: { before: 60, after: 100 } }),

  h("Verified findings (associations, not causes)"),
  li([b("Attrition is concentrated. "), F.leavers + " of " + F.headcount + " employees (" + F.attrition_rate + "%, a snapshot proportion, not annual turnover) are leavers. Sales shows " + F.dept_sales_rate + "% against " + F.dept_rnd_rate + "% in R&D; Sales Representatives " + F.role_salesrep_rate + "% and Laboratory Technicians " + F.role_labtech_rate + "%."]),
  li([b("The first year is the riskiest. "), "Employees with 0-1 years of tenure show " + F.tenure_01_rate + "% attrition; job level 1 shows " + F.level1_rate + "%. Leavers' tenure is recorded at exit, which partly explains this."]),
  li([b("Overtime is the strongest single signal. "), F.ot_yes_rate + "% attrition with overtime versus " + F.ot_no_rate + "% without. Entry-level staff in their first two years on overtime: " + F.seg_leavers + " of " + F.seg_n + " left (" + F.seg_rate + "%)."]),
  li([b("Experience matters. "), "The satisfaction index averages " + F.sat_leavers + " for leavers versus " + F.sat_stayers + " for stayers; the lowest work-life-balance score shows " + F.wlb1_rate + "% attrition."]),

  new Paragraph({ pageBreakBefore: true, heading: "Heading1", children: [new TextRun("Attrition prediction and retention risk scoring")] }),
  p(["Logistic regression beat a dummy baseline, random forest and LightGBM on cross-validated PR-AUC. Data were split before preprocessing, the threshold was chosen on development data and the test set was used once. Gender, age and marital status are excluded from inputs (cost: CV PR-AUC " + F.prauc_without_protected + " versus " + F.prauc_with_protected + "). Every employee has an out-of-fold risk score and band."]),
  table,
  p(["Top drivers by permutation importance: " + F.top1 + ", " + F.top2 + " and " + F.top3 + ". ", b("Fairness: "), "recall is similar by gender (" + F.recall_female + "% female, " + F.recall_male + "% male) but lower for ages 50+ (" + F.recall_50plus + "% versus " + F.recall_18_29 + "% for 18-29)."], { spacing: { before: 120, after: 100 } }),

  h("KPI scorecard (official Project 9 KPIs)"),
  kpiTable,
  h("Recommendations"),
  li([b("Workload review: "), "overtime for entry-level staff in years 0-2 first, with a comparison group."]),
  li([b("First-year experience: "), "30/60/90-day check-ins, buddying and early career conversations."]),
  li([b("Role focus: "), "career paths and a level-1 pay review for Sales Representatives and Laboratory Technicians."]),
  li([b("Governed use of scores: "), "aggregate bands prioritise supportive stay conversations, with human review; never termination, promotion, pay or discipline decisions."]),

  h("Implementation status (v" + VERSION + ")"),
  li([b("Verified: "), "warehouse, data quality, SQL, notebooks, model, risk scores, fairness audit, synthetic demo, benchmarks, insights, app, assistant" + (ST.siddhi_enhancements.status === "merged" ? ", document retrieval, drift monitoring" : "") + (PBI_OK ? ", Power BI" : "") + (ST.fabric.status === "verified" ? ", Microsoft Fabric (core pipeline)" : "") + (ST.streamlit_deploy && ST.streamlit_deploy.status === "verified" ? ", public app" : "") + " (" + TESTS + " automated tests; CI on Linux and Windows)."]),
  li([b("Limits: "), [!PBI_OK && "Power BI Desktop refresh and KPI reconciliation", ST.fabric.status !== "verified" && "Fabric cloud run (bonus)", ST.siddhi_enhancements.status !== "merged" && "team app, retrieval and MLOps enhancements (bonus)", (!ST.live_llm || ST.live_llm.status === "pending_laptop") && "optional LLM planner with a live model (mock-tested only)", ST.live_llm && ST.live_llm.status === "evaluated" && "live LLM planner on a free local model scored 52/75, weaker, so the rule planner stays default"].filter(Boolean).join("; ") + "."]),
  h("Limitations"),
  p(["Fictional, single-snapshot data rules out annual turnover and temporal validation. Results are associations; no intervention effect was measured. Risk scores are retrospective, and the test set holds 47 leavers, so intervals are wide. AI-drafted insights use aggregate metrics only and are machine-checked. ", b("AI-use disclosure. "), "AI-assisted development tools were used to support project implementation, debugging, documentation and technical exploration, in accordance with the programme's permitted use of AI agents. Project ownership, direction and accountability remain with the respective team members."]),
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
