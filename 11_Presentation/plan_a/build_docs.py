"""Builds the Plan A preparation PDFs (Markdown -> HTML -> PDF with headless Chrome). Run from repo root."""
import json, subprocess, sys, pathlib, shutil, markdown
sys.path.insert(0, "11_Presentation/plan_a")
from content import SL

ROOT = pathlib.Path(".")
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "11_Presentation/plan_a/out")
D = json.loads(pathlib.Path("11_Presentation/plan_a/data.json").read_text())
F, T, OL = D["f"], D["test"], D["ollama"]
NAME = {"Shambhavi": "Shambhavi Jha", "Jessica": "Jessica Thomas", "Siddhi": "Siddhi Mishra"}
APP = "https://talentiq-capstone.streamlit.app"
REPO = "https://github.com/ShamScripts/TalentIQ"

CSS = """
@page { size: A4; margin: 15mm 15mm 14mm 15mm; }
body { font-family: Calibri, Carlito, 'Segoe UI', Arial, sans-serif; font-size: 10.5pt; color: #1B2A41; line-height: 1.38; }
h1 { font-family: Cambria, Caladea, Georgia, serif; color: #14324F; font-size: 19pt; margin: 0 0 4px 0; border-bottom: 3px solid #1A9E8F; padding-bottom: 4px; }
h2 { font-family: Cambria, Caladea, Georgia, serif; color: #14324F; font-size: 13pt; margin: 12px 0 4px 0; }
h3 { color: #2E6DB4; font-size: 11pt; margin: 9px 0 3px 0; }
p { margin: 3px 0 6px 0; }
ul, ol { margin: 2px 0 6px 0; padding-left: 20px; } li { margin: 1px 0; }
table { border-collapse: collapse; width: 100%; margin: 4px 0 8px 0; font-size: 9.5pt; page-break-inside: auto; }
th { background: #14324F; color: white; text-align: left; padding: 4px 6px; }
td { border-bottom: 1px solid #E3E8EE; padding: 3px 6px; vertical-align: top; }
tr { page-break-inside: avoid; }
code { background: #EEF3F8; padding: 0 3px; font-size: 9.5pt; }
blockquote { margin: 5px 0; padding: 6px 10px; background: #EEF3F8; border-left: 4px solid #1A9E8F; }
.sub { color: #5B6B7F; font-size: 10pt; margin-bottom: 8px; }
.script { background: #F7FAFC; border-left: 4px solid #2E6DB4; padding: 6px 10px; margin: 4px 0 6px 0; font-size: 11pt; }
.pb { page-break-before: always; }
.small { font-size: 9.5pt; }
"""

def pdf(name, title, md, sub=None, small=False, tiny=False):
    html = markdown.markdown(md, extensions=["tables", "md_in_html"])
    body = f"<h1>{title}</h1>" + (f'<div class="sub">{sub}</div>' if sub else "") + html
    css = CSS + ("body{font-size:9.6pt;line-height:1.28} td{padding:2px 5px} h2{margin:7px 0 3px 0;font-size:12pt}" if small else "")
    if tiny: css += "@page{margin:10mm 12mm} body{font-size:8.6pt;line-height:1.18} table{font-size:8.4pt;margin:2px 0 4px 0} td,th{padding:1.5px 4px} h1{font-size:15pt} h2{font-size:11pt;margin:4px 0 2px 0}"
    h = OUT / "_html" / (name + ".html"); h.parent.mkdir(parents=True, exist_ok=True)
    h.write_text(f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>", encoding="utf-8")
    subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT / (name + '.pdf')}", h.resolve().as_uri()], check=True, capture_output=True)

def slide_block(sl, full=True):
    md = f"### Slide {sl['n']}: {sl['title']}  ({NAME[sl['p']]}, {sl['s']} s)\n\n<div class='script' markdown='1'>{sl['script']}</div>\n\n"
    if full:
        md += "**Terms in plain words:** " + "; ".join(f"*{a}*: {b}" for a, b in sl["terms"]) + "\n\n"
        md += f"**Why this approach:** {sl['why']}\n\n"
        md += "**Likely questions:**\n\n" + "\n".join(f"- *{q}* {a}" for q, a in sl["qa"]) + "\n\n"
        md += f"**Transition:** {sl['nxt']}\n\n"
    return md

def words(p): return sum(len(s["script"].split()) for s in SL if s["p"] == p)
def secs(p): return sum(s["s"] for s in SL if s["p"] == p)
TIMING = "| Presenter | Slides | Words | Time |\n|---|---|---|---|\n" + "\n".join(
    f"| {NAME[p]} | {', '.join(str(s['n']) for s in SL if s['p'] == p)} | {words(p)} | {secs(p)//60}:{secs(p)%60:02d} |" for p in NAME) + \
    f"\n| **Total** | 15 | {sum(words(p) for p in NAME)} | 10:00 |\n"

# ---------------- Demo (shared by several docs) ----------------
DEMO = f"""
**Total 3:00. One laptop shares the screen for the whole session (Jessica's Windows laptop, which has Power BI Desktop).** Open everything before the session starts.

| Time | Who | Action (exact clicks) | Say | Expected on screen |
|---|---|---|---|---|
| 0:00-0:30 | Shambhavi | Stay on slide 15, then switch to Power BI (Alt+Tab). | "Imagine you are the CHRO. Attrition is 16 percent and you need to know where to act this quarter, not just what happened last year. Jessica will show the leadership view, and Siddhi how HR teams can ask questions directly." | Power BI on the Executive Workforce Overview page. |
| 0:30-1:00 | Jessica | Point to the KPI cards. | "This is the overview: 1,470 employees, 237 leavers, 16.1 percent attrition, satisfaction 2.72, and 18.1 percent in the High risk band." | Cards: 1,470 \\| 237 \\| 16.1% \\| 2.72 \\| 18.1% |
| 1:00-1:30 | Jessica | In the **Department** slicer, click **Sales**. Then clear it (eraser icon). | "Filtering to Sales: 446 employees, 92 leavers, 20.6 percent, the highest department. Every number here comes from the Gold star schema built by our pipeline, and we checked eleven values against SQL." | Attrition 20.6% for Sales. |
| 1:30-1:45 | Siddhi | Switch to the browser tab **TalentIQ app, Predictive Retention**. | "In the app, Predictive Retention shows the validated model: ROC-AUC 0.804 on held-out data, and the High band holding 59 percent of leavers." | Tiles 0.804, 0.592, 64%, 18.1%. |
| 1:45-2:10 | Siddhi | Click **AI Workforce Assistant**. Type: `What is the attrition rate in Sales?` Enter. | "The assistant answers by calling an analytics tool, and the number matches the dashboard." | Answered: **Attrition rate (%) for department = Sales: 20.63 (n = 446).** |
| 2:10-2:35 | Siddhi | Type: `What uses of employee retention risk scores are prohibited?` Enter. | "Policy questions are answered by quoting our governance documents, with sources." | Answered, starting **[1] Automated termination; promotion denial; pay decisions; discipline...**, with Sources listing Governance_Framework.md. |
| 2:35-2:55 | Siddhi | Type: `Will a 10% salary increase reduce employee attrition?` Enter. | "And it refuses what the data cannot support: this is a causal question." | Refused: **The data supports associations only; no intervention effect has been measured...** |
| 2:55-3:00 | Siddhi | Stop. | "So TalentIQ turns analysis into decision support that HR can trust. We're happy to take questions." | |

All three answers were re-run on 5 Dec against the code the live app runs; the live app gave the same results on 5 Dec.

### Before the session (10 minutes)
1. On Jessica's laptop open **Power BI Desktop** with the TalentIQ project on the **Executive Workforce Overview** page, slicers cleared. If it was saved with another data path: Transform data > Edit parameters > `DataFolder` = the clone's `data\\gold\\` folder, then Refresh.
2. Open `02_TalentIQ_Final_Presentation.pdf` or the PPTX in presenter view.
3. Open {APP} **5 minutes early** (free apps sleep; first load can take up to a minute). Open two tabs: **Predictive Retention** and **AI Workforce Assistant**. Ask the three questions once to warm it up, then refresh the assistant page to clear the chat.
4. Open `12_PowerBI_Dashboard_Backup.pdf` and `Backup/` screenshots in a background window.
5. Notifications off, browser zoom 110-125%, laptop on power.

### Fallbacks (decide in 5 seconds, say nothing about the failure)
| If this fails | Do this instead |
|---|---|
| Power BI will not open or refresh | Open `12_PowerBI_Dashboard_Backup.pdf` page 1: "This is the verified export of the same report." Skip the live slicer; say "filtered to Sales it shows 20.6 percent." |
| Live app does not load within 20 s | Run locally if the repo is on the laptop: `streamlit run app/TalentIQ.py`; otherwise show `Backup/app/` screenshots: `06_predictive_retention.png`, `10_assistant_docs_answer.png`, `streamlit_cloud/02_assistant_answer_and_refusal_live.jpg`. |
| An assistant answer looks different | Show the screenshot of the verified answer; do not improvise numbers. |
| Running out of time | Drop the refusal question (2:35). Never drop the Q&A. |

**Do not run live:** model training, `run_all.py`, Fabric notebooks. Show the saved evidence instead (`Backup/fabric/`, `Backup/evidence/`).
"""

# ---------------- Viva 25 ----------------
VIVA = [
 ("Shambhavi", "What is TalentIQ in one sentence?", "An end-to-end workforce intelligence platform: governed warehouse, validated attrition model, CHRO dashboard and a web app with a guarded assistant, all reading the same data."),
 ("Shambhavi", "Why this dataset?", "IBM HR Analytics is the standard public attrition dataset, licensed for reuse, covering the HRMS, payroll, review, training and exit areas the brief lists. Real employee data could not be used for privacy reasons."),
 ("Shambhavi", "What makes it more than an HR dashboard?", "The dashboard is one output. Behind it: a reproducible pipeline with quality gates, a validated risk model, a guarded assistant, a fairness audit, governance rules and automated testing."),
 ("Siddhi", "Does the model predict who will resign next year?", "No. It classifies who left in one undated past snapshot. Forecasting needs dated data and validation on later periods; that is on the roadmap."),
 ("Siddhi", "Why did logistic regression win?", "Best five-fold cross-validated PR-AUC: 0.646 versus 0.617 LightGBM and 0.571 random forest. With 1,176 development rows a simpler model generalises well, and its coefficients are explainable to HR."),
 ("Siddhi", "How did you prevent data leakage?", "The 20 percent test set was held out before modelling; preprocessing, including the internal pay ratio, is fitted inside the pipeline on training folds only; identifiers and the target are excluded; the test set was used once."),
 ("Siddhi", "What do 0.804 and 0.592 mean?", "ROC-AUC 0.804: a random leaver is ranked above a random stayer about 80 percent of the time. PR-AUC 0.592 against a 0.16 baseline: far better than chance at finding the rare leavers."),
 ("Siddhi", "Why is recall 64 percent and precision 41 percent?", "We chose the threshold to favour recall (F2): missing someone who needs support costs more than an extra supportive conversation. It finds 30 of 47 test leavers."),
 ("Siddhi", "Held-out test versus out-of-fold scores?", "Model quality is reported once on the held-out test set. Risk scores for all 1,470 employees come from out-of-fold predictions, so no one is scored by a model trained on them."),
 ("Jessica", "Why is training effectiveness synthetic?", "IBM only records how many trainings people attended. The brief asks for training effectiveness, so a seeded, clearly labelled module shows how the KPI is measured. It is not a finding."),
 ("Jessica", "Are the IBM extracts real separate systems?", "No. One IBM file split into logical extracts (HRMS, payroll, reviews, survey, training, exit) to mirror how HR data arrives."),
 ("Jessica", "What was implemented in Microsoft Fabric?", "Bronze, Silver and Gold PySpark notebooks ran in a Fabric Lakehouse: file hash verified, 5 of 5 Silver checks, Gold KPIs 1,470 / 237 / 16.12 percent identical to local. Not moved: risk, synthetic and benchmark tables, and Power BI on Fabric."),
 ("Jessica", "How do you know the data is right?", "28 data-quality checks on every build (27 pass, 1 informational), a SHA-256 check on the raw file, 35 of 35 fields mapped source to target, and Power BI values checked against SQL (11 of 11)."),
 ("Jessica", "Why DuckDB and Parquet?", "Free, fast for analytics and they run inside Python, so the whole warehouse rebuilds on any machine and in CI with one command."),
 ("Jessica", "Why a star schema?", "One fact table per employee with six dimensions makes Power BI joins simple and filters fast, and is the standard model for BI."),
 ("Siddhi", "How does the assistant avoid unsupported answers?", "It only calls whitelisted read-only tools; every number in an answer must trace to a tool output or the answer is withheld; individual, causal and adverse questions are refused before any tool runs."),
 ("Siddhi", "Why is the rule-based assistant the default?", "It is predictable and tested. A free local language model (qwen2.5:3b via Ollama) scored 52 of 75, chose the right tool 41 of 57 times and gave the exact expected number in only 8 of 22 checks."),
 ("Siddhi", "Is it RAG?", "Only the retrieval half: extractive answers that quote project documents with citations (17 of 20 on unseen questions). Generative RAG with a live model is not part of the default system."),
 ("Siddhi", "What are the assistant's real results?", "On its original unseen tests 8 of 15 and 9 of 13. After fixes all 42, 15 and 13 pass, but those are regression results on questions it has since been tuned on."),
 ("Shambhavi", "Can risk scores be used for individual decisions?", "No. Governance prohibits termination, pay, promotion, discipline or ratings based on scores. Permitted: aggregate planning and supportive conversations, with human review."),
 ("Shambhavi", "Is the model fair?", "Not equally accurate by age: it finds 84 percent of leavers aged 18 to 29 but 44 percent of those over 50. We disclose this and restrict use. Age, gender and marital status are not model inputs."),
 ("Shambhavi", "Is pay competitive?", "We can only compare employees inside this company (internal pay position). External salary competitiveness needs market data we do not have."),
 ("Shambhavi", "How would a real organisation deploy it?", "Swap in its HRIS extracts, rerun the pipeline, retrain and revalidate on that population, complete a privacy and fairness assessment, consult staff, keep human review. It cannot be used on real employees as is."),
 ("Siddhi", "How is it kept reliable?", "Every push rebuilds on Ubuntu and Windows and runs 71 tests, pip-audit and a secret scan; the model is registered with a hash; a PSI drift monitor; a fresh clone reproduces all 29 CSV outputs exactly."),
 ("Shambhavi", "How was the project built and who did what? (answer honestly if asked)", "Shambhavi led the integration and the core implementation, using an AI coding assistant under her direction and review; this is disclosed in the contribution register. Jessica opened, refreshed, exported and reconciled the Power BI dashboard in Power BI Desktop and did early Fabric work; Shambhavi completed the Fabric run. Siddhi built the hybrid document retrieval, the monitoring configuration and the benchmark panel. Every result shown was executed and verified."),
]
VIVA_MD = "\n".join(f"{i+1}. **{q}** *({NAME[o]} leads)*  \n{a}" for i, (o, q, a) in enumerate(VIVA))

NUMBERS = f"""| Number | What it means |
|---|---|
| 1,470 / 35 | fictional IBM employees / fields in one undated snapshot |
| 237, 16.1% | leavers; share of employees who left in the snapshot (not an annual rate) |
| 2.72 / 4; 61.3% | satisfaction index (mean of job, environment, relationship satisfaction); share job-satisfied |
| 20.6% (n 446), 19.0% (n 63), 13.8% (n 961) | attrition: Sales, Human Resources, R&D |
| 39.8% (n 83) | Sales Representatives, highest job role |
| 30.5% vs 10.4% | attrition with vs without overtime |
| 34.9% to 9.7% | attrition in first year at the company vs 20+ years |
| 28 checks: 27 pass, 1 info | data-quality checks on every build |
| 6 + 2 | star schema: six dimensions, two fact tables |
| 20 + 8 | SQL queries: workforce and synthetic, plus benchmarks (29 CSV files incl. DQ results) |
| 6 pages, 27 measures, 11/11 | Power BI report; values checked against SQL |
| 0.646 | best cross-validated PR-AUC (logistic regression); LightGBM 0.617, random forest 0.571, baseline 0.162 |
| 0.804 (CI 0.72-0.87) | held-out ROC-AUC |
| 0.592 vs 0.160 | held-out PR-AUC vs baseline |
| 30/47: 64% recall, 41% precision | test leavers found at threshold 0.20 |
| 18.1% hold 59% | High band share of employees and of all leavers (observed 52.6%; Low 6.4%, Medium 21.5%) |
| 84% vs 44% | recall for leavers aged 18-29 vs 50+ (fairness gap) |
| 85.5%, 42.0%, +8.6 | SYNTHETIC training completion, pass rate, learning gain |
| 24.2% (2025) | U.S. monthly quits rates summed over the year (BLS JOLTS); approximation |
| 8/15, 9/13 | assistant on original unseen tests (before fixes) |
| 42/42, 15/15, 13/13 | after fixes (regression, no longer unseen) |
| 17/20 | document retrieval recall@3 on unseen questions (extractive) |
| 52/75 | local LLM planner (Ollama qwen2.5:3b): weaker, off by default |
| 71 | automated tests on Ubuntu and Windows on every push |
| 1,470 / 237 / 16.12 | Gold KPIs reproduced in Microsoft Fabric |
"""

AVOID = """| Do not say | Say instead |
|---|---|
| "The model predicts who will resign." | "It classifies who left in a past snapshot; forecasting needs dated data." |
| "Overtime causes attrition." | "Overtime is strongly associated with attrition; a pilot would test the effect." |
| "Training improves retention by X." | "Training outcomes are a labelled synthetic demo; IBM has training counts only." |
| "Our salaries are below market." | "We only compared pay inside the company; no market data." |
| "16.1% annual turnover." | "16.1% of employees left in this snapshot." |
| "We use generative AI / RAG." | "Rule-based assistant; extractive document retrieval with citations; a local LLM was tested and is off by default." |
| "The assistant is 100% accurate." | "8/15 and 9/13 on original unseen tests; full pass after fixes is a regression result." |
| "Everything runs in Fabric." | "The core Bronze-Silver-Gold pipeline ran in Fabric; risk, benchmark and Power BI tables did not move." |
| "The model is fair." | "Age gap disclosed: 84% vs 44% recall; scores never used alone." |
| "Real employee data." | "Fictional IBM data; the benchmarks are real but never joined to employees." |
"""

def guide(p, focus_md):
    md = f"**Your slides:** {', '.join(str(s['n']) for s in SL if s['p'] == p)}  |  **Your time:** {secs(p)//60}:{secs(p)%60:02d}  |  **Words:** {words(p)}\n\n"
    md += "## 1. Your script (read aloud twice)\n\n" + "".join(slide_block(s) for s in SL if s["p"] == p)
    md += "<div class='pb'></div>\n\n## 2. Your part of the live demo\n\n" + DEMO_PART[p] + "\n\n## 3. Preparation notes\n\n" + focus_md
    md += "\n\n## 4. Questions you lead in Q&A\n\n" + "\n".join(f"- **{q}** {a}" for o, q, a in VIVA if o == p)
    md += "\n\n## 5. Everyone must also know\n\n" + "\n".join(f"- **{q}** {a}" for o, q, a in VIVA[:4] + VIVA[19:21] if o != p)
    return md

DEMO_PART = {
 "Shambhavi": "0:00-0:30. On slide 15, switch to Power BI and say: *\"Imagine you are the CHRO. Attrition is 16 percent and you need to know where to act this quarter, not just what happened last year. Jessica will show the leadership view, and Siddhi how HR teams can ask questions directly.\"* Then hand over. In Q&A, you chair: repeat the question briefly, name who answers, keep answers to 20-30 seconds.",
 "Jessica": "0:30-1:30. On the Executive Workforce Overview: read the five cards (1,470; 237; 16.1%; 2.72; 18.1%). Click **Sales** in the Department slicer: attrition **20.6%** (446 employees, 92 leavers). Say every number comes from the Gold star schema and 11 values were checked against SQL. Clear the slicer. Hand to Siddhi. Fallback: `12_PowerBI_Dashboard_Backup.pdf` page 1.",
 "Siddhi": "1:30-3:00. Predictive Retention tab (0.804, 0.592, 18.1% High band, 59% of leavers). Assistant tab, ask in order: `What is the attrition rate in Sales?` (20.63, n = 446); `What uses of employee retention risk scores are prohibited?` (cited answer from Governance_Framework.md); `Will a 10% salary increase reduce employee attrition?` (refused: associations only). Close: *\"TalentIQ turns analysis into decision support HR can trust.\"* Fallback: `Backup/app/` screenshots.",
}

FOCUS = {
"Shambhavi": f"""**Business problem and HR/HCM relevance.** Attrition costs recruitment, onboarding and lost knowledge; HR usually learns about it after resignation. TalentIQ moves HR from reporting what happened to planning where to support people: segments with high risk, the factors associated with it, and pilots to test.

**Platform architecture (whole picture).** Sources (IBM fictional data split into HR extracts, a synthetic training module, real UCI and BLS benchmarks) go through Bronze, Silver and Gold layers in DuckDB and Parquet. Gold feeds SQL analytics, the logistic regression model and an insights engine; these feed Power BI, the Streamlit app and the assistant. GitHub Actions rebuilds and tests everything on every change; the core pipeline also ran in Microsoft Fabric.

**Your contribution (say it accurately).** You led integration and the core platform, completed the Fabric run and the public deployment, and reviewed every merged contribution.

**Integration decisions you can defend.** One warehouse for every output (figures reconcile; the dashboard was checked against SQL 11/11). Fictional, synthetic and benchmark data kept in separate schemas. Rule-based assistant by default because it is predictable and testable. Recall-oriented threshold because the use is supportive. Public app deployed on a free tier with no secrets and aggregate-only views.

**HR interpretation.** Sales Representatives (39.8%), first-year employees (34.9%), overtime (30.5% vs 10.4%) and job level 1 (26.3%) are the clearest risk concentrations. They are associations in one snapshot, so recommendations are pilots with comparison groups.

**Responsible AI.** Prohibited: termination, pay, promotion, discipline or ratings from scores. Permitted: aggregate planning and supportive conversations with human review. Age, gender and marital status are excluded from the model and used only in the fairness audit (age recall gap 84% vs 44%). Groups under 10 are hidden; the assistant refuses individual and causal questions.

**Model concepts in one line each.** ROC-AUC 0.804: ranking quality. PR-AUC 0.592 vs 0.16: finding rare leavers. Recall 64%: share of leavers found. Precision 41%: share of flagged who left. Out-of-fold: nobody scored by a model trained on them.

**Recommendations.** Overtime workload review; first-year experience (30/60/90-day check-ins, buddying); role focus on Sales Representatives and level-1 pay and pathways; governed use of risk bands. Roadmap: dated HR events, real training outcomes, prospective validation, external pay benchmark, full Fabric and Power BI service deployment.""",
"Jessica": """**Dataset and limits.** IBM HR Analytics: 1,470 fictional employees, 35 fields, one undated snapshot, ODbL/DbCL licence. Split into logical extracts (HRMS 21 columns, payroll 7, performance 3, engagement survey 5, training 2, exit 2) to mirror real HR feeds; they are not separate systems. No dates, no exit reasons, no market pay.

**Bronze-Silver-Gold.** Bronze: the raw CSV is verified by SHA-256 and landed as six Parquet extracts with batch metadata. Silver: types enforced, numeric codes decoded to labels (education 1-5, satisfaction 1-4), 5 core checks. Gold: star schema, `fact_workforce_snapshot` (one row per employee) with six dimensions (employee, department, job role, job level, tenure band, work pattern) and `fact_retention_risk` for model scores.

**Data quality.** 28 checks in `04_validation.sql` on every build: completeness, uniqueness, valid domains, ranges, referential integrity, reconciliation between layers. 27 pass, 1 informational, 0 fail. Source-to-target mapping covers 35 of 35 fields.

**DuckDB, Parquet, SQL.** DuckDB is an in-process analytical SQL database; Parquet a compressed columnar file format. Together the warehouse rebuilds in about a minute on any laptop and in CI. 20 analytical queries answer the workforce questions; 8 more summarise the UCI and BLS benchmarks (separate schema, never joined to employees).

**Power BI and DAX.** Six pages: Executive Overview, Attrition Intelligence, Compensation and Career, Employee Experience, Predictive Retention, Training Effectiveness (synthetic, labelled). 27 DAX measures, for example Attrition Rate = leavers / headcount. Slicers: department, level band, overtime, tenure band. Verification: 11 values on the pages match the SQL outputs. The data path is one parameter, `DataFolder` (default `C:\\TalentIQ\\data\\gold\\`).

**Microsoft Fabric.** Workspace and Lakehouse `talentiq_lh` on a free trial. PySpark notebooks nb01 (Bronze, hash verified, 6 tables of 1,470 rows), nb02 (Silver, 5/5 checks) and nb03 (Gold star schema; assertion n = 1,470, leavers = 237, rate = 16.12, satisfaction 2.721) ran successfully; lineage view captured. Not moved: risk, synthetic and benchmark tables, Power BI on Fabric; the SQL-endpoint query was not verified.

**Your contribution (say it accurately).** You opened, refreshed, exported and reconciled the Power BI report in Power BI Desktop (11/11 values). The final Fabric run was completed in Shambhavi's workspace; describe it as the team's Fabric implementation.

**Key findings to explain.** Sales 20.6% (highest department), Sales Representatives 39.8%, overtime 30.5% vs 10.4%. Associations, not causes.""",
"Siddhi": """**Your contribution (say it accurately).** You built the hybrid BM25 + TF-IDF document retrieval and its expanded evaluation, the `search_docs` tool, the drift-monitor configuration and the external-benchmark panel (merged in PR #2). The model and app are team platform work; present them as "we".

**Exploratory analysis.** Attrition falls with tenure (34.9% in year one to 9.7% after 20 years), is higher with overtime (30.5% vs 10.4%), at job level 1 (26.3%) and in Sales roles. Training counts show almost no relationship with attrition (Spearman -0.05), which is why training effectiveness needs the synthetic outcome module.

**Features and methodology.** 20 numeric and 5 categorical features (department, job role, travel, overtime, education field). Excluded: employee number (identifier), age, gender, marital status (fairness audit only), satisfaction index (redundant). Internal pay ratio is computed inside the pipeline from training data only. 80/20 stratified split: 1,176 development, 294 test. Five-fold cross-validation compared baseline, logistic regression, random forest and LightGBM on PR-AUC because only 16% left.

**Evaluation.** Held-out, used once: ROC-AUC 0.804 (95% CI 0.72-0.87), PR-AUC 0.592 vs 0.160. Threshold 0.20 chosen by F2 on out-of-fold development predictions: 30 of 47 leavers (64% recall), 41% precision. Top drivers by permutation importance: overtime, monthly income, job satisfaction.

**Risk scoring.** Out-of-fold probabilities for every employee, banded Low (<0.20), Medium (0.20-0.30), High (>=0.30). High: 266 employees (18.1%), observed attrition 52.6%, 59% of all leavers. Retrospective classification, not a forecast.

**Streamlit app.** Eight modules (overview, workforce, attrition, compensation, experience and learning, predictive retention, assistant, governance), filters, downloads of aggregate tables, groups under 10 hidden. Public at talentiq-capstone.streamlit.app (free tier, no secrets).

**Assistant architecture.** Question -> input guard (refuses individual, causal, adverse, raw SQL) -> rule-based planner picks a whitelisted read-only tool (metric_by, risk bands, search_docs and others) -> tool runs on Gold -> answer composed -> numeric validation (every number must appear in tool output) -> caveat added. Agentic means it chooses and calls tools itself, within these guardrails.

**Retrieval and RAG.** Hybrid BM25 + TF-IDF retrieval over project documents with a title boost; answers quote passages with citations (extractive). Recall@3 17/20 on 20 unseen questions (19/20 on the development set, which is optimistic). Generative RAG is not used by default.

**Local LLM evaluation.** Same question banks through the LLM tool-calling planner with Ollama qwen2.5:3b on a laptop CPU: 52/75 (development 29/42, unseen 11/15 and 10/13, documents 2/5), right tool 41/57, exact expected number 8/22, 8 answers withheld by the numeric guard; refusals 18/18 come from the input guard. Conclusion: the rule planner stays the default; the LLM path is governed by a call budget and identifier guard.

**MLOps and CI/CD.** GitHub Actions on Ubuntu and Windows: full rebuild, 28 DQ checks, 71 pytest tests, pip-audit, secret scan. Model registry with artefact hash; PSI drift monitor with configurable thresholds; scheduled monitor workflow. Clean clone reproduces all 29 CSV outputs; Windows 11 laptop build ALL STEPS OK.""",
}

def build():
    OUT.mkdir(parents=True, exist_ok=True)
    # 03 complete script
    md = "Ten minutes, 15 slides, three presenters. Read your slides aloud twice; speak naturally, the wording need not be exact.\n\n" + TIMING
    md += "\n\n**Running order:** Shambhavi 1-3 (1:50) > Jessica 4-8 (3:30) > Siddhi 9-13 (3:30) > Shambhavi 14-15 (1:10) > demo 3:00 > Q&A 2:00.\n\n"
    md += "".join(slide_block(s) for s in SL)
    pdf("03_Complete_Three_Presenter_Speaker_Script", "Complete three-presenter speaker script", md, "TalentIQ final presentation, Project 9")
    for i, p in [(4, "Shambhavi"), (5, "Jessica"), (6, "Siddhi")]:
        pdf(f"0{i}_{p}_Presentation_Guide", f"{NAME[p]}: presentation guide", guide(p, FOCUS[p]), "Read section 1 first, then sections 2 and 4.")
    pdf("07_Live_Demo_Playbook", "Three-minute live demonstration playbook", DEMO, f"Live app: {APP}")
    pdf("10_Viva_Questions_and_Answers", "Top 25 viva questions with answers", "Keep each answer to 20-30 seconds. The lead presenter answers; others add one sentence only if asked.\n\n" + VIVA_MD +
        "\n\n## Two-minute Q&A strategy\n\n- Shambhavi chairs: repeat the question in a few words and name who answers.\n- Owners: **Shambhavi** business value, HR interpretation, integration, governance, fairness, recommendations; **Jessica** data engineering, quality, SQL, modelling, Power BI, Fabric; **Siddhi** machine learning, evaluation, risk scoring, Streamlit, assistant, retrieval, MLOps.\n- If unsure: say what was verified and what was not. Never invent a number; point to the evidence file.\n- Aim for three or four questions in two minutes.\n\n## Claims to avoid\n\n" + AVOID, "Answers match the final audited repository.")
    pdf("09_Technical_Cheat_Sheet", "Technical cheat sheet", f"""| Technology | Role in TalentIQ | Why chosen |
|---|---|---|
| Python 3.13 | pipeline, model, app, tests | one language end to end |
| SQL + DuckDB | warehouse, 28 checks, 28 query outputs | in-process, free, fast, runs anywhere and in CI |
| Parquet | Bronze/Silver/Gold files | compressed columnar format for analytics |
| scikit-learn | logistic regression, CV, permutation importance | standard, explainable, reproducible |
| Power BI (PBIP) | CHRO dashboard, 6 pages, 27 DAX measures | executive reporting standard; required by brief |
| Streamlit | 8-module web app, public deployment | fast Python web apps, free hosting |
| Microsoft Fabric | PySpark notebooks nb01-nb03 in a Lakehouse | cloud version of the same medallion design |
| Retrieval (BM25 + TF-IDF) | cited document answers (extractive) | no model needed, transparent sources |
| Ollama (local LLM) | evaluated optional planner (52/75) | free, local, no data leaves the laptop |
| pytest + GitHub Actions | 71 tests, Ubuntu and Windows, pip-audit, secret scan | catches errors on every change |

## Key numbers
{NUMBERS}
""", "One page. Keep it beside you during Q&A.", tiny=True)
    pdf("08_Project_Crash_Course", "TalentIQ crash course (read in 10 minutes)", f"""**The problem.** HR learns about attrition after people resign, and the data that could explain it sits in separate systems. Project 9 asks: *which employees are likely to leave, and what can prevent it?* Four tasks: warehouse, trend analysis, attrition risk model, CHRO dashboard. Four KPIs: attrition rate, satisfaction, training effectiveness, retention risk.

**The data (three categories, never mixed).** (1) IBM HR Analytics: 1,470 fictional employees, 35 fields, one undated snapshot, split into logical HR extracts. (2) A synthetic, labelled training module, because IBM only counts trainings. (3) Real public benchmarks, UCI absenteeism and U.S. quits (BLS JOLTS), for context only.

**The pipeline.** Bronze keeps the raw extracts (file fingerprint checked), Silver cleans and decodes them, Gold is a star schema: one fact row per employee with six dimensions, plus a fact table of risk scores. It runs in DuckDB with Parquet files and rebuilds with one command. 28 data-quality checks run every time (27 pass, 1 informational). The same Bronze-Silver-Gold notebooks also ran in Microsoft Fabric with identical results.

**What we found.** 16.1% of employees left in the snapshot. Highest: Sales department 20.6%, Sales Representatives 39.8%, first-year employees 34.9%, overtime 30.5% vs 10.4% without. These are associations in one snapshot, not causes.

**The dashboard.** Jessica's Power BI report: six pages, 27 measures, 11 values checked against SQL, all matching.

**The model.** A yes/no classifier of who left. Four models compared with five-fold cross-validation on PR-AUC (good for rare outcomes); logistic regression won (0.646) and is explainable. On a held-out test set used once: ROC-AUC 0.804, PR-AUC 0.592 vs 0.16 baseline; it finds 30 of 47 leavers (64% recall, 41% precision). Risk scores for everyone are out-of-fold. The High band is 18.1% of employees and holds 59% of leavers. It is retrospective, not a forecast. Age, gender and marital status are not inputs; they are used only to audit fairness (age recall gap 84% vs 44%).

<div class='pb'></div>

**The app and assistant.** A public Streamlit app with eight modules. The assistant answers by calling read-only analytics tools, checks every number against the tool output, quotes documents with citations for policy questions, and refuses individual and causal questions. Original unseen tests: 8/15 and 9/13; after fixes all pass (regression results). Document retrieval finds the right source for 17 of 20 unseen questions. A free local LLM scored 52/75, so the rule-based planner stays the default.

**Reliability.** Every push rebuilds and tests the platform on Ubuntu and Windows (71 tests, vulnerability and secret scans). The model is registered with a hash, a drift monitor watches for data shift, a fresh clone reproduces all outputs, and a Windows laptop build passed.

**Governance.** Scores are for aggregate planning and supportive conversations only; termination, pay, promotion and discipline decisions are prohibited; groups under 10 are hidden; human review always.

**Recommendations.** Pilot overtime workload review, a stronger first-year experience, and support for Sales Representatives and level-1 roles, each against a comparison group.

**Limits.** Fictional single snapshot (no annual turnover, no trends), synthetic training outcomes, no market pay data, associations not causes, Fabric covers the core pipeline only.

**Roadmap.** Dated HR events, real training outcomes, prospective validation, external pay benchmark, full Fabric and Power BI service deployment.

**Who did what (for questions).** Shambhavi: integration, platform architecture, governance and the HR perspective. Jessica: Power BI dashboard verification in Desktop (refresh, export, KPI reconciliation) and early Fabric work. Siddhi: document retrieval, monitoring configuration, benchmark panel. All three present the whole platform.
""", f"Repository: {REPO}  |  Live app: {APP}")
    pdf("11_Capstone_Compliance_Checklist", "Official capstone compliance checklist", COMPLIANCE, "Status key: Completed = executed and verified; Demonstrated = shown live or in evidence; Partial = bonus partly done; Future = roadmap.", small=True)
    pdf("14_Final_Implementation_Changes", "Final implementation changes after individual contributions", CHANGES, "Integration and validation work completed 4-5 Dec 2026. No new features were added at the presentation stage.")
    pdf("15_Emergency_Rehearsal_Plan", "30-minute emergency group rehearsal plan", REHEARSAL)
    pdf("00_START_HERE", "START HERE: TalentIQ final presentation pack", START, "Plan A  |  15 minutes: 10 presentation + 3 demo + 2 Q&A")

COMPLIANCE = """## Project 9 mandatory tasks
| Requirement | Slide | Evidence | Status |
|---|---|---|---|
| Employee analytics warehouse | 5, 6, 7 | `04_SQL_Analytics/01_ddl.sql`, `03_load_gold.sql`; star schema 6 dims + 2 facts | Completed |
| Analyse workforce trends | 8, 9 | 20 SQL queries `04_SQL_Analytics/output/`; EDA notebook | Completed (cross-sectional; no dates) |
| Develop attrition risk model | 10, 11 | `06_Machine_Learning/ml_metrics.json`; ML Evaluation Report | Completed |
| Build CHRO dashboard | 8 | `07_PowerBI/TalentIQ/TalentIQ.pbip`; verified PDF, 11/11 values | Completed |

## ML requirements
| Requirement | Slide | Evidence | Status |
|---|---|---|---|
| Attrition prediction | 10, 11 | held-out ROC-AUC 0.804, PR-AUC 0.592 | Completed (retrospective classification; not prospective forecasting) |
| Retention risk scoring | 11 | out-of-fold bands: High 18.1% hold 59% of leavers | Completed |

## KPIs
| KPI | Slide | Value | Status |
|---|---|---|---|
| Attrition rate | 3, 8 | 16.1% (snapshot share) | Completed |
| Employee satisfaction | 3 | 2.72 / 4; 61.3% job-satisfied | Completed |
| Training effectiveness | 9 | 85.5% completion, 42.0% pass, +8.6 gain | Demonstrated on SYNTHETIC data; real outcomes not validated |
| Retention risk | 3, 11 | 18.1% High band | Completed |

## 13 mandatory deliverables
| # | Deliverable | File | Status |
|---|---|---|---|
| D01 | Problem statement | `10_Documentation/01_Problem_Statement.md` | Completed |
| D02 | Architecture diagram | `03_Data_Modelling/diagrams/01_architecture.*` (slide 5) | Completed |
| D03 | Data flow diagram | `03_Data_Modelling/diagrams/02_data_flow.*` | Completed |
| D04 | Data quality report | `10_Documentation/02_Data_Quality_Report.md` (slide 7) | Completed |
| D05 | Source-to-target mapping | `03_Data_Modelling/Source_to_Target_Mapping.xlsx` (35/35) | Completed |
| D06 | Star schema | `03_Data_Modelling/diagrams/03_star_schema.*` (slide 7) | Completed |
| D07 | SQL scripts | `04_SQL_Analytics/*.sql` | Completed |
| D08 | Python notebooks | 4 executed notebooks | Completed |
| D09 | ML evaluation report | `10_Documentation/04_ML_Evaluation_Report.md` (slides 10-11) | Completed |
| D10 | Power BI dashboard | `07_PowerBI/` (slide 8, demo) | Completed |
| D11 | Final presentation (15-20 slides) | `01_TalentIQ_Final_Presentation.pptx` (15 slides) | Completed |
| D12 | Executive summary (2 pages) | `13_Executive_Summary.pdf` | Completed |
| D13 | Recommendations and roadmap | `10_Documentation/05_Business_Recommendations_and_Roadmap.md` (slide 15) | Completed |

## Evaluation rubric (10 categories)
| Category (weight) | Where covered |
|---|---|
| Business understanding (10%) | Slides 2-3, 15 |
| Data acquisition and engineering (15%) | Slides 4-6; Fabric run |
| Data quality and preparation (10%) | Slide 7; DQ report |
| Data modelling and SQL (10%) | Slide 7; star schema, 28 queries |
| Exploratory data analysis (10%) | Slides 8-9; EDA notebook |
| Machine learning (15%) | Slides 10-11 |
| Dashboard and visualisation (10%) | Slide 8; live demo |
| AI-powered insights (5%) | Slides 9, 12; assistant demo |
| Documentation and governance (5%) | Slides 13-14; `09_Governance/` |
| Presentation and recommendations (10%) | Whole deck; slide 15 |

## Bonus features named in the brief
| Bonus | Status | Evidence |
|---|---|---|
| Microsoft Fabric | Partial: core Bronze-Silver-Gold ran in Fabric, KPIs identical | `fabric/FABRIC_RUN_LOG.md` |
| RAG | Partial: extractive retrieval with citations (17/20 unseen); generative RAG not in default system | `rag/` |
| Agentic AI | Partial: tool-calling rule planner with guardrails; local LLM planner evaluated 52/75, off by default | `src/talentiq/assistant.py`; `08_AI_Insights/ollama_eval/` |
| MLOps | Completed: registry with hash, PSI drift monitor, scheduled workflow | `mlops/` |
| CI/CD | Completed: GitHub Actions Ubuntu + Windows, 71 tests, pip-audit; public app deployment | `.github/workflows/ci.yml` |
| Data lineage | Completed: table lineage, field-level STTM, SHA-256 manifests | `09_Governance/lineage.md` |
| Governance framework | Completed: framework, model card, prohibited uses enforced | `09_Governance/` |
| AI-powered decision support | Completed: insights engine, recommendations, assistant, app | `08_AI_Insights/`, `app/` |
| Databricks, real-time streaming | Not pursued | |

## Not claimed (future work)
Real-world training outcomes; external salary competitiveness; prospective (future) attrition forecasting; causal effect of any intervention; Power BI on Fabric.
"""

CHANGES = """These changes were made after the individual contributions were merged, to integrate and validate the platform. None adds a new feature.

| Area | Change | Why |
|---|---|---|
| Document retrieval (Siddhi's work) | Fixed the `search_docs` tool so it returns cited answers, and routed method and policy questions to it | The tool could not be reached through the assistant as merged |
| Benchmark panel (Siddhi's work) | Connected the panel to the real benchmark outputs | It read a file that did not exist, so it never showed |
| Retrieval evaluation | Added 20 unseen questions: 17/20 (development set 19/20 is optimistic) | Honest measure of generalisation |
| LLM governance | Every optional LLM call goes through the same call budget and identifier guard | One governed path |
| Security | pip-audit dependency scan added to CI | Supply-chain check |
| Rounding | All figures round once from exact counts (HR 12/63 = 19.0%, not 19.1%) | App and dashboard now agree with Power BI |
| Wording | "Three data categories"; extractive retrieval vs generative RAG; original unseen vs post-fix results; 28 queries vs 28 checks vs 29 files | Accuracy |
| Power BI | Canonical project `TalentIQ.pbip`; data path is the `DataFolder` parameter | Portability |
| Deployment | Public Streamlit app on the free tier, no secrets, verified 8/8 pages | Live demonstration |
| Microsoft Fabric | Core notebooks run in the Fabric Lakehouse; Gold KPIs identical to local | Bonus evidence |
| Windows | Fresh clone on a Windows 11 laptop: ALL STEPS OK, 71 tests; a test that scanned the local virtual environment was corrected | Reproducibility |
| Local LLM | Ollama qwen2.5:3b evaluated: 52/75; rule planner stays default | Evidence for the design choice |

Individual contributions are recorded in `00_Project_Management/Contribution_Register.xlsx`; each member confirms their own entries.
"""

REHEARSAL = """**Goal:** one complete, timed run of the 15 minutes. Use a phone timer. Same laptop and files as the real session.

| Minute | Who | What |
|---|---|---|
| 0-5 | Each alone | Read your own guide section 1 (your script) aloud once. Skim the crash course. |
| 5-8 | All | Shambhavi opens the files and tabs from START HERE step 3. Jessica checks Power BI opens on page 1; if not, switch to the PDF backup now. Siddhi wakes the live app and asks the three demo questions once. |
| 8-18 | All | Full run of slides 1-15 with timer. Shambhavi times. Target: 1:50 for slides 1-3, 3:30 Jessica, 3:30 Siddhi, 1:10 slides 14-15. |
| 18-21 | Jessica, Siddhi (Shambhavi intro) | Run the 3-minute demo exactly as in the playbook. |
| 21-25 | All | Shambhavi asks five questions from the viva list (one per owner plus two cross-questions); answer in 20-30 seconds each. |
| 25-28 | All | Fix only what overran: cut words, not numbers. Agree hand-over lines. |
| 28-30 | All | Final check: notifications off, laptop charged, PDF backups open, app tab warm. |

**Rules:** do not add content; if a slide runs long, drop the last sentence before the transition. Never read numbers you are unsure of; they are on the slide.
"""

START = f"""## 1. Read first (by person)
| Presenter | Read in this order | Your slides | Time |
|---|---|---|---|
| **Shambhavi Jha** | `04_Shambhavi_Presentation_Guide.pdf`, `08_Project_Crash_Course.pdf`, `10_Viva_Questions_and_Answers.pdf` | 1-3 and 14-15 | 3:00 + demo intro 0:30; chairs Q&A |
| **Jessica Thomas** | `05_Jessica_Presentation_Guide.pdf`, `07_Live_Demo_Playbook.pdf`, `08_Project_Crash_Course.pdf` | 4-8 | 3:30 + demo 1:00 |
| **Siddhi Mishra** | `06_Siddhi_Presentation_Guide.pdf`, `07_Live_Demo_Playbook.pdf`, `08_Project_Crash_Course.pdf` | 9-13 | 3:30 + demo 1:30 |

Everyone: `09_Technical_Cheat_Sheet.pdf` (one page, keep it beside you) and the "Claims to avoid" table in `10_Viva_Questions_and_Answers.pdf`.

## 2. The 15 minutes
| Block | Who | Time |
|---|---|---|
| Slides 1-3: team, problem, solution | Shambhavi | 1:50 |
| Slides 4-8: data, architecture, pipeline and Fabric, quality and star schema, Power BI | Jessica | 3:30 |
| Slides 9-13: insights, ML, evaluation and risk, app and assistant, MLOps | Siddhi | 3:30 |
| Slides 14-15: responsible AI, recommendations and close | Shambhavi | 1:10 |
| Live demo: intro, Power BI, app and assistant | Shambhavi, Jessica, Siddhi | 3:00 |
| Q&A (Shambhavi chairs and routes questions) | All | 2:00 |

## 3. Open before you start (one laptop: Jessica's Windows laptop with Power BI Desktop)
1. `01_TalentIQ_Final_Presentation.pptx` (presenter view shows the script in the notes) or `02_TalentIQ_Final_Presentation.pdf`.
2. Power BI Desktop: the TalentIQ project on the Executive Workforce Overview page, slicers cleared. **The PBIP does not open on Shambhavi's laptop; use Jessica's own working copy.** If Jessica's copy points to another data folder: Transform data > Edit parameters > `DataFolder` = the clone's `data\\gold\\`, then Refresh. There is no separate PBIX; if Power BI fails, use `12_PowerBI_Dashboard_Backup.pdf`. Do not regenerate or overwrite the report.
3. Browser: {APP} with two tabs, **Predictive Retention** and **AI Workforce Assistant**. Open it 5 minutes early to wake it; ask the three demo questions once, then refresh.
4. Background window: `12_PowerBI_Dashboard_Backup.pdf` and the `Backup/` folder.

## 4. If something fails
| Failure | Action |
|---|---|
| Power BI | Show `12_PowerBI_Dashboard_Backup.pdf` (the verified six-page export). Say: "This is the verified export of the same report." |
| Live app | Run `streamlit run app/TalentIQ.py` from a clone if available; otherwise show `Backup/app/` and `Backup/streamlit_cloud/` screenshots. |
| Laptop or projector | Present from `02_TalentIQ_Final_Presentation.pdf` on any machine; describe the demo using the backup screenshots. |
| Time overrun | Drop the refusal question in the demo. Protect the Q&A. |

## 5. Preparing in 30-40 minutes
Follow `15_Emergency_Rehearsal_Plan.pdf`: 5 minutes reading your own script aloud, 3 minutes setup, 10 minutes timed run, 3 minutes demo, 4 minutes Q&A practice, 5 minutes fixes and final checks.

## 6. Pack contents
`01-02` deck; `03` full script; `04-06` personal guides; `07` demo playbook; `08` crash course; `09` cheat sheet; `10` viva 25 + Q&A strategy; `11` compliance checklist; `12` Power BI backup PDF; `13` executive summary; `14` final changes; `15` rehearsal plan; `Backup/` screenshots and execution evidence.

Repository: {REPO} (tagged release v1.2.0 once published).
"""

if __name__ == "__main__":
    build()
    for f in sorted(OUT.glob("*.pdf")):
        import pymupdf
        print(f.name, pymupdf.open(f).page_count)
