// TalentIQ Plan A: 15-slide, three-presenter final deck (10 min talk + 3 min demo + 2 min Q&A).
// Facts: 11_Presentation/plan_a/data.json (built from pipeline outputs by make_data.py). Run from repo root.
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
const D = JSON.parse(fs.readFileSync("11_Presentation/plan_a/data.json"));
const F = D.f, T = D.test, OL = D.ollama, AS = D.asum;
const OUT = process.argv[2] || "11_Presentation/plan_a/out/01_TalentIQ_Final_Presentation.pptx";
const SC = "13_Portfolio/screenshots/app/";

const HEX = { navy: "14324F", ink: "1B2A41", teal: "1A9E8F", blue: "2E6DB4", orange: "D9822B", purple: "7A5BA6", muted: "5B6B7F",
  grid: "E3E8EE", tint: "EEF3F8", sand: "FBE9D7", lilac: "EFEAF6", mint: "E3F4F1", pale: "CFE3F0", white: "FFFFFF" };
const WHO = { Shambhavi: ["Shambhavi Jha", HEX.teal], Jessica: ["Jessica Thomas", HEX.blue], Siddhi: ["Siddhi Mishra", HEX.purple] };
const pct = (v) => v.toFixed(1) + "%";

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "TalentIQ: AI-Powered Workforce Intelligence & Retention Analytics";
pres.author = "Shambhavi Jha, Jessica Thomas and Siddhi Mishra";
pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };

function txt(s, text, o) { s.addText(text, Object.assign({ isTextBox: true, fontFace: "Calibri", fontSize: 14, color: HEX.ink, valign: "top", margin: 0 }, o)); }
function card(s, x, y, w, h, fill, line) { s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill || HEX.tint }, line: { color: line || fill || HEX.tint, width: line ? 1.25 : 0.5 }, rectRadius: 0.07 }); }
function seg(s, x1, y1, x2, y2, line) { s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001, flipH: x2 < x1, flipV: y2 < y1, line }); }
function arrow(s, x1, y1, x2, y2, c) { seg(s, x1, y1, x2, y2, { color: c || HEX.muted, width: 1.5, endArrowType: "triangle" }); }
function img(s, file, x, y, w, h, frame) {
  if (frame) s.addShape(pres.shapes.RECTANGLE, { x: x - 0.03, y: y - 0.03, w: w + 0.06, h: h + 0.06, fill: { color: "FFFFFF" }, line: { color: HEX.grid, width: 1 } });
  s.addImage({ path: file, x, y, w, h, sizing: { type: "contain", w, h }, altText: path.basename(file) });
}
function stat(s, x, y, w, h, big, label, color, fill) {
  card(s, x, y, w, h, fill || HEX.tint);
  txt(s, big, { x: x + 0.15, y: y + 0.1, w: w - 0.3, h: h * 0.5, fontSize: 24, bold: true, color: color || HEX.navy, fontFace: "Cambria", valign: "middle" });
  txt(s, label, { x: x + 0.15, y: y + h * 0.55, w: w - 0.3, h: h * 0.42, fontSize: 10.5, color: HEX.muted });
}
function chip(s, x, y, w, label, fill) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.26, fill: { color: fill }, line: { color: fill }, rectRadius: 0.06 });
  txt(s, label, { x, y, w, h: 0.26, fontSize: 9.5, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
}
function takeaway(s, text, color) {
  s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 4.83, w: 0.07, h: 0.38, fill: { color: color }, line: { color: color } });
  txt(s, text, { x: 0.68, y: 4.83, w: 8.8, h: 0.38, fontSize: 13, bold: true, valign: "middle" });
}
function notes(s, n) {
  const sl = D.slides[n - 1];
  const t = [`PRESENTER: ${WHO[sl.p][0]}  |  TIME: ${sl.s} seconds`, "", "SCRIPT", sl.script, "",
    "TERMS", ...sl.terms.map(t => `- ${t[0]}: ${t[1]}`), "", "WHY THIS APPROACH", sl.why, "",
    "LIKELY QUESTIONS", ...sl.qa.map(q => `Q: ${q[0]}\nA: ${q[1]}`), "", "TRANSITION: " + sl.nxt];
  s.addNotes(t.join("\n"));
}
function slide(n, kicker, title) {
  const sl = D.slides[n - 1], [name, col] = WHO[sl.p];
  const s = pres.addSlide();
  s.background = { color: "FFFFFF" };
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 0.07, fill: { color: col }, line: { color: col } });
  txt(s, kicker.toUpperCase(), { x: 0.5, y: 0.2, w: 6.5, h: 0.24, fontSize: 9.5, bold: true, color: col, charSpacing: 2 });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.85, y: 0.17, w: 1.65, h: 0.28, fill: { color: "FFFFFF" }, line: { color: col, width: 1 }, rectRadius: 0.08 });
  txt(s, name, { x: 7.85, y: 0.17, w: 1.65, h: 0.28, fontSize: 9.5, bold: true, color: col, align: "center", valign: "middle" });
  txt(s, title, { x: 0.5, y: 0.47, w: 9.0, h: 0.6, fontSize: 24, bold: true, fontFace: "Cambria", valign: "middle" });
  txt(s, "TalentIQ  |  Project 9  |  IBM employee data is fictional", { x: 0.5, y: 5.33, w: 6, h: 0.2, fontSize: 8.5, color: HEX.muted });
  txt(s, String(n) + " / 15", { x: 8.5, y: 5.33, w: 1.0, h: 0.2, fontSize: 8.5, color: HEX.muted, align: "right" });
  notes(s, n);
  return s;
}
const barOpts = (title, colors, o) => Object.assign({ showTitle: true, title, titleFontSize: 11, titleColor: HEX.ink, titleFontFace: "Calibri", showLegend: false,
  chartColors: colors, showValue: true, dataLabelFontSize: 10, dataLabelColor: HEX.ink, dataLabelFontFace: "Calibri", dataLabelFormatCode: "0.0", dataLabelPosition: "outEnd",
  catAxisLabelColor: HEX.muted, valAxisLabelColor: HEX.muted, catAxisLabelFontSize: 9.5, valAxisLabelFontSize: 8.5, catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri",
  valGridLine: { color: HEX.grid, size: 0.5 }, catGridLine: { style: "none" }, barGapWidthPct: 55, valAxisHidden: true }, o || {});

// 1. Title -------------------------------------------------------------------
let s = pres.addSlide(); s.background = { color: HEX.navy }; notes(s, 1);
s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 0.18, h: 5.625, fill: { color: HEX.teal }, line: { color: HEX.teal } });
txt(s, "PROJECT 9  |  WORKFORCE ANALYTICS & EMPLOYEE ATTRITION PREDICTION", { x: 0.7, y: 0.6, w: 8.6, h: 0.3, fontSize: 11, bold: true, color: HEX.pale, charSpacing: 2 });
txt(s, "TalentIQ", { x: 0.7, y: 1.0, w: 8.6, h: 0.9, fontSize: 48, bold: true, color: "FFFFFF", fontFace: "Cambria" });
txt(s, "AI-Powered Workforce Intelligence & Retention Analytics Platform", { x: 0.7, y: 1.9, w: 8.6, h: 0.5, fontSize: 20, color: "FFFFFF", fontFace: "Cambria" });
txt(s, "From trusted HR data to governed, supportive retention planning", { x: 0.7, y: 2.45, w: 8.6, h: 0.35, fontSize: 14, color: HEX.pale, italic: true });
[["Shambhavi Jha", "HR and AI-enabled Human Capital Management", HEX.teal], ["Jessica Thomas", "Data Analytics", HEX.blue], ["Siddhi Mishra", "Applied AI and Intelligent Application Development", "9B82C4"]].forEach((m, i) => {
  const x = 0.7 + i * 2.95;
  s.addShape(pres.shapes.RECTANGLE, { x, y: 3.45, w: 0.06, h: 0.75, fill: { color: m[2] }, line: { color: m[2] } });
  txt(s, m[0], { x: x + 0.18, y: 3.42, w: 2.6, h: 0.35, fontSize: 16, bold: true, color: "FFFFFF", fontFace: "Cambria" });
  txt(s, m[1], { x: x + 0.18, y: 3.8, w: 2.6, h: 0.45, fontSize: 11, color: HEX.pale });
});
txt(s, "Techoholic Capstone  |  December 2026  |  Live app: talentiq-capstone.streamlit.app", { x: 0.7, y: 4.85, w: 8.6, h: 0.3, fontSize: 11, color: HEX.pale });

// 2. Business problem -----------------------------------------------------------
s = slide(2, "The business problem", "HR sees attrition only after people leave");
card(s, 0.5, 1.25, 4.1, 3.4, HEX.navy);
txt(s, "Project 9 success question", { x: 0.75, y: 1.42, w: 3.6, h: 0.3, fontSize: 11, color: HEX.pale });
txt(s, "Which employees are likely to leave, and what actions can prevent it?", { x: 0.75, y: 1.78, w: 3.6, h: 1.4, fontSize: 20, bold: true, color: "FFFFFF", fontFace: "Cambria" });
txt(s, "HRMS, payroll, reviews, training and exit records sit apart; reporting describes the past instead of guiding action.", { x: 0.75, y: 3.4, w: 3.6, h: 1.1, fontSize: 12, color: HEX.pale });
txt(s, "Four mandatory tasks", { x: 4.9, y: 1.25, w: 4.6, h: 0.3, fontSize: 12, bold: true, color: HEX.teal });
["Employee analytics warehouse", "Workforce trend analysis", "Attrition risk model", "CHRO dashboard"].forEach((t, i) => {
  const x = 4.9 + (i % 2) * 2.35, y = 1.6 + Math.floor(i / 2) * 0.72;
  card(s, x, y, 2.2, 0.6); txt(s, String(i + 1), { x: x + 0.12, y, w: 0.3, h: 0.6, fontSize: 18, bold: true, color: HEX.teal, fontFace: "Cambria", valign: "middle" });
  txt(s, t, { x: x + 0.45, y, w: 1.7, h: 0.6, fontSize: 12, valign: "middle" }); });
txt(s, "Success measured on four KPIs", { x: 4.9, y: 3.15, w: 4.6, h: 0.3, fontSize: 12, bold: true, color: HEX.teal });
["Attrition rate", "Employee satisfaction", "Training effectiveness", "Retention risk"].forEach((t, i) => {
  const x = 4.9 + (i % 2) * 2.35, y = 3.5 + Math.floor(i / 2) * 0.58;
  card(s, x, y, 2.2, 0.48, HEX.mint); txt(s, t, { x: x + 0.12, y, w: 2.0, h: 0.48, fontSize: 12, valign: "middle", bold: true, color: HEX.navy }); });

// 3. Solution -------------------------------------------------------------------
s = slide(3, "The solution", "TalentIQ: one platform from data to decisions");
[["Foundation", "Governed warehouse, 28 quality checks", HEX.blue], ["Intelligence", "SQL analytics, attrition model, insights", HEX.teal], ["Experiences", "Power BI CHRO dashboard, web app, assistant", HEX.orange], ["Action", "Evidence-linked, governed recommendations", HEX.purple]].forEach((l, i) => {
  const x = 0.5 + i * 2.3; card(s, x, 1.25, 2.1, 1.35, "FFFFFF", l[2]);
  txt(s, l[0], { x: x + 0.15, y: 1.35, w: 1.8, h: 0.35, fontSize: 15, bold: true, color: l[2], fontFace: "Cambria" });
  txt(s, l[1], { x: x + 0.15, y: 1.75, w: 1.8, h: 0.8, fontSize: 11.5 });
  if (i < 3) arrow(s, x + 2.1, 1.92, x + 2.3, 1.92, l[2]); });
[[F.headcount, "employees (fictional IBM data)"], [F.attrition_rate + "%", "attrition in this snapshot (237 leavers)"], [F.satisfaction_index + " / 4", "satisfaction index"], [F.high_pct_workforce + "%", "of employees in the High risk band"]]
  .forEach((k, i) => stat(s, 0.5 + i * 2.3, 2.85, 2.1, 1.25, k[0], k[1], [HEX.navy, HEX.teal, HEX.blue, HEX.purple][i]));
txt(s, "Headcount plus three of the four KPIs; training effectiveness is on slide 9.", { x: 0.5, y: 4.2, w: 9, h: 0.3, fontSize: 10.5, color: HEX.muted, italic: true });
takeaway(s, "Every view of the workforce is built from one governed warehouse.", HEX.teal);

// 4. Data -------------------------------------------------------------------------
s = slide(4, "Data foundation", "Three data categories, kept separate");
[["IBM HR Analytics", "Core employee data", "1,470 fictional employees, 35 fields, one undated snapshot. Split into logical HRMS, payroll, review, survey, training and exit extracts (not separate real systems).", HEX.teal, HEX.mint],
 ["Synthetic training module", "Labelled demonstration", "Seeded enrolments, completion, pass and learning gain, because IBM records training counts only.", HEX.orange, HEX.sand],
 ["UCI and BLS JOLTS", "Real public benchmarks", "Absenteeism (740 records, CC BY 4.0) and U.S. quits rates (public domain). Context only, never joined to employees.", HEX.purple, HEX.lilac]].forEach((c, i) => {
  const x = 0.5 + i * 3.05; card(s, x, 1.25, 2.85, 3.0, c[4]);
  s.addShape(pres.shapes.RECTANGLE, { x, y: 1.25, w: 2.85, h: 0.08, fill: { color: c[3] }, line: { color: c[3] } });
  txt(s, c[0], { x: x + 0.18, y: 1.45, w: 2.5, h: 0.35, fontSize: 15, bold: true, color: c[3], fontFace: "Cambria" });
  txt(s, c[1], { x: x + 0.18, y: 1.82, w: 2.5, h: 0.3, fontSize: 11, bold: true, color: HEX.muted });
  txt(s, c[2], { x: x + 0.18, y: 2.2, w: 2.5, h: 1.95, fontSize: 12 }); });
txt(s, "Limits: fictional, one snapshot, no dates or exit reasons, no market pay data.", { x: 0.5, y: 4.38, w: 9, h: 0.3, fontSize: 11.5, color: HEX.orange, bold: true });
takeaway(s, "Each category has one purpose; they are never mixed in a finding.", HEX.blue);

// 5. Architecture -----------------------------------------------------------------
s = slide(5, "Architecture", "One warehouse feeds every experience");
const cols = [0.5, 2.75, 5.0, 7.3], cw = [1.95, 1.95, 2.0, 2.2];
["Sources", "DuckDB + Parquet", "Intelligence", "Experiences"].forEach((h, i) => txt(s, h, { x: cols[i], y: 1.15, w: cw[i], h: 0.25, fontSize: 10.5, bold: true, color: HEX.muted }));
const bx = (i, y, t, fill, line) => { card(s, cols[i], y, cw[i], 0.62, fill, line); txt(s, t, { x: cols[i] + 0.08, y, w: cw[i] - 0.16, h: 0.62, fontSize: 11.5, align: "center", valign: "middle", bold: true, color: HEX.navy }); };
bx(0, 1.5, "IBM HR file\n(SHA-256 check)", HEX.mint, HEX.teal); bx(0, 2.45, "Synthetic training\n(seeded)", HEX.sand, HEX.orange); bx(0, 3.4, "UCI + BLS\nbenchmarks", HEX.lilac, HEX.purple);
bx(1, 1.5, "Bronze: raw", HEX.tint); bx(1, 2.45, "Silver: typed, checked", HEX.tint); bx(1, 3.4, "Gold: star schema", HEX.mint, HEX.teal);
bx(2, 1.5, "SQL analytics", HEX.tint); bx(2, 2.45, "Attrition model\n+ risk bands", HEX.tint); bx(2, 3.4, "Insights engine", HEX.tint);
bx(3, 1.5, "Power BI\nCHRO dashboard", HEX.tint); bx(3, 2.45, "Streamlit web app", HEX.tint); bx(3, 3.4, "Assistant with\ncited documents", HEX.tint);
[1.81, 2.76, 3.71].forEach(y => arrow(s, cols[0] + cw[0], y, cols[1], y));
arrow(s, cols[1] + cw[1] / 2, 2.12, cols[1] + cw[1] / 2, 2.45); arrow(s, cols[1] + cw[1] / 2, 3.07, cols[1] + cw[1] / 2, 3.4);
[1.81, 2.76, 3.71].forEach(y => arrow(s, cols[1] + cw[1], 3.71, cols[2], y, HEX.teal));
[1.81, 2.76, 3.71].forEach(y => arrow(s, cols[2] + cw[2], y, cols[3], y));
txt(s, "Python 3.13, SQL, DuckDB, Parquet, scikit-learn, Power BI, Streamlit, GitHub Actions; ported to Microsoft Fabric. One command rebuilds everything: python run_all.py", { x: 0.5, y: 4.2, w: 9, h: 0.45, fontSize: 10.5, color: HEX.muted });
takeaway(s, "One source of figures: dashboard, app and model read the same Gold tables.", HEX.blue);

// 6. Pipeline + Fabric ----------------------------------------------------------------
s = slide(6, "Data engineering", "Bronze, Silver, Gold, also run in Microsoft Fabric");
[["Bronze", "Raw extracts as received; file hash verified", "A88B5E"], ["Silver", "Codes decoded, types enforced, 5 checks", "8A9AAE"], ["Gold", "Star schema for reporting and modelling", "C9A227"]].forEach((l, i) => {
  const y = 1.3 + i * 1.05; card(s, 0.5, y, 4.3, 0.88, HEX.tint);
  s.addShape(pres.shapes.OVAL, { x: 0.68, y: y + 0.2, w: 0.48, h: 0.48, fill: { color: l[2] }, line: { color: l[2] } });
  txt(s, l[0], { x: 1.3, y: y + 0.08, w: 3.4, h: 0.32, fontSize: 15, bold: true, fontFace: "Cambria", color: HEX.navy });
  txt(s, l[1], { x: 1.3, y: y + 0.42, w: 3.4, h: 0.4, fontSize: 11.5 });
  if (i < 2) arrow(s, 0.92, y + 0.88, 0.92, y + 1.05, HEX.muted); });
img(s, "11_Presentation/plan_a/assets/fabric_gold_result.png", 5.1, 1.3, 4.4, 1.41, true);
txt(s, "Fabric Gold notebook output, identical to the local build", { x: 5.1, y: 2.76, w: 4.4, h: 0.25, fontSize: 10, color: HEX.muted, italic: true });
[["Raw file hash verified in Fabric", HEX.teal], ["6 Bronze tables, 1,470 rows each", HEX.teal], ["Silver checks: 5 of 5 pass", HEX.teal], ["Gold: 1,470 | 237 | 16.12%", HEX.teal]].forEach((r, i) => chip(s, 5.1 + (i % 2) * 2.25, 3.1 + Math.floor(i / 2) * 0.36, 2.15, r[0], r[1]));
txt(s, "In Fabric: Bronze, Silver, Gold PySpark notebooks. Not moved: risk, synthetic and benchmark tables, Power BI on Fabric.", { x: 0.5, y: 4.4, w: 9, h: 0.35, fontSize: 10.5, color: HEX.muted });
takeaway(s, "Same design, same results, locally and in Microsoft's cloud.", HEX.blue);

// 7. DQ + star schema ----------------------------------------------------------------
s = slide(7, "Quality and modelling", "28 quality checks, a star schema and SQL analytics");
stat(s, 0.5, 1.25, 2.1, 1.05, "27 / 28", "checks pass on every build; 1 informational, 0 fail", HEX.teal, HEX.mint);
stat(s, 0.5, 2.45, 2.1, 1.05, "20 + 8", "SQL queries: workforce and synthetic, plus benchmarks", HEX.blue);
stat(s, 0.5, 3.65, 2.1, 1.05, "35 / 35", "source fields mapped source-to-target", HEX.navy);
// star schema
const cx = 6.05, cy = 2.95;
const dims = [["dim_employee", 4.1, 1.35], ["dim_department", 6.05, 1.2], ["dim_job_role", 8.0, 1.35], ["dim_job_level", 4.1, 4.0], ["dim_tenure_band", 6.05, 4.12], ["dim_work_pattern", 8.0, 4.0]];
dims.forEach(d => seg(s, cx, cy, d[1], d[2] + 0.22, { color: HEX.muted, width: 1.25 }));
seg(s, cx, cy, 3.35, cy, { color: HEX.muted, width: 1.25, dashType: "dash" });
card(s, cx - 1.05, cy - 0.38, 2.1, 0.76, HEX.navy); txt(s, "fact_workforce_snapshot\none row per employee", { x: cx - 1.05, y: cy - 0.38, w: 2.1, h: 0.76, fontSize: 10.5, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
dims.forEach(d => { card(s, d[1] - 0.8, d[2], 1.6, 0.44, HEX.mint, HEX.teal); txt(s, d[0], { x: d[1] - 0.8, y: d[2], w: 1.6, h: 0.44, fontSize: 10, bold: true, color: HEX.navy, align: "center", valign: "middle" }); });
card(s, 2.8, cy - 0.3, 1.1, 0.6, HEX.lilac, HEX.purple); txt(s, "fact_retention\n_risk", { x: 2.8, y: cy - 0.3, w: 1.1, h: 0.6, fontSize: 9.5, bold: true, color: HEX.navy, align: "center", valign: "middle" });
takeaway(s, "Quality gates run before any report; the star schema keeps Power BI simple and fast.", HEX.blue);

// 8. Power BI --------------------------------------------------------------------------
s = slide(8, "CHRO dashboard", "Power BI: six pages, 27 measures, 11 of 11 values verified");
img(s, "07_PowerBI/exports/page-01.png", 0.5, 1.2, 5.6, 3.5, true);
[[F.dept_sales_rate + "%", "Sales: highest department attrition (n = " + F.dept_sales_n + ")", HEX.blue], [F.role_salesrep_rate + "%", "Sales Representatives (n = " + F.role_salesrep_n + ")", HEX.orange], [F.ot_yes_rate + "% vs " + F.ot_no_rate + "%", "with vs without overtime", HEX.purple]].forEach((k, i) =>
  stat(s, 6.4, 1.2 + i * 1.2, 3.1, 1.05, k[0], k[1], k[2]));
takeaway(s, "Associations in one snapshot, not proof of cause.", HEX.blue);

// 9. Trends / training / benchmarks ---------------------------------------------------
s = slide(9, "Workforce insights", "Workforce trends, training and benchmarks");
s.addChart(pres.charts.BAR, [{ name: "Attrition %", labels: D.tenure.map(r => r[0]), values: D.tenure.map(r => r[1]) }],
  barOpts("Attrition by years at the company (%)", [HEX.teal], { x: 0.4, y: 1.15, w: 4.6, h: 3.5, valAxisMaxVal: 40, valAxisMinVal: 0 }));
card(s, 5.25, 1.2, 4.25, 1.9, HEX.sand);
txt(s, "Training effectiveness  |  SYNTHETIC DEMO", { x: 5.42, y: 1.3, w: 3.95, h: 0.3, fontSize: 10.5, bold: true, color: HEX.orange });
[[D.td.comp + "%", "completion"], [D.td.pas.toFixed(1) + "%", "pass rate"], ["+" + D.td.gain, "learning gain"]].forEach((k, i) => {
  txt(s, k[0], { x: 5.42 + i * 1.33, y: 1.68, w: 1.3, h: 0.5, fontSize: 21, bold: true, color: HEX.navy, fontFace: "Cambria" });
  txt(s, k[1], { x: 5.42 + i * 1.33, y: 2.18, w: 1.3, h: 0.3, fontSize: 10.5, color: HEX.muted }); });
txt(s, "Demonstrates the KPI; not real outcomes. IBM records training counts only.", { x: 5.42, y: 2.55, w: 3.95, h: 0.45, fontSize: 10, color: HEX.muted, italic: true });
card(s, 5.25, 3.25, 4.25, 1.4, HEX.lilac);
txt(s, "External benchmark  |  REAL, CONTEXT ONLY", { x: 5.42, y: 3.35, w: 3.95, h: 0.3, fontSize: 10.5, bold: true, color: HEX.purple });
txt(s, D.jolts[D.jolts.length - 1][1] + "%", { x: 5.42, y: 3.7, w: 1.3, h: 0.5, fontSize: 21, bold: true, color: HEX.navy, fontFace: "Cambria" });
txt(s, "U.S. monthly quits rates summed over " + D.jolts[D.jolts.length - 1][0] + " (BLS JOLTS); approximates the annual quits rate", { x: 6.75, y: 3.68, w: 2.65, h: 0.85, fontSize: 10.5 });
takeaway(s, "First-year employees left at " + D.tenure[0][1] + "%; after 20 years, " + D.tenure[4][1] + "%.", HEX.purple);

// 10. ML methodology ------------------------------------------------------------------
s = slide(10, "Machine learning", "Four models compared fairly; logistic regression selected");
s.addChart(pres.charts.BAR, [{ name: "CV PR-AUC", labels: D.cv.map(r => r[0]), values: D.cv.map(r => r[1]) }],
  barOpts("Five-fold cross-validated PR-AUC (higher is better)", [HEX.purple], { x: 0.4, y: 1.15, w: 5.0, h: 3.5, barDir: "bar", dataLabelFormatCode: "0.000", valAxisMaxVal: 0.8, valAxisMinVal: 0 }));
[["Target", "Left in this snapshot: yes or no (16% yes)"], ["Features", "20 numeric + 5 categorical"], ["Excluded", "Age, gender, marital status: fairness audit only"], ["Split", "80% development (1,176), 20% held-out test (294)"], ["No leakage", "All preprocessing fitted inside training folds"]].forEach((r, i) => {
  const y = 1.2 + i * 0.68; card(s, 5.65, y, 3.85, 0.58);
  txt(s, r[0], { x: 5.8, y, w: 1.15, h: 0.58, fontSize: 11.5, bold: true, color: HEX.purple, valign: "middle" });
  txt(s, r[1], { x: 6.9, y, w: 2.55, h: 0.58, fontSize: 10.5, valign: "middle" }); });
takeaway(s, "Best score and the easiest model to explain to HR.", HEX.purple);

// 11. Evaluation + risk ------------------------------------------------------------------
s = slide(11, "Evaluation and risk scoring", "Validated once on held-out data; scored out-of-fold");
stat(s, 0.5, 1.2, 2.0, 1.05, T.roc_auc.toFixed(3), "ROC-AUC, held-out test (95% CI " + F.auc_ci_lo + " to " + F.auc_ci_hi + ")", HEX.purple);
stat(s, 0.5, 2.38, 2.0, 1.05, T.pr_auc.toFixed(3), "PR-AUC vs " + F.baseline_prauc + " baseline", HEX.purple);
stat(s, 0.5, 3.56, 2.0, 1.05, T.tp + " / " + T.positives, "leavers found: " + Math.round(T.recall * 100) + "% recall, " + Math.round(T.precision * 100) + "% precision", HEX.purple);
s.addChart(pres.charts.BAR, [{ name: "Observed attrition %", labels: D.bands.map(r => r[0] + " (" + r[2].toLocaleString("en-US") + ")"), values: D.bands.map(r => r[1]) }],
  barOpts("Observed attrition by out-of-fold risk band (%)", [HEX.teal, HEX.orange, HEX.purple], { x: 2.75, y: 1.15, w: 3.9, h: 3.5, valAxisMaxVal: 65, valAxisMinVal: 0 }));
card(s, 6.85, 1.2, 2.65, 3.4, HEX.navy);
txt(s, F.high_pct_workforce + "%", { x: 7.0, y: 1.35, w: 2.35, h: 0.55, fontSize: 26, bold: true, color: "FFFFFF", fontFace: "Cambria" });
txt(s, "of employees are in the High band", { x: 7.0, y: 1.9, w: 2.35, h: 0.45, fontSize: 11, color: HEX.pale });
txt(s, F.high_share_leavers + "%", { x: 7.0, y: 2.45, w: 2.35, h: 0.55, fontSize: 26, bold: true, color: "FFFFFF", fontFace: "Cambria" });
txt(s, "of all leavers are in it", { x: 7.0, y: 3.0, w: 2.35, h: 0.3, fontSize: 11, color: HEX.pale });
txt(s, "Retrospective classification of one snapshot, not a forecast of future resignations.", { x: 7.0, y: 3.45, w: 2.35, h: 1.0, fontSize: 10.5, color: HEX.pale, italic: true });
takeaway(s, "Threshold favours recall: a missed person costs more than an extra supportive conversation.", HEX.purple);

// 12. App + assistant ----------------------------------------------------------------------
s = slide(12, "Decision support", "Web app and a guarded, tool-using assistant");
img(s, "11_Presentation/plan_a/assets/assistant_cited_answer.png", 0.5, 1.25, 4.9, 2.69, true);
txt(s, "Live app: a policy question answered by quoting project documents, with sources", { x: 0.5, y: 4.0, w: 4.9, h: 0.3, fontSize: 10, color: HEX.muted, italic: true });
const rows = [["Rule-based planner (default)", "Original unseen tests: " + AS.holdout_recorded_before_fixes_v1 + ", " + AS.holdout_recorded_before_fixes_v2 + "\nAfter fixes: " + AS.passed + "/" + AS.questions + ", " + AS.holdout_v1_passed + "/" + AS.holdout_v1_questions + ", " + AS.holdout_v2_passed + "/" + AS.holdout_v2_questions, HEX.teal],
  ["Document retrieval (extractive)", D.rag_unseen[0] + "/" + D.rag_unseen[1] + " unseen questions, with citations; no generated text", HEX.blue],
  ["Local LLM planner (evaluated)", OL.passed + "/" + OL.questions + " overall; right tool " + OL.tool_selection_ok + "; weaker, so off by default", HEX.orange]];
rows.forEach((r, i) => { const y = 1.2 + i * 1.12; card(s, 5.65, y, 3.85, 1.0, "FFFFFF", r[2]);
  txt(s, r[0], { x: 5.8, y: y + 0.08, w: 3.6, h: 0.3, fontSize: 11.5, bold: true, color: r[2] });
  txt(s, r[1], { x: 5.8, y: y + 0.4, w: 3.6, h: 0.55, fontSize: 10.5 }); });
txt(s, "8 modules  |  public at talentiq-capstone.streamlit.app  |  aggregates only, groups under 10 hidden", { x: 0.5, y: 4.45, w: 9, h: 0.3, fontSize: 10, color: HEX.muted });
takeaway(s, "Every number in an answer must trace to a tool output, or it is withheld.", HEX.purple);

// 13. MLOps ---------------------------------------------------------------------------------
s = slide(13, "Reliability", "MLOps, CI/CD, automated testing and lineage");
[["71", "automated tests on every push", HEX.purple], ["2", "operating systems in CI: Ubuntu and Windows", HEX.blue], ["0", "known dependency vulnerabilities (pip-audit)", HEX.teal], ["29 / 29", "CSV outputs identical when rebuilt from a fresh clone", HEX.navy]].forEach((k, i) =>
  stat(s, 0.5 + i * 2.3, 1.2, 2.1, 1.2, k[0], k[1], k[2]));
const flow = ["Push to GitHub", "Rebuild pipeline", "28 DQ checks", "71 tests", "Security scans", "Green build"];
flow.forEach((t, i) => { const x = 0.5 + i * 1.53; card(s, x, 2.75, 1.33, 0.62, i === 5 ? HEX.mint : HEX.tint, i === 5 ? HEX.teal : null);
  txt(s, t, { x, y: 2.75, w: 1.33, h: 0.62, fontSize: 10.5, bold: true, align: "center", valign: "middle", color: HEX.navy });
  if (i < 5) arrow(s, x + 1.33, 3.06, x + 1.53, 3.06); });
[["Model registry", "artefact hash and metrics recorded"], ["Drift monitor", "population stability index (PSI) alerts"], ["Lineage", "source field to Gold table, documented"]].forEach((r, i) => {
  const x = 0.5 + i * 3.05; card(s, x, 3.6, 2.85, 0.95);
  txt(s, r[0], { x: x + 0.15, y: 3.68, w: 2.6, h: 0.3, fontSize: 12, bold: true, color: HEX.purple });
  txt(s, r[1], { x: x + 0.15, y: 4.0, w: 2.6, h: 0.5, fontSize: 11 }); });
takeaway(s, "Errors are caught by the build, not discovered in a report.", HEX.purple);

// 14. Responsible AI --------------------------------------------------------------------------
s = slide(14, "Responsible AI", "Built to support people, not to judge them");
s.addChart(pres.charts.BAR, [{ name: "Recall %", labels: ["Age 18-29", "Age 50+", "Female", "Male"], values: [+F.recall_18_29, +F.recall_50plus, +F.recall_female, +F.recall_male] }],
  barOpts("Share of leavers the model finds, by group (%)", [HEX.teal], { x: 0.4, y: 1.15, w: 4.4, h: 3.5, valAxisMaxVal: 100, valAxisMinVal: 0, dataLabelFormatCode: "0" }));
[["Prohibited", "Termination, pay, promotion, discipline or ratings based on scores"], ["Permitted", "Aggregate planning, supportive stay conversations, workload review, with human review"], ["Guardrails", "Assistant refuses individual and causal questions; groups under 10 are hidden"]].forEach((r, i) => {
  const y = 1.2 + i * 1.12, c = [HEX.orange, HEX.teal, HEX.blue][i]; card(s, 5.1, y, 4.4, 1.0, "FFFFFF", c);
  txt(s, r[0], { x: 5.25, y: y + 0.08, w: 4.1, h: 0.3, fontSize: 12, bold: true, color: c });
  txt(s, r[1], { x: 5.25, y: y + 0.4, w: 4.1, h: 0.55, fontSize: 11 }); });
takeaway(s, "The age gap is disclosed: scores must never be used alone.", HEX.teal);

// 15. Recommendations + close ----------------------------------------------------------------
s = slide(15, "From insight to action", "Recommendations, limits and roadmap");
[["Overtime workload review", F.ot_yes_rate + "% vs " + F.ot_no_rate + "% attrition"], ["First-year experience", F.tenure_01_rate + "% attrition in year one"], ["Sales Reps and level-1 roles", F.role_salesrep_rate + "% and " + F.level1_rate + "% attrition"]].forEach((r, i) => {
  const x = 0.5 + i * 3.05; card(s, x, 1.2, 2.85, 1.15, HEX.mint);
  txt(s, r[0], { x: x + 0.15, y: 1.3, w: 2.6, h: 0.35, fontSize: 13, bold: true, color: HEX.navy, fontFace: "Cambria" });
  txt(s, r[1], { x: x + 0.15, y: 1.72, w: 2.6, h: 0.5, fontSize: 11.5, color: HEX.muted }); });
txt(s, "Each as a pilot against a comparison group, with human review.", { x: 0.5, y: 2.45, w: 9, h: 0.3, fontSize: 11.5, bold: true, color: HEX.teal });
card(s, 0.5, 2.9, 4.4, 1.35, HEX.sand);
txt(s, "Limits", { x: 0.65, y: 3.0, w: 4.1, h: 0.3, fontSize: 12, bold: true, color: HEX.orange });
txt(s, "One fictional, undated snapshot; synthetic training outcomes; internal pay only, no market benchmark; associations, not causes.", { x: 0.65, y: 3.32, w: 4.1, h: 1.2, fontSize: 11 });
card(s, 5.1, 2.9, 4.4, 1.35, HEX.lilac);
txt(s, "Roadmap", { x: 5.25, y: 3.0, w: 4.1, h: 0.3, fontSize: 12, bold: true, color: HEX.purple });
txt(s, "Dated HR events and real training outcomes; prospective validation; external pay benchmark; full Fabric and Power BI service deployment.", { x: 5.25, y: 3.32, w: 4.1, h: 1.2, fontSize: 11 });
takeaway(s, "TalentIQ turns HR data into governed, supportive retention planning.", HEX.teal);

fs.mkdirSync(path.dirname(OUT), { recursive: true });
pres.writeFile({ fileName: OUT }).then(f => console.log("wrote", f));
