// TalentIQ final presentation (20 slides): one platform story in four acts.
// Facts: deck_data.json (executed evidence), SQL outputs, 00_Project_Management/integration_status.json, 07_PowerBI/verification.json.
// Run from repo root: npm run deck   (or: node 11_Presentation/build/build_deck.js)
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
const { execSync } = require("child_process");
// Vendored (Apache-2.0) so the deck builds from this repo alone; see vendor/README.md.
const { applyTheme } = require(path.join(__dirname, "vendor", "apply_theme.js"));

const D = JSON.parse(fs.readFileSync("11_Presentation/build/deck_data.json"));
const F = D.facts;
const OUT = "11_Presentation/TalentIQ_Final_Presentation.pptx";
const TEAM = JSON.parse(fs.readFileSync("00_Project_Management/team.json"));
const PRESENTERS = JSON.parse(fs.readFileSync("11_Presentation/build/presenters.json"));
const ST = JSON.parse(fs.readFileSync("00_Project_Management/integration_status.json"));
const VERSION = (fs.readFileSync("src/talentiq/__init__.py", "utf8").match(/__version__ = "([^"]+)"/) || [, "?"])[1];
const NAMES = TEAM.members.map(m => m.name);
const ACAD = JSON.parse(fs.readFileSync("assets/branding/academic.json"));
const LOGO_BITS = ACAD.logos.institution, LOGO_TEC = ACAD.logos.training_partner;
const BITS_AR = 777 / 1050, TEC_AR = 789 / 864;  // width / height of the supplied logos (unchanged proportions)
const PBI_DIR = "07_PowerBI/exports";
const PBI_PAGES = fs.existsSync(PBI_DIR) ? fs.readdirSync(PBI_DIR).filter(f => /^page-\d+\.png$/.test(f)).sort((a, b) => parseInt(a.match(/\d+/)) - parseInt(b.match(/\d+/))) : [];
const PBI_OK = PBI_PAGES.length > 0 && fs.existsSync("07_PowerBI/verification.json") && JSON.parse(fs.readFileSync("07_PowerBI/verification.json")).status === "verified";
const FABRIC_OK = ST.fabric.status === "verified";
const SIDDHI_MERGED = ST.siddhi_enhancements.status === "merged";
const RU = JSON.parse(fs.readFileSync("rag/retrieval_eval_unseen.json")); const RAG_UNSEEN = RU.hits + "/" + RU.questions;
const PY = process.env.PYTHON || (process.platform === "win32" ? "python" : "python3");
// Benchmark facts straight from the SQL outputs (pandas handles the quoted series titles).
const BM = JSON.parse(execSync(PY + ` -c "
import json, pandas as pd
a = pd.read_csv('04_SQL_Analytics/output/q23_jolts_annual.csv'); q = a[a.series_id == 'JTS000000000000000QUR']
u = pd.read_csv('04_SQL_Analytics/output/q21_uci_absence_duration_profile.csv').set_index('duration_band').loc['over 24 h']
print(json.dumps({'years': [int(y) for y in q.year], 'quits': [float(v) for v in q.annual_rate_pct],
  'long_records': float(u.pct_records), 'long_hours': float(u.pct_hours)}))"`).toString());
const Q = Object.fromEntries(BM.years.map((y, i) => [y, BM.quits[i]]));
const qPeakYear = BM.years[BM.quits.indexOf(Math.max(...BM.quits))];
const qLast = BM.years[BM.years.length - 1];
const PERSPECTIVES = TEAM.members.map(m => [m.name, m.background_confirmed ? m.background + (m.basis === "contributions" ? "\n(focus of her TalentIQ contributions)" : "") : "Perspective to be confirmed by Siddhi"]);

const THEME = { name: "TalentIQ", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1B2A41", lt1: "FFFFFF", dk2: "14324F", lt2: "EEF3F8", accent1: "1A9E8F", accent2: "2E6DB4", accent3: "D9822B",
            accent4: "7A5BA6", accent5: "5B6B7F", accent6: "8FB8DE", hlink: "2E6DB4", folHlink: "7A5BA6" } };
const HEX = { navy: "14324F", ink: "1B2A41", teal: "1A9E8F", blue: "2E6DB4", orange: "D9822B", purple: "7A5BA6", muted: "5B6B7F",
              grid: "E3E8EE", tint: "EEF3F8", sand: "FBE9D7", lilac: "EFEAF6", mint: "E3F4F1", pale: "CFE3F0" };
// One colour per data world, used on every slide: IBM core = teal, synthetic = orange, real benchmarks = purple.
const ACT = { "Why TalentIQ": HEX.teal, "The foundation": HEX.blue, "What we learned": HEX.orange, "From insight to action": HEX.purple };

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "TalentIQ: Workforce Intelligence & Retention Analytics";
pres.author = NAMES.slice(0, -1).join(", ") + " and " + NAMES[NAMES.length - 1];
let SLIDE_NO = 0;
const _addSlide = pres.addSlide.bind(pres);
pres.addSlide = (o) => { SLIDE_NO++; const no = SLIDE_NO; const sl = _addSlide(o); const _n = sl.addNotes.bind(sl);
  sl.addNotes = (t) => _n("Presenter (provisional, confirm in Contribution_Register.xlsx): " + (PRESENTERS[no] || "to be assigned") + ".\n\n" + t);
  return sl; };
const C = pres.SchemeColor;

pres.defineSlideMaster({ title: "DARK", background: { color: HEX.navy },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.2, w: 8.8, h: 1.2, fontSize: 40, bold: true, color: C.background1, fontFace: "Cambria", valign: "bottom", align: "left" }, text: "" } },
            { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 2.5, w: 8.8, h: 2.4, fontSize: 16, color: HEX.pale, valign: "top" }, text: "" } }] });
pres.defineSlideMaster({ title: "CONTENT", background: { color: "FFFFFF" },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.42, w: 9.0, h: 0.6, fontSize: 24, bold: true, color: C.text1, fontFace: "Cambria", valign: "middle", align: "left", margin: 0 }, text: "" } },
            { text: { text: "TalentIQ  |  " + ACAD.institution + "  \u00b7  " + ACAD.training_partner + "  |  " + ACAD.course + "  |  " + ACAD.capstone_short + "  |  Fictional IBM data", options: { x: 0.5, y: 5.28, w: 7.6, h: 0.22, fontSize: 8, color: HEX.muted, margin: 0 } } },
            { image: { x: 8.28, y: 5.19, w: 0.3 * BITS_AR, h: 0.3, path: LOGO_BITS } },
            { image: { x: 8.56, y: 5.2, w: 0.27 * TEC_AR, h: 0.27, path: LOGO_TEC } }],
  slideNumber: { x: 9.0, y: 5.28, w: 0.5, h: 0.22, fontSize: 9, color: HEX.muted, align: "right" } });

const ACTS = Object.keys(ACT);
function content(act, title, notes) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: act });
  const n = ACTS.indexOf(act) + 1;
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.08, fill: { color: ACT[act] }, line: { color: ACT[act] } });
  s.addText(("0" + n + "  " + act).toUpperCase(), { x: 0.5, y: 0.16, w: 6, h: 0.24, fontSize: 10, bold: true, color: ACT[act], charSpacing: 2, margin: 0, isTextBox: true });
  s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
}
function txt(s, text, o) { s.addText(text, Object.assign({ isTextBox: true, fontSize: 14, color: HEX.ink, valign: "top", margin: 0 }, o)); }
function card(s, x, y, w, h, fill, line) { s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill || HEX.tint }, line: { color: line || fill || HEX.tint, width: line ? 1.25 : 0.75 }, rectRadius: 0.08 }); }
function stat(s, x, y, w, big, label, color, fill) {
  card(s, x, y, w, 1.2, fill);
  txt(s, big, { x: x + 0.15, y: y + 0.1, w: w - 0.3, h: 0.6, fontSize: 28, bold: true, color: color || HEX.navy, fontFace: "Cambria" });
  txt(s, label, { x: x + 0.15, y: y + 0.7, w: w - 0.3, h: 0.45, fontSize: 11, color: HEX.muted });
}
function bullets(s, items, o) {
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
            Object.assign({ isTextBox: true, fontSize: 13, color: HEX.ink, valign: "top", paraSpaceAfter: 5, margin: 0.05 }, o));
}
function chip(s, x, y, w, label, ok) {
  const fill = ok === true ? HEX.teal : ok === false ? HEX.orange : HEX.muted;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.24, fill: { color: fill }, line: { color: fill }, rectRadius: 0.06 });
  txt(s, label, { x, y, w, h: 0.24, fontSize: 9, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
}
function seg(s, x1, y1, x2, y2, line) { s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001,
  flipH: x2 < x1, flipV: y2 < y1, line }); }
function arrow(s, x1, y1, x2, y2, color) { seg(s, x1, y1, x2, y2, { color: color || HEX.muted, width: 1.5, endArrowType: "triangle" }); }
function takeaway(s, text, color) {
  s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 4.72, w: 0.07, h: 0.42, fill: { color: color || HEX.teal }, line: { color: color || HEX.teal } });
  txt(s, text, { x: 0.7, y: 4.72, w: 8.8, h: 0.42, fontSize: 13, bold: true, color: HEX.ink, valign: "middle" });
}
const chartBase = (title, color) => ({ showTitle: true, title, titleFontSize: 12, titleColor: HEX.ink, titleFontFace: "+mn-lt", showLegend: false,
  chartColors: [color || HEX.blue], showValue: true, dataLabelFontSize: 10, dataLabelColor: HEX.ink, dataLabelFontFace: "+mn-lt", dataLabelFormatCode: "0.0",
  catAxisLabelColor: HEX.muted, valAxisLabelColor: HEX.muted, catAxisLabelFontSize: 10, valAxisLabelFontSize: 9, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  valGridLine: { color: HEX.grid, size: 0.5 }, catGridLine: { style: "none" }, barGapWidthPct: 60 });
function img(s, file, x, y, w, h) { s.addImage({ path: file, x, y, w, h, sizing: { type: "contain", w, h }, altText: path.basename(file) }); }
const FABRIC_LINE = FABRIC_OK ? "Microsoft Fabric (bonus): Bronze-Silver-Gold notebooks run in a Fabric workspace; Gold KPIs match the local build." : ST.fabric.status === "partial"
  ? "Microsoft Fabric (bonus): partially implemented; see fabric/FABRIC_RUN_LOG.md." : "Microsoft Fabric (bonus): notebooks verified locally; cloud run not yet verified.";

// ---------------- Act 1: Why TalentIQ ----------------
pres.addSection({ title: ACTS[0] });
let s = pres.addSlide({ sectionTitle: ACTS[0] });
s.background = { color: HEX.navy };
// Academic branding band: logos on white so their original colours stay true.
s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 1.05, fill: { color: "FFFFFF" }, line: { color: "FFFFFF" } });
s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 1.05, w: 10, h: 0.05, fill: { color: HEX.teal }, line: { color: HEX.teal } });
s.addImage({ path: LOGO_BITS, x: 0.5, y: 0.1, w: 0.85 * BITS_AR, h: 0.85, altText: "BITS Pilani, Dubai Campus logo" });
s.addImage({ path: LOGO_TEC, x: 9.5 - 0.78 * TEC_AR, y: 0.135, w: 0.78 * TEC_AR, h: 0.78, altText: "Tecoholic logo" });
txt(s, [{ text: ACAD.programme, options: { breakLine: true, bold: true } }, { text: ACAD.course + "  |  " + ACAD.institution + "  |  " + ACAD.training_partner }],
    { x: 1.35, y: 0.22, w: 7.3, h: 0.62, fontSize: 12, color: HEX.navy, align: "center", valign: "middle" });
txt(s, "TalentIQ", { x: 0.6, y: 1.3, w: 8.8, h: 0.85, fontSize: 44, bold: true, color: "FFFFFF", fontFace: "Cambria" });
txt(s, ACAD.project_subtitle, { x: 0.6, y: 2.12, w: 8.8, h: 0.45, fontSize: 20, color: "FFFFFF", fontFace: "Cambria" });
txt(s, "One workforce intelligence platform: from trusted HR data to supportive retention action", { x: 0.6, y: 2.58, w: 8.8, h: 0.35, fontSize: 13, italic: true, color: HEX.pale });
txt(s, ACAD.capstone, { x: 0.6, y: 3.1, w: 8.8, h: 0.32, fontSize: 13, bold: true, color: HEX.pale });
s.addShape(pres.shapes.LINE, { x: 0.6, y: 3.58, w: 8.8, h: 0, line: { color: "3A5A7A", width: 0.75 } });
txt(s, [{ text: "Submitted by", options: { breakLine: true, fontSize: 10, color: HEX.pale } }, { text: ACAD.submitted_by.join("   |   "), options: { bold: true, fontSize: 15, color: "FFFFFF" } }],
    { x: 0.6, y: 3.72, w: 5.6, h: 0.65, fontFace: "Calibri" });
txt(s, [{ text: "Under the guidance of", options: { breakLine: true, fontSize: 10, color: HEX.pale } }, { text: ACAD.instructor, options: { bold: true, fontSize: 15, color: "FFFFFF" } }],
    { x: 6.4, y: 3.72, w: 3.0, h: 0.65, align: "right" });
txt(s, ACAD.submission_date + "  |  TalentIQ v" + VERSION + "  |  " + ACAD.live_app.replace("https://", ""), { x: 0.6, y: 4.85, w: 8.8, h: 0.3, fontSize: 11, color: HEX.pale });
s.addNotes("Open with the purpose, not the technology: TalentIQ helps HR leaders understand where attrition concentrates and act supportively. Say up front that the employee data is IBM's fictional sample, so findings are about a fictional organisation.");

s = content(ACTS[0], "A familiar problem, chosen for the perspectives we bring",
  "Acknowledge that attrition prediction is a commonly explored topic. Each member introduces their own perspective in one sentence. Siddhi's card describes the focus of her TalentIQ work (retrieval, assistant, MLOps), not a job title; say it that way. Close on the philosophy: it shapes every design choice that follows.");
PERSPECTIVES.forEach((p, i) => { const x = 0.5 + i * 3.05; card(s, x, 1.25, 2.85, 2.0);
  txt(s, p[0], { x: x + 0.2, y: 1.4, w: 2.45, h: 0.4, fontSize: 15, bold: true, color: HEX.navy, fontFace: "Cambria" });
  txt(s, p[1], { x: x + 0.2, y: 1.85, w: 2.45, h: 1.3, fontSize: 13, color: TEAM.members[i].background_confirmed ? HEX.ink : HEX.muted, italic: !TEAM.members[i].background_confirmed }); });
card(s, 0.5, 3.45, 9.0, 1.15, HEX.navy);
txt(s, "Our philosophy", { x: 0.75, y: 3.55, w: 8.5, h: 0.3, fontSize: 12, color: HEX.pale });
txt(s, "Predictive analytics should help organizations understand and support their employees, not simply predict who might leave.",
    { x: 0.75, y: 3.85, w: 8.5, h: 0.65, fontSize: 17, bold: true, color: "FFFFFF", fontFace: "Cambria" });

s = content(ACTS[0], "Who will leave, and what can prevent it?",
  "Read the official success question. Explain the platform's answer in three parts: understand where risk concentrates, predict at segment level with a validated model, and act through evidence-linked hypotheses. Because the data cannot measure intervention effects, actions are proposals to pilot, not promises.");
card(s, 0.5, 1.2, 3.9, 3.35, HEX.navy);
txt(s, "Official success question", { x: 0.75, y: 1.35, w: 3.4, h: 0.3, fontSize: 12, color: HEX.pale });
txt(s, "Which employees are likely to leave, and what actions can prevent it?", { x: 0.75, y: 1.7, w: 3.4, h: 1.5, fontSize: 21, bold: true, color: "FFFFFF", fontFace: "Cambria" });
txt(s, "Exits are seen only after they happen, across fragmented HR, payroll, review, training and exit records.", { x: 0.75, y: 3.35, w: 3.4, h: 1.0, fontSize: 12, color: HEX.pale });
[["Understand", "Where does attrition concentrate, and with which factors?", HEX.teal], ["Predict", "Which segments carry the most risk, validated without leakage?", HEX.blue],
 ["Act", "Which supportive actions should be piloted, under governance?", HEX.purple]].forEach((r, i) => { const y = 1.2 + i * 1.15;
  card(s, 4.7, y, 4.8, 1.0); s.addShape(pres.shapes.RECTANGLE, { x: 4.7, y, w: 0.09, h: 1.0, fill: { color: r[2] }, line: { color: r[2] } });
  txt(s, r[0], { x: 4.95, y: y + 0.1, w: 4.4, h: 0.35, fontSize: 16, bold: true, color: r[2], fontFace: "Cambria" });
  txt(s, r[1], { x: 4.95, y: y + 0.48, w: 4.4, h: 0.45, fontSize: 13 }); });
takeaway(s, "TalentIQ answers \"who\" at segment level and \"what\" as testable, supportive actions.", HEX.teal);

s = content(ACTS[0], "TalentIQ at a glance: one platform, four layers",
  "This is the map for the rest of the talk. Data flows left to right through one governed warehouse; every experience (dashboard, app, assistant) reads the same Gold tables, so their figures reconcile. We verify that rather than assume it: Power BI values were checked against SQL (11/11), and a dashboard that is not refreshed after a rebuild could lag. Status chips show what is verified today. Governance runs underneath everything.");
const layers = [["Foundation", ["3 data categories, kept separate", "Hash-verified ingestion", "Medallion warehouse", "28 data-quality checks"], HEX.blue, [["Verified", true]]],
                ["Intelligence", ["SQL workforce analytics", "Attrition model + risk bands", "Grounded AI insights"], HEX.teal, [["Verified", true]]],
                ["Experiences", ["Power BI CHRO dashboard", "Streamlit web app", SIDDHI_MERGED ? "Guarded assistant with cited answers" : "Guarded AI assistant"], HEX.orange, [[PBI_OK ? "Power BI verified" : "Power BI pending", PBI_OK], ["App verified", true]]],
                ["Action", ["Evidence-linked recommendations", "Pilots with comparison groups", "Roadmap"], HEX.purple, [["Proposed", null]]]];
layers.forEach((l, i) => { const x = 0.5 + i * 2.3;
  card(s, x, 1.2, 2.05, 2.75, "FFFFFF", l[2]);
  txt(s, l[0], { x: x + 0.15, y: 1.3, w: 1.75, h: 0.4, fontSize: 16, bold: true, color: l[2], fontFace: "Cambria" });
  bullets(s, l[1], { x: x + 0.1, y: 1.72, w: 1.9, h: 1.6, fontSize: 11, paraSpaceAfter: 3 });
  l[3].forEach((c, k) => chip(s, x + 0.15, 3.35 + k * 0.28, 1.75, c[0], c[1]));
  if (i < 3) arrow(s, x + 2.07, 2.55, x + 2.28, 2.55, HEX.muted); });
card(s, 0.5, 4.08, 8.95, 0.5, HEX.navy);
txt(s, "Governance and reproducibility: licensed data, fairness audit, prohibited uses, one-command rebuild, CI on Linux and Windows",
    { x: 0.7, y: 4.08, w: 8.6, h: 0.5, fontSize: 12, bold: true, color: "FFFFFF", valign: "middle" });
takeaway(s, "Every view of the workforce is built from one governed warehouse.", HEX.teal);

// ---------------- Act 2: The foundation ----------------
pres.addSection({ title: ACTS[1] });
s = content(ACTS[1], "Three data categories, three purposes, never mixed",
  "Introduce each data category by its purpose (one fictional core dataset, one synthetic module, two real public benchmark sources). IBM HR Analytics is the core: fictional employees created by IBM data scientists, used for every KPI, finding and the model. The training-effectiveness module is synthetic, generated by us, because IBM records training counts but no outcomes. UCI Absenteeism and BLS JOLTS are real public data, used only as external context: they describe different people, so they are never joined to IBM employees and never enter the model. Separate schemas, checks and tests enforce this.");
const ds = [["IBM HR Analytics", "CORE  |  fictional", HEX.teal, HEX.mint, ["1,470 employees, 35 fields, one undated snapshot", "Created by IBM data scientists; ODbL 1.0", "SHA-256 verified against IBM's copy"], "Used for: every KPI, finding and the model"],
            ["Training outcomes demo", "SYNTHETIC  |  generated by us", HEX.orange, HEX.sand, [D.td.enrolments.toLocaleString("en-US") + " enrolments, 8 programmes (seed 2068)", "Only real input: each employee's training count", "Own schema; labelled everywhere"], "Used for: showing the training KPI only"],
            ["UCI Absenteeism + BLS JOLTS", "EXTERNAL  |  real", HEX.purple, HEX.lilac, ["UCI: 740 absence records, Brazil 2007-2010, CC BY 4.0, health fields removed", "JOLTS: 7 U.S. turnover series, 2015-2026, public domain"], "Used for: real-world context only"]];
ds.forEach((d, i) => { const x = 0.5 + i * 3.05; card(s, x, 1.2, 2.85, 3.35, d[3]);
  txt(s, d[1], { x: x + 0.15, y: 1.3, w: 2.55, h: 0.25, fontSize: 9, bold: true, color: d[2], charSpacing: 1 });
  txt(s, d[0], { x: x + 0.15, y: 1.55, w: 2.55, h: 0.45, fontSize: 15, bold: true, color: HEX.ink, fontFace: "Cambria" });
  bullets(s, d[4], { x: x + 0.1, y: 2.05, w: 2.65, h: 1.75, fontSize: 11, paraSpaceAfter: 3 });
  txt(s, d[5], { x: x + 0.15, y: 3.95, w: 2.55, h: 0.5, fontSize: 11, bold: true, color: d[2] }); });
takeaway(s, "Separate schemas, checks and tests keep fictional, synthetic and real data from ever being combined.", HEX.blue);

s = content(ACTS[1], "Architecture: one warehouse feeds every experience",
  "Walk left to right. Sources enter through a hash gate; Bronze keeps raw extracts with batch IDs; Silver types, decodes and must pass the data-quality gate; Gold holds the star schema, with the synthetic demo and external benchmarks in their own schemas. SQL, the model and the insights engine read Gold; Power BI, the app and the assistant read the same tables. Fabric status: " + FABRIC_LINE + " The detailed diagram is in 03_Data_Modelling/diagrams/01_architecture.svg.");
const colX = [0.5, 2.85, 5.3, 7.6], colW = [2.05, 2.15, 2.0, 1.9];
["Sources", "Warehouse (DuckDB + Parquet)", "Intelligence", "Experiences"].forEach((h, i) => txt(s, h, { x: colX[i], y: 1.12, w: colW[i], h: 0.3, fontSize: 11, bold: true, color: HEX.muted }));
const box = (x, y, w, h, t, fill, line, fs) => { card(s, x, y, w, h, fill, line); txt(s, t, { x: x + 0.08, y, w: w - 0.16, h, fontSize: fs || 11, align: "center", valign: "middle", bold: true }); };
box(colX[0], 1.5, colW[0], 0.62, "IBM HR file\n(SHA-256 gate)", HEX.mint, HEX.teal);
box(colX[0], 2.3, colW[0], 0.62, "Synthetic generator\n(seed 2068)", HEX.sand, HEX.orange);
box(colX[0], 3.1, colW[0], 0.62, "UCI + BLS downloads\n(minimised)", HEX.lilac, HEX.purple);
box(colX[1], 1.5, colW[1], 0.45, "Bronze: raw extracts", HEX.tint);
box(colX[1], 2.05, colW[1], 0.45, "Silver: typed, DQ gate", HEX.tint);
box(colX[1], 2.6, colW[1], 0.45, "Gold: star schema", HEX.mint, HEX.teal);
box(colX[1], 3.15, colW[1], 0.27, "demo schema", HEX.sand, HEX.orange, 10);
box(colX[1], 3.47, colW[1], 0.27, "benchmark schema", HEX.lilac, HEX.purple, 10);
box(colX[2], 1.5, colW[2], 0.62, "SQL analytics\n(20 + 8 benchmark queries)", HEX.tint);
box(colX[2], 2.3, colW[2], 0.62, "Attrition model\n+ risk bands", HEX.tint);
box(colX[2], 3.1, colW[2], 0.62, "Grounded\ninsights engine", HEX.tint);
box(colX[3], 1.5, colW[3], 0.62, "Power BI\nCHRO dashboard", HEX.tint);
box(colX[3], 2.3, colW[3], 0.62, "Streamlit\nweb app", HEX.tint);
box(colX[3], 3.1, colW[3], 0.62, SIDDHI_MERGED ? "AI assistant +\ncited doc search" : "AI workforce\nassistant", HEX.tint);
[1.81, 2.61, 3.41].forEach(y => arrow(s, colX[0] + colW[0] + 0.03, y, colX[1] - 0.04, y));
[1.81, 2.61, 3.41].forEach(y => arrow(s, colX[1] + colW[1] + 0.03, 2.6, colX[2] - 0.04, y));
[1.81, 2.61, 3.41].forEach(y => arrow(s, colX[2] + colW[2] + 0.03, y, colX[3] - 0.04, y));
txt(s, "Python 3.13, DuckDB, Parquet, scikit-learn, Power BI (PBIP), Streamlit. One command rebuilds everything: python run_all.py. " + FABRIC_LINE,
    { x: 0.5, y: 3.9, w: 9.0, h: 0.7, fontSize: 11, color: HEX.muted });
takeaway(s, "One warehouse, many consumers: figures reconcile across dashboard, app and model.", HEX.blue);

s = content(ACTS[1], "Data flow: every number is traceable from source to screen",
  "Trace one field end to end, for example OverTime: it arrives in the HRMS extract in Bronze, is trimmed and validated in Silver, becomes part of the work-pattern dimension in Gold, and is then used by DAX measures, the app and the model. The two side branches show why the other datasets cannot contaminate the core: they land in their own schemas. The detailed diagram is in 03_Data_Modelling/diagrams/02_data_flow.svg.");
const flow = [["Raw", "1 IBM file\nhash verified"], ["Bronze", "6 source extracts\n1,470 rows each"], ["Silver", "typed, decoded\n27 checks pass"],
              ["Gold", "6 dimensions\n2 facts"], ["Use", "SQL, model, BI,\napp, assistant"]];
flow.forEach((f, i) => { const x = 0.5 + i * 1.86;
  card(s, x, 1.3, 1.6, 1.3, i == 3 ? HEX.mint : HEX.tint, i == 3 ? HEX.teal : null);
  txt(s, f[0], { x, y: 1.38, w: 1.6, h: 0.38, fontSize: 16, bold: true, color: HEX.navy, align: "center", fontFace: "Cambria" });
  txt(s, f[1], { x: x + 0.05, y: 1.8, w: 1.5, h: 0.7, fontSize: 11, align: "center" });
  if (i < 4) arrow(s, x + 1.62, 1.95, x + 1.84, 1.95, HEX.navy); });
card(s, 0.5, 2.85, 4.4, 0.75, HEX.sand);
txt(s, [{ text: "Synthetic branch: ", options: { bold: true, color: HEX.orange } }, { text: "real training counts seed generated outcomes, which land in the demo schema only." }],
    { x: 0.65, y: 2.9, w: 4.1, h: 0.65, fontSize: 11, valign: "middle" });
card(s, 5.1, 2.85, 4.4, 0.75, HEX.lilac);
txt(s, [{ text: "Benchmark branch: ", options: { bold: true, color: HEX.purple } }, { text: "UCI minimised and JOLTS extracted, hash-checked, into the benchmark schema." }],
    { x: 5.25, y: 2.9, w: 4.1, h: 0.65, fontSize: 11, valign: "middle" });
txt(s, [{ text: "Example: ", options: { bold: true } }, { text: "OverTime  >  Bronze HRMS extract  >  Silver validated  >  Gold work-pattern dimension  >  DAX measure, app filter, model feature" }],
    { x: 0.5, y: 3.8, w: 9.0, h: 0.6, fontSize: 12, color: HEX.muted });
takeaway(s, "Provenance is preserved at every step, so every figure on screen can be traced back to its source.", HEX.blue);

s = content(ACTS[1], "Data quality: 28 checks, zero failures",
  "A check that has only ever passed proves little, so negative tests inject defects and confirm each check fails. Mention what was handled: three constant columns dropped, three undocumented pay-rate fields excluded, coded values decoded. The synthetic module adds 7 checks and the benchmarks 14 more.");
card(s, 0.5, 1.2, 3.0, 3.35, HEX.navy);
txt(s, "27 / 27", { x: 0.7, y: 1.45, w: 2.6, h: 0.85, fontSize: 44, bold: true, color: "FFFFFF", fontFace: "Cambria" });
txt(s, "checks passed, 0 failed, plus 1 informational profile", { x: 0.7, y: 2.35, w: 2.6, h: 0.7, fontSize: 13, color: HEX.pale });
txt(s, "+7 synthetic-module checks\n+14 external-benchmark checks", { x: 0.7, y: 3.25, w: 2.6, h: 0.8, fontSize: 12, color: HEX.pale });
bullets(s, ["Reconciliation: row counts across layers; leavers and payroll totals equal in Silver and Gold",
            "Uniqueness, nulls, allowed values and ranges on every field",
            "Tenure logic: role, manager and promotion years never exceed company tenure",
            "Referential integrity of every fact key",
            "Negative tests: injected defects are caught",
            "Handled: 3 constant columns dropped; 3 undocumented rate fields excluded"], { x: 3.8, y: 1.2, w: 5.7, h: 3.35, fontSize: 13 });
takeaway(s, "Insight is only as trustworthy as the data under it.", HEX.blue);

s = content(ACTS[1], "A star schema at the grain HR thinks in",
  "Grain: one row per employee in the snapshot. There is no date dimension because the source has no dates; inventing them would fabricate history. The retention-risk fact shares the conformed dimensions, so one slicer filters both workforce and risk. The synthetic demo tables live in their own schema and link only to employee and department.");
const dims = [["dim_employee", 0.5, 1.2], ["dim_department", 0.5, 2.3], ["dim_job_role", 0.5, 3.4], ["dim_job_level", 4.65, 1.2], ["dim_tenure_band", 4.65, 2.3], ["dim_work_pattern", 4.65, 3.4]];
const facts = [["fact_workforce_snapshot", 2.55, 1.55], ["fact_retention_risk", 2.55, 2.95]];
dims.forEach(d => facts.forEach(f => seg(s, d[1] < 2 ? d[1] + 1.8 : d[1], d[2] + 0.3, d[1] < 2 ? f[1] : f[1] + 1.95, f[2] + 0.35, { color: "B8C4D2", width: 1 })));
dims.forEach(d => { card(s, d[1], d[2], 1.8, 0.6, HEX.tint, HEX.blue); txt(s, d[0], { x: d[1], y: d[2], w: 1.8, h: 0.6, fontSize: 11, bold: true, align: "center", valign: "middle", color: HEX.navy }); });
facts.forEach(f => { card(s, f[1], f[2], 1.95, 0.7, HEX.mint, HEX.teal); txt(s, f[0] + "\n1 row per employee", { x: f[1], y: f[2], w: 1.95, h: 0.7, fontSize: 10, bold: true, align: "center", valign: "middle", color: HEX.ink }); });
txt(s, "Detailed schema with every column: 03_Data_Modelling/diagrams/03_star_schema.svg", { x: 0.5, y: 4.1, w: 6.0, h: 0.3, fontSize: 10, color: HEX.muted });
txt(s, "gold (IBM, fictional)", { x: 6.75, y: 1.2, w: 2.75, h: 0.3, fontSize: 13, bold: true, color: HEX.teal });
bullets(s, ["6 dimensions incl. junk work-pattern", "2 facts: workforce snapshot and retention risk", "No date dimension: no dates in the source"], { x: 6.75, y: 1.5, w: 2.75, h: 1.4, fontSize: 11 });
txt(s, "demo (SYNTHETIC)", { x: 6.75, y: 2.95, w: 2.75, h: 0.3, fontSize: 13, bold: true, color: HEX.orange });
bullets(s, ["8 programmes, " + D.td.enrolments.toLocaleString("en-US") + " enrolments", "Links to employee and department only"], { x: 6.75, y: 3.25, w: 2.75, h: 0.8, fontSize: 11 });
txt(s, "benchmark (real): separate, no IBM keys", { x: 6.75, y: 4.05, w: 2.75, h: 0.5, fontSize: 11, bold: true, color: HEX.purple });
takeaway(s, "Conformed dimensions let one filter drive both workforce facts and risk scores.", HEX.blue);

// ---------------- Act 3: What we learned ----------------
pres.addSection({ title: ACTS[2] });
s = content(ACTS[2], "Attrition peaks in the first year and at entry level",
  "0 to 1 year of tenure shows " + F.tenure_01_rate + "% attrition against " + F.tenure_20_rate + "% at 20 or more years; job level 1 shows " + F.level1_rate + "%. Caveat: leavers' tenure is recorded at exit, which partly explains the tenure pattern. These are associations in a fictional snapshot, not causes.");
s.addChart(pres.charts.BAR, [{ name: "Attrition %", labels: D.tenure.map(r => r[0]), values: D.tenure.map(r => r[1]) }],
  Object.assign(chartBase("Attrition rate by years at company (%)", HEX.teal), { x: 0.5, y: 1.15, w: 4.4, h: 3.45, barDir: "col" }));
s.addChart(pres.charts.BAR, [{ name: "Attrition %", labels: D.level.map(r => "Level " + r[0]), values: D.level.map(r => r[1]) }],
  Object.assign(chartBase("Attrition rate by job level (%)", HEX.blue), { x: 5.1, y: 1.15, w: 4.4, h: 3.45, barDir: "col" }));
takeaway(s, "Attrition is " + F.tenure_01_rate + "% among employees with up to one year at the company: early experience matters most.", HEX.orange);

s = content(ACTS[2], "Workload and role concentrate attrition",
  "Overtime is the strongest single association: " + F.ot_yes_rate + "% with overtime against " + F.ot_no_rate + "% without. The highest-rate segment is entry-level staff in their first two years on overtime: " + F.seg_leavers + " of " + F.seg_n + " left. Sales Representatives and Laboratory Technicians stand out by role. Associations, not causes.");
stat(s, 0.5, 1.12, 2.3, F.ot_yes_rate + "%", "attrition with overtime vs " + F.ot_no_rate + "% without", HEX.orange);
stat(s, 0.5, 2.3, 2.3, F.seg_rate + "%", "entry level, 0-2 years, overtime (" + F.seg_leavers + " of " + F.seg_n + ")", HEX.orange);
stat(s, 0.5, 3.48, 2.3, F.sat_leavers, "satisfaction index of leavers (stayers " + F.sat_stayers + ")", HEX.navy);
const roles = D.role.slice().reverse();
s.addChart(pres.charts.BAR, [{ name: "Attrition %", labels: roles.map(r => r[0]), values: roles.map(r => r[1]) }],
  Object.assign(chartBase("Attrition rate by job role (%)", HEX.blue), { x: 3.05, y: 1.1, w: 6.45, h: 3.5, barDir: "bar" }));
takeaway(s, "Sustained overtime early in a career is the clearest pattern to act on.", HEX.orange);

s = content(ACTS[2], "Training effectiveness: an honest gap",
  "The IBM data records how often people trained, not what they learned, so observed training effectiveness is not measurable and we say so. To show the KPI pipeline we built a reproducible SYNTHETIC module: enrolment counts equal the real participation; outcomes are generated without attrition data and are never used by the model or presented as evidence.");
card(s, 0.5, 1.15, 3.2, 1.55, HEX.navy);
txt(s, "Observed IBM data", { x: 0.7, y: 1.25, w: 2.9, h: 0.3, fontSize: 12, color: HEX.pale });
txt(s, "Not measurable", { x: 0.7, y: 1.55, w: 2.9, h: 0.5, fontSize: 22, bold: true, color: "FFFFFF", fontFace: "Cambria" });
txt(s, "Participation only: " + F.avg_trainings + " sessions per employee", { x: 0.7, y: 2.1, w: 2.9, h: 0.5, fontSize: 12, color: HEX.pale });
card(s, 0.5, 2.85, 3.2, 1.75, HEX.sand);
txt(s, "SYNTHETIC DEMO (not evidence)", { x: 0.7, y: 2.95, w: 2.9, h: 0.3, fontSize: 11, bold: true, color: HEX.orange });
txt(s, [{ text: D.td.completion_rate_pct.toFixed(1) + "% completion", options: { breakLine: true } }, { text: D.td.pass_rate_pct_of_completers.toFixed(1) + "% pass rate", options: { breakLine: true } },
        { text: D.td.avg_learning_gain.toFixed(1) + " pts average learning gain" }], { x: 0.7, y: 3.3, w: 2.9, h: 1.2, fontSize: 14, bold: true });
const tdp = D.tdp.slice().reverse();
s.addChart(pres.charts.BAR, [{ name: "Gain", labels: tdp.map(r => r[0]), values: tdp.map(r => r[1]) }],
  Object.assign(chartBase("[SYNTHETIC] Average learning gain by programme (points)", HEX.orange), { x: 3.95, y: 1.1, w: 5.55, h: 3.5, barDir: "bar" }));
takeaway(s, "Capture training outcomes and this KPI becomes real: the pipeline is ready.", HEX.orange);

s = content(ACTS[2], "Context: turnover moves with the market",
  "These are real public data, shown for context only. BLS JOLTS: U.S. total-nonfarm quits, summed over the 12 monthly rates (an approximation of the annual rate; BLS publishes official annual figures). UCI: one Brazilian courier company, 2007 to 2010. Neither is comparable with IBM's " + F.attrition_rate + "%, which is a snapshot share in a fictional firm, and neither is joined to employees or used by the model. Sources: U.S. Bureau of Labor Statistics; UCI Machine Learning Repository (CC BY 4.0).");
s.addChart(pres.charts.BAR, [{ name: "Quits", labels: BM.years.map(String), values: BM.quits }],
  Object.assign(chartBase("U.S. quits, sum of monthly rates (%) [BLS JOLTS]", HEX.purple), { x: 0.5, y: 1.1, w: 5.6, h: 3.5, barDir: "col" }));
card(s, 6.35, 1.15, 3.15, 1.65, HEX.lilac);
txt(s, BM.long_hours.toFixed(1) + "%", { x: 6.5, y: 1.22, w: 2.9, h: 0.6, fontSize: 30, bold: true, color: HEX.purple, fontFace: "Cambria" });
txt(s, "of absence hours came from absences over 24 hours, only " + BM.long_records.toFixed(1) + "% of records [UCI]", { x: 6.5, y: 1.85, w: 2.9, h: 0.9, fontSize: 11, color: HEX.muted });
card(s, 6.35, 2.95, 3.15, 1.65, HEX.tint);
txt(s, "Context, not comparison", { x: 6.5, y: 3.02, w: 2.9, h: 0.3, fontSize: 12, bold: true, color: HEX.navy });
txt(s, "IBM's " + F.attrition_rate + "% is a snapshot share in a fictional company, not an annual rate. Benchmarks are never joined to employees or used by the model.",
    { x: 6.5, y: 3.35, w: 2.9, h: 1.2, fontSize: 11 });
takeaway(s, "U.S. quits peaked in " + qPeakYear + " (" + Q[qPeakYear] + ") and eased to " + Q[qLast] + " in " + qLast + ": retention plans must expect external pressure.", HEX.purple);

// ---------------- Act 4: From insight to action ----------------
pres.addSection({ title: ACTS[3] });
s = content(ACTS[3], "A transparent model that beats its baselines",
  "Method first: split before any preprocessing, all transforms inside pipelines fitted on training folds, four models compared by 5-fold cross-validated PR-AUC, the threshold chosen on out-of-fold development predictions, and the held-out test set used once. Logistic regression won on PR-AUC and calibration and is interpretable. Accuracy is not the metric: predicting that nobody leaves scores 84%. Gender, age and marital status are excluded from inputs and used only for the fairness audit.");
const steps = [["Split first", "80/20 stratified; test used once"], ["Pipelines", "fitted on training folds only"], ["Compare 4 models", "by 5-fold CV PR-AUC"],
               ["Threshold", "chosen on out-of-fold data"], ["Audit", "calibration, importance, fairness"]];
steps.forEach((st, i) => { const y = 1.15 + i * 0.68;
  s.addShape(pres.shapes.OVAL, { x: 0.5, y: y + 0.06, w: 0.42, h: 0.42, fill: { color: HEX.purple }, line: { color: HEX.purple } });
  txt(s, String(i + 1), { x: 0.5, y: y + 0.06, w: 0.42, h: 0.42, fontSize: 13, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
  txt(s, st[0], { x: 1.05, y, w: 3.2, h: 0.28, fontSize: 13, bold: true });
  txt(s, st[1], { x: 1.05, y: y + 0.28, w: 3.2, h: 0.28, fontSize: 11, color: HEX.muted }); });
stat(s, 4.55, 1.15, 2.4, F.test_auc, "held-out ROC-AUC (95% CI " + F.auc_ci_lo + " to " + F.auc_ci_hi + ")", HEX.navy);
stat(s, 7.1, 1.15, 2.4, F.test_prauc, "held-out PR-AUC vs " + F.baseline_prauc + " baseline", HEX.navy);
stat(s, 4.55, 2.5, 2.4, F.test_recall + "%", "of leavers found (" + F.test_tp + " of " + F.test_pos + ") at threshold " + F.thr_f2, HEX.teal);
stat(s, 7.1, 2.5, 2.4, F.test_precision + "%", "precision at threshold " + F.thr_f2, HEX.teal);
txt(s, "CV PR-AUC: logistic " + D.cv.find(r => /Logistic/.test(r[0]))[1].toFixed(3) + ", LightGBM " + D.cv.find(r => /LightGBM|boost/i.test(r[0]))[1].toFixed(3) + ", random forest " + D.cv.find(r => /forest/i.test(r[0]))[1].toFixed(3) + ", dummy " + D.cv.find(r => /Dummy/.test(r[0]))[1].toFixed(3) + ". Protected attributes excluded (cost: " + F.prauc_with_protected + " to " + F.prauc_without_protected + ").",
    { x: 4.55, y: 3.85, w: 4.95, h: 0.75, fontSize: 11, color: HEX.muted });
takeaway(s, "Held-out test used once; model chosen by cross-validation; risk scores are retrospective out-of-fold.", HEX.purple);

s = content(ACTS[3], "Risk bands focus support, with known limits",
  "Every employee has an out-of-fold risk score, so no one is scored by a model that saw them. The High band holds " + F.high_pct_workforce + "% of the workforce but " + F.high_share_leavers + "% of leavers, with " + F.high_obs + "% observed attrition against " + F.low_obs + "% in Low. Overtime is the top driver by permutation importance. Known gap, stated openly: recall for employees aged 50 and over is " + F.recall_50plus + "% against " + F.recall_18_29 + "% for 18 to 29. Scores are retrospective, for aggregate planning only.");
s.addChart(pres.charts.BAR, [{ name: "Observed attrition %", labels: D.bands.map(r => r[0] + " (n=" + r[1] + ")"), values: D.bands.map(r => r[2]) }],
  Object.assign(chartBase("Observed attrition by risk band (%)", HEX.orange), { x: 0.5, y: 1.1, w: 4.3, h: 3.0, barDir: "col" }));
const imp = D.imp.slice().reverse();
s.addChart(pres.charts.BAR, [{ name: "Importance", labels: imp.map(r => r[0].replace(/_/g, " ")), values: imp.map(r => r[1]) }],
  Object.assign(chartBase("Permutation importance (drop in PR-AUC, test)", HEX.blue), { x: 5.0, y: 1.1, w: 4.5, h: 3.0, barDir: "bar", dataLabelFormatCode: "0.00" }));
card(s, 0.5, 4.15, 9.0, 0.48, HEX.sand);
txt(s, "Fairness gap disclosed: recall " + F.recall_50plus + "% for ages 50+ vs " + F.recall_18_29 + "% for 18-29. Scores never decide who receives support.", { x: 0.65, y: 4.15, w: 8.7, h: 0.48, fontSize: 12, valign: "middle", bold: true, color: HEX.ink });
takeaway(s, "The High band holds " + F.high_share_leavers + "% of leavers in " + F.high_pct_workforce + "% of the workforce.", HEX.purple);

s = content(ACTS[3], "The CHRO dashboard: the platform's view for HR leaders",
  PBI_OK ? "Live demo from Power BI Desktop. The report reads the same Gold tables as SQL, and its headline KPIs were reconciled against SQL by tools/verify_powerbi_export.py (see 07_PowerBI/verification.json). Show a slicer filtering both workforce and risk, and the governance text on the risk page."
         : "State the status plainly: the Power BI project (6 pages, 27 measures) is built and schema-valid, but its Desktop refresh and KPI reconciliation are not yet verified, so do not quote dashboard figures as reconciled. Use the SQL figures on the other slides.");
if (PBI_PAGES.length) {
  [0, 4].forEach((k, i) => { if (PBI_PAGES[k]) img(s, path.join(PBI_DIR, PBI_PAGES[k]), 0.5 + i * 4.6, 1.15, 4.4, 2.75); });
  txt(s, PBI_OK ? "Exported from Power BI Desktop. KPIs reconciled with SQL: headcount 1,470; leavers 237; attrition " + F.attrition_rate + "%."
                : "Exports received; KPI reconciliation not yet verified.", { x: 0.5, y: 4.0, w: 9.0, h: 0.5, fontSize: 12, color: HEX.muted });
} else {
  const pages = ["Executive Workforce Overview", "Attrition Intelligence", "Compensation & Career Growth", "Employee Experience & Development", "Predictive Retention Intelligence", "Training Effectiveness (Synthetic)"];
  pages.forEach((p, i) => { const x = 0.5 + (i % 2) * 2.75, y = 1.15 + Math.floor(i / 2) * 1.08; card(s, x, y, 2.6, 0.95, i == 5 ? HEX.sand : HEX.tint);
    txt(s, String(i + 1), { x: x + 0.12, y: y + 0.1, w: 0.4, h: 0.4, fontSize: 18, bold: true, color: i == 5 ? HEX.orange : HEX.teal, fontFace: "Cambria" });
    txt(s, p, { x: x + 0.5, y: y + 0.1, w: 2.0, h: 0.75, fontSize: 12, bold: true }); });
  card(s, 6.15, 1.15, 3.35, 3.11, "FFFFFF", HEX.orange);
  chip(s, 6.3, 1.27, 2.0, "Verification pending", false);
  bullets(s, ["Power BI project (PBIP): 10 tables, 15 relationships, 27 DAX measures", "Slicers: department, level band, overtime, tenure band",
              "Reconciliation targets from SQL: 1,470 employees, 237 leavers, " + F.attrition_rate + "%"], { x: 6.25, y: 1.62, w: 3.15, h: 2.6, fontSize: 11 });
}
takeaway(s, PBI_OK ? "Same warehouse, same numbers: the dashboard agrees with SQL." : "Built on the same warehouse; Desktop reconciliation is the last open check.", HEX.purple);

s = content(ACTS[3], "Self-service: web app and guarded assistant",
  "The app reads the same warehouse and saved model; nothing is hard-coded. The assistant answers only through whitelisted, read-only tools with numeric validation. It is rule-based by default, not generative AI; an optional LLM planner exists but is off by default; tested live on 5 Dec with a free local model it scored 52/75, so it stays off. Quote the original unseen evaluation as the generalisation result: " + D.as.holdout_recorded_before_fixes.v1 + " and " + D.as.holdout_recorded_before_fixes.v2 + " on the two hold-out sets, first run, before fixes. After fixes the development bank (" + D.as.passed + "/" + D.as.questions + ") and both hold-outs pass in full, but that is a regression check on questions no longer unseen. " + ST.siddhi_enhancements.text);
img(s, "13_Portfolio/screenshots/app/hero/01_executive_overview.png", 0.5, 1.15, 4.4, 2.6);
img(s, SIDDHI_MERGED ? "13_Portfolio/screenshots/app/10_assistant_docs_answer.png" : "13_Portfolio/screenshots/app/hero/07_ai_assistant.png", 5.1, 1.15, 4.4, 2.6);
txt(s, "Web app: 8 modules on the Gold warehouse and saved model; filters, drill-downs, downloads, hypothetical-profile explorer." + (ST.streamlit_deploy && ST.streamlit_deploy.status === "verified" ? " Live: talentiq-capstone.streamlit.app" : ""), { x: 0.5, y: 3.85, w: 4.4, h: 0.75, fontSize: 11 });
txt(s, SIDDHI_MERGED ? "Assistant: rule-based planner, whitelisted read-only tools, numeric validation; quotes project documents with citations for method and policy questions (extractive retrieval, no LLM generation; " + RAG_UNSEEN + " on unseen questions)." : "Assistant: rule-based planner, whitelisted read-only tools, numeric validation. Unseen hold-outs " + D.as.holdout_recorded_before_fixes.v1 + " and " + D.as.holdout_recorded_before_fixes.v2 + " before fixes.", { x: 5.1, y: 3.85, w: 4.4, h: 0.75, fontSize: 11 });
takeaway(s, "HR teams can explore the same trusted numbers without writing SQL.", HEX.purple);

s = content(ACTS[3], "Responsible by design: grounded AI and clear governance",
  "AI-drafted insights use aggregate facts only; every number is bound to a verified metric and a validator blocks untraceable numbers and causal wording. Show a refused question such as 'Will a 10% raise reduce attrition?'. Governance: licensed data with provenance, model card, fairness audit, human review, and explicit prohibited uses. AI assistance in building TalentIQ is disclosed.");
card(s, 0.5, 1.15, 4.35, 3.45, HEX.mint);
txt(s, "Grounded AI insights", { x: 0.7, y: 1.28, w: 4.0, h: 0.4, fontSize: 17, bold: true, color: HEX.teal, fontFace: "Cambria" });
bullets(s, ["13 insights typed Observed, Prediction or Recommendation", "Every number bound to a verified fact; untraceable numbers and causal wording blocked",
            "Refuses causal, individual and market-pay questions", "No employee-level data sent to any AI service"], { x: 0.7, y: 1.75, w: 4.0, h: 2.8, fontSize: 12 });
card(s, 5.15, 1.15, 4.35, 3.45, HEX.tint);
txt(s, "Governance", { x: 5.35, y: 1.28, w: 4.0, h: 0.4, fontSize: 17, bold: true, color: HEX.navy, fontFace: "Cambria" });
bullets(s, ["Licensed data, hash-verified provenance, lineage, source-to-target map", "Model card, fairness audit, human review",
            "Prohibited: termination, promotion, pay, discipline or surveillance decisions from scores", "AI assistance disclosed"], { x: 5.35, y: 1.75, w: 4.0, h: 2.8, fontSize: 12 });
takeaway(s, "Risk scores start supportive conversations; they never make decisions about people.", HEX.purple);

s = content(ACTS[3], "Recommendations, status and roadmap",
  "Each action is a hypothesis to pilot with a comparison group, not a promised saving. On the right, read the status exactly as shown: verified items have executed evidence; pending items are not claimed. Fabric is a bonus: " + FABRIC_LINE);
const recs = [["Workload review", "Entry-level staff in years 0-2 on sustained overtime first"], ["First-year experience", "30/60/90-day check-ins, buddying, early career talks"],
              ["Role focus", "Sales Representatives, Laboratory Technicians: pathways, level-1 pay review"], ["Governed scores", "Aggregate bands for stay conversations, with human review"]];
recs.forEach((r, i) => { const x = 0.5 + (i % 2) * 2.7, y = 1.15 + Math.floor(i / 2) * 1.75; card(s, x, y, 2.55, 1.6, HEX.mint);
  txt(s, r[0], { x: x + 0.15, y: y + 0.12, w: 2.25, h: 0.4, fontSize: 14, bold: true, color: HEX.teal, fontFace: "Cambria" });
  txt(s, r[1], { x: x + 0.15, y: y + 0.55, w: 2.25, h: 1.0, fontSize: 11 }); });
const pending = [!PBI_OK && "Power BI Desktop verification", !FABRIC_OK && "Fabric cloud run (bonus)", (!ST.live_llm || ST.live_llm.status === "pending_laptop") && "Live LLM planner (mock-tested only)", !SIDDHI_MERGED && "Team app/AI/MLOps enhancements", ST.live_llm && ST.live_llm.status === "evaluated" && "Live LLM planner: tested locally, 52/75, so the rule planner stays default", FABRIC_OK && "Fabric: core pipeline only (no risk, benchmark or Power BI tables)"].filter(Boolean);
const road = [["Verified in v" + VERSION, "Warehouse, 28 checks, SQL, model, risk bands, insights, app, assistant, benchmarks, CI" + (SIDDHI_MERGED ? ", doc retrieval, drift monitor" : "") + (PBI_OK ? ", Power BI" : "") + (ST.streamlit_deploy && ST.streamlit_deploy.status === "verified" ? ", public app" : "") + (FABRIC_OK ? ", Fabric" : ""), HEX.navy, "FFFFFF", HEX.pale],
              ["Limits and not yet verified", pending.length ? pending.join("; ") : "None", HEX.sand, HEX.orange, HEX.ink],
              ["Future v2.0", "Dated data, survival analysis, monitoring on new data, intervention evaluation", HEX.tint, HEX.navy, HEX.ink]];
road.forEach((r, i) => { const y = 1.15 + i * 1.18; card(s, 5.95, y, 3.55, 1.05, r[2]);
  txt(s, r[0], { x: 6.1, y: y + 0.08, w: 3.3, h: 0.3, fontSize: 13, bold: true, color: r[3] });
  txt(s, r[1], { x: 6.1, y: y + 0.4, w: 3.3, h: 0.6, fontSize: 11, color: r[4] }); });
takeaway(s, "Pilot, measure, then scale: the platform makes each step measurable.", HEX.purple);

s = pres.addSlide({ sectionTitle: ACTS[3] });
s.background = { color: HEX.navy };
txt(s, "Understand, then support", { x: 0.6, y: 0.45, w: 6.8, h: 0.8, fontSize: 36, bold: true, color: "FFFFFF", fontFace: "Cambria", valign: "middle" });
s.addText([{ text: "We found: ", options: { bold: true, color: "FFFFFF" } }, { text: "attrition concentrates in early-tenure, entry-level roles under sustained overtime.", options: { breakLine: true } },
           { text: "We built: ", options: { bold: true, color: "FFFFFF" } }, { text: "one platform where data, model, dashboard, app and assistant share a single governed warehouse, with figures reconciled across them.", options: { breakLine: true } },
           { text: "We recommend: ", options: { bold: true, color: "FFFFFF" } }, { text: "supportive pilots for the highest-risk segments, measured against a comparison group.", options: { breakLine: true } },
           { text: "We are honest about limits: ", options: { bold: true, color: "FFFFFF" } }, { text: "fictional single-snapshot data; associations, not causes; a disclosed fairness gap.", options: { breakLine: true } },
           { text: " ", options: { breakLine: true, fontSize: 6 } }, { text: "Thank you. Questions?", options: { bold: true, color: "FFFFFF", fontSize: 20 } }], { isTextBox: true, x: 0.6, y: 1.4, w: 8.8, h: 3.4, fontSize: 15, color: HEX.pale, valign: "top", paraSpaceAfter: 6, margin: 0 });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.65, y: 0.25, w: 1.85, h: 0.78, fill: { color: "FFFFFF" }, line: { color: "FFFFFF" }, rectRadius: 0.06 });
s.addImage({ path: LOGO_BITS, x: 7.82, y: 0.31, w: 0.66 * BITS_AR, h: 0.66, altText: "BITS Pilani, Dubai Campus logo" });
s.addImage({ path: LOGO_TEC, x: 8.83, y: 0.34, w: 0.6 * TEC_AR, h: 0.6, altText: "Tecoholic logo" });
s.addShape(pres.shapes.LINE, { x: 0.6, y: 4.93, w: 8.8, h: 0, line: { color: "3A5A7A", width: 0.75 } });
txt(s, ACAD.submitted_by.join("  |  ") + "   |   Under the guidance of " + ACAD.instructor + "   |   " + ACAD.institution + " and " + ACAD.training_partner,
    { x: 0.6, y: 5.0, w: 8.8, h: 0.24, fontSize: 10, color: "FFFFFF" });
txt(s, ACAD.github.replace("https://", "") + "   |   " + ACAD.live_app.replace("https://", ""), { x: 0.6, y: 5.25, w: 8.8, h: 0.24, fontSize: 10, color: HEX.pale });
s.addNotes("Each member delivers one line. Close on the philosophy: the purpose of predicting attrition is to support people earlier. Then invite questions; answers are prepared in 11_Presentation/Viva_Question_Bank.md.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT, "slides:", SLIDE_NO, "| PBI_OK", PBI_OK, "| FABRIC", ST.fabric.status, "| SIDDHI", ST.siddhi_enhancements.status);
})();
