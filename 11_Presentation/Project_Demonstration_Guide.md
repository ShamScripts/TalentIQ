# TalentIQ: project demonstration guide (final, 5 Dec 2026)

TalentIQ is presented as **one workforce intelligence platform** in four acts: why it exists, the trusted foundation, what it reveals, and how it turns insight into supportive action. Every view (dashboard, app, assistant) reads the same governed warehouse.

The presenter allocation is **provisional**: each member presents only work they built or validated, recorded in `00_Project_Management/Contribution_Register.xlsx`. Slide owners come from `11_Presentation/build/presenters.json`; if the team changes them, edit that file and run `npm run deck`. Speaking points are in each slide's speaker notes; questions and answers are in `Viva_Question_Bank.md`.

## 1. Before the day (all three)
- [ ] Fresh clone; `pip install -r requirements.txt`; `python run_all.py` ends with `ALL STEPS OK`.
- [ ] `streamlit run app/TalentIQ.py` opens at http://localhost:8501.
- [ ] Jessica: Power BI Desktop open on the verified report, `DataFolder` set; exported PDF (`07_PowerBI/exports/`) ready as fallback.
- [ ] Windows pre-opened in demo order; display scaling checked on the shared screen.
- [ ] One timed rehearsal (about 15 minutes of slides plus 5 minutes of demo). Agree who leads each viva section.
- [ ] Use status words exactly: **verified** (executed with evidence), **partially implemented**, **pending**. Do not present anything as finished that the status slide (19) lists as not yet verified.

## 2. Slide allocation and storyline (20 slides)

| Act | # | Slide | Presenter | One-line message |
|---|---|---|---|---|
| 1 Why TalentIQ | 1 | Title | Shambhavi | One platform from trusted HR data to supportive action; the employee data is fictional |
| | 2 | Perspectives and philosophy | All three | Each member gives their own perspective in one sentence |
| | 3 | Who will leave, and what can prevent it? | Shambhavi | Understand, predict, act |
| | 4 | TalentIQ at a glance | Shambhavi | Four layers built on one governed warehouse; status chips |
| 2 The foundation | 5 | Three data categories, three purposes | Jessica | IBM core (fictional), synthetic training demo, real external context: never mixed |
| | 6 | Architecture | Jessica | One warehouse feeds every experience; Fabric status as on the slide |
| | 7 | Data flow | Jessica | Trace OverTime from source to screen |
| | 8 | Data quality | Jessica | 28 checks, 0 failures, negative tests |
| | 9 | Star schema | Jessica | One row per employee; no invented dates |
| 3 What we learned | 10 | First year and entry level | Siddhi | 34.9% attrition with up to one year of tenure; associations |
| | 11 | Workload and role | Siddhi | Overtime 30.5% vs 10.4%; 40 of 65 in the highest segment |
| | 12 | Training effectiveness | Shambhavi | Not measurable from IBM data; synthetic demo shows the capability |
| | 13 | External context | Siddhi | U.S. quits peaked in 2022; context, not comparison |
| 4 Insight to action | 14 | Model | Siddhi | ROC-AUC 0.804, PR-AUC 0.592 vs 0.160; no leakage |
| | 15 | Risk bands | Siddhi | High band: 59% of leavers in 18.1% of staff; fairness gap disclosed |
| | 16 | CHRO dashboard | Jessica | Same warehouse, same numbers (claim reconciliation only if verified) |
| | 17 | Web app and assistant | Siddhi | Self-service on the same numbers; rule-based, guarded |
| | 18 | Responsible by design | Shambhavi | Scores start conversations; they never make decisions |
| | 19 | Recommendations, status, roadmap | Shambhavi | Pilot, measure, scale; read the status box exactly |
| | 20 | Understand, then support | All three | One closing line each |

## 3. Live demonstration (5 minutes, after slide 17 or at the end)

| # | Time | Driver | Show | Say | If it fails |
|---|---|---|---|---|---|
| 1 | 0:00-0:40 | Jessica | Terminal: end of `python run_all.py` (`ALL STEPS OK`) and the DQ table | One command rebuilds the platform from the hash-verified file | GitHub Actions run page (Ubuntu and Windows green) |
| 2 | 0:40-2:00 | Jessica | Power BI page 1; slicer Department = Sales | Every card filters through the star schema | Exported PDF page. If Power BI is not verified, say so and go to step 3 |
| 3 | 2:00-2:40 | Jessica | Attrition Intelligence: overtime and role | Strongest association, not a cause | Slide 11 |
| 4 | 2:40-3:30 | Siddhi | Streamlit risk module (or Power BI Predictive Retention page) | Bands for aggregate planning; read the warning text | Slide 15 |
| 5 | 3:30-4:20 | Siddhi | Streamlit assistant: one metric question, one cited documentation answer, one refused question; then the benchmark panel on the overview page | Answers only through guarded tools; rule-based | Slide 17 |
| 6 | 4:20-5:00 | Shambhavi | `08_AI_Insights/AI_Insights_Report.md`: one grounded insight; prohibited uses | Every AI-drafted number is machine-checked | Slide 18 |

Suggested assistant questions (tested 5 Dec: Sales from a clean clone, the documentation answer in the screenshot run, the refusal in the evaluation bank): "What is the attrition rate in Sales?" (20.63%, n = 446), "What uses of risk scores are prohibited?" (cited answer from the governance documents) and "Will a 10% raise reduce attrition?" (refused: causal).

Optional, only if verified by the day (30 s, Shambhavi): the Fabric workspace lineage view or the Warehouse row-count query. Present it exactly as `fabric/FABRIC_RUN_LOG.md` records it.

## 3a. Offline fallbacks (no internet needed)

Everything in the live demonstration runs locally: the app serves on `localhost`, Power BI reads local Gold files, and the assistant is rule-based with no network calls. Internet is needed only for the GitHub Actions page and the hosted app (https://talentiq-capstone.streamlit.app).

| Level | When to use | What to show |
|---|---|---|
| 1. Live, local | Default | `streamlit run app/TalentIQ.py` and Power BI Desktop, both started **before** the session |
| 1b. Live app, hosted | Presenting laptop cannot run Python, internet available | https://talentiq-capstone.streamlit.app (open it 5 minutes early to wake it) |
| 2. Live app, no Power BI | Power BI fails to open or refresh | Power BI exported PDF (`07_PowerBI/exports/TalentIQ_report_verified.pdf`), then the Streamlit app |
| 3. Static, no live software | Laptop or projector problem | Presentation PDF on a USB drive and in email; app screenshots `13_Portfolio/screenshots/app/` (8 pages, benchmark panel, cited assistant answer); Power BI page PNGs `07_PowerBI/exports/` |
| 4. Paper | Total failure | Printed 2-page executive summary; speak to slides 4, 11, 15, 17 |

Pre-flight, 30 minutes before (one laptop plus one backup laptop with the same clone):
- [ ] `python run_all.py` finished with `ALL STEPS OK` on the presenting laptop (or show the saved log).
- [ ] App open at http://localhost:8501 on the assistant page; the three suggested questions asked once (warms the cache).
- [ ] Power BI open and refreshed; if the clone is not at `C:\TalentIQ`, set *Transform data > Edit parameters > DataFolder* first.
- [ ] Presentation PDF, Power BI PDF and screenshots copied to a USB drive.
- [ ] Notifications off; screen resolution tested on the projector; terminal font enlarged.

## 4. Questions
Route each question to its section lead in `Viva_Question_Bank.md` (A and G-governance: Shambhavi; B, C, F: Jessica; D, E, G-app: Siddhi; H: Shambhavi for Fabric, Siddhi for MLOps). If nobody recorded the answer, say "we did not measure that".
