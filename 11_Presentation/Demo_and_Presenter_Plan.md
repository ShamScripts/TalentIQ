# TalentIQ final presentation: allocation and live demo sequence (4 Dec 2026)

Allocation is **provisional**: each member presents only work they built or validated (record it in `Contribution_Register.xlsx` first). Slide owners come from `11_Presentation/build/presenters.json`; change that file and regenerate the deck if the team agrees a different split. Detailed questions and answers: `Viva_Question_Bank.md`.

## Allocation (20 slides, about 15 minutes plus a 5-minute demo)

| Member | Slides | Topics | Before presenting, validate |
|---|---|---|---|
| Shambhavi Jha | 1, 3, 4, 12, 17, 19 (+2, 20 shared) | Title, business problem, scope and status, training effectiveness, AI insights and governance, recommendations and roadmap | Governance framework; insights report; current status of every deliverable (`STATUS.md`); Fabric status (`fabric/FABRIC_RUN_LOG.md`) |
| Jessica Thomas | 5, 6, 7, 8, 9, 16 (+2, 20 shared) | Dataset, architecture, data flow, data quality, star schema, **Power BI** | Run `python run_all.py`; read the DQ report; her own Power BI report and `verification.json` |
| Siddhi Mishra | 10, 11, 13, 14, 15, 18 (+2, 20 shared) | Findings (tenure, workload), ML method, evaluation, risk and explainability, web app and assistant | S0 Windows build; `10_Documentation/04_ML_Evaluation_Report.md`; run the Streamlit app and try 5 assistant questions |

Shared: slide 2 (each member introduces their own perspective; Siddhi supplies hers) and slide 20 (one closing line each).

Timing guide: about 45 seconds per content slide; slides 4, 8, 14 and 16 may take 60 to 90 seconds.

## Live demo sequence (5 minutes; one driver, others narrate)

| # | Time | Driver | Show | Say | Fallback if it fails |
|---|---|---|---|---|---|
| 1 | 0:00-0:40 | Jessica | Terminal log of `python run_all.py` ending `ALL STEPS OK`; the DQ results table | One command rebuilds everything from the hash-verified raw file; 27 pass, 0 fail | Screenshot of the GitHub Actions run (Ubuntu and Windows green) |
| 2 | 0:40-2:00 | Jessica | Power BI page 1, Executive Workforce Overview; slicer Department = Sales | Every card filters through the star schema; KPI definitions panel | Exported PDF page (`07_PowerBI/exports/`). If Power BI is not verified, say so and skip to step 3 |
| 3 | 2:00-2:40 | Jessica | Attrition Intelligence: overtime and job role | Overtime 30.5% vs 10.4%: an association, not a cause | Deck slide 11 |
| 4 | 2:40-3:30 | Siddhi | Predictive Retention page (or Streamlit risk module) | Bands: High 266 staff with 52.6% observed attrition; aggregate use only; the warning text | Deck slides 14-15 |
| 5 | 3:30-4:20 | Siddhi | Streamlit app: hypothetical-profile explorer; one assistant question, one refused question | Same warehouse and model; assistant is rule-based with guardrails | Deck slide 18 |
| 6 | 4:20-5:00 | Shambhavi | `08_AI_Insights/AI_Insights_Report.md`: one grounded insight; governance prohibited uses | Every AI-drafted number is machine-checked | Deck slide 17 |

Optional (only if verified by the day and time allows, 30 s, Shambhavi): Fabric workspace lineage view or the Warehouse row-count query.

## Preparation checklist (all three, 4 Dec evening)
- [ ] Each laptop: fresh clone, `python run_all.py` ends `ALL STEPS OK`, `streamlit run app/TalentIQ.py` opens.
- [ ] Power BI Desktop open on Jessica's laptop with the verified report; exported PDF ready as fallback.
- [ ] Demo windows pre-opened in order; screen resolution and font size checked on the projector or shared screen.
- [ ] One timed rehearsal of slides plus demo; agree who takes which viva section (bank sections A-H).
- [ ] Each member reads the status words in the bank (verified, partially implemented, pending) and uses them precisely.
