# Streamlit deployment readiness review | 5 Dec 2026

**Decision needed from the team:** approve (or decline) a **public** deployment on Streamlit Community Cloud. Nothing has been deployed.

| Check | Result | Evidence |
|---|---|---|
| Starts from the repository alone | **Pass.** Fresh clone of `main`, fresh virtual environment, `requirements.txt` only, **no pipeline run**: all 8 pages render with no errors; the assistant answers "attrition rate in Sales" with 20.63% | Clean-clone test, 5 Dec (headless Chrome) |
| Resources | **Pass.** Peak memory 391 MB after loading all 8 pages; repository 30 MB excluding history | Measured on the clean clone |
| Secrets | **Pass.** No keys in the repository; CI secret scan and GitGuardian clean; `.streamlit/secrets.toml` is git-ignored (only `.example` committed). The LLM planner needs `ANTHROPIC_API_KEY` **and** `TALENTIQ_USE_LLM=1`; neither will be set, so the deployed app uses the rule-based planner and cannot incur API charges | `.gitignore`, CI log, `assistant.default_assistant` |
| Dependencies | **Pass.** Pinned versions; pip-audit in CI reports no known vulnerabilities | CI run on `main` |
| Privacy | **Pass.** IBM data is fictional; no real employee data anywhere. App and assistant return aggregates only; groups under 10 employees are suppressed; downloads are aggregate CSVs; individual-employee and adverse-action questions are refused | `assistant.MIN_GROUP = 10`, guardrail tests |
| Licensing | **Pass with attribution.** IBM HR Analytics: ODbL 1.0 / DbCL 1.0 (attribution and share-alike for the database); UCI Absenteeism: CC BY 4.0 (attribution); BLS JOLTS: public domain (cite BLS). Attributions are shown in the app (IBM licence on the sidebar and governance page; UCI and BLS sources and licences in the overview's benchmark panel) and in `DATA_SOURCES.md`. Code licence not yet chosen (see README) | `DATA_SOURCES.md` |
| Cost | **Free.** Streamlit Community Cloud has no paid tier; it allows unlimited public apps and one private app per workspace. Apps sleep when idle and wake on the next visit (about 30-60 s) | docs.streamlit.io (checked 5 Dec 2026) |
| Python version | Select **3.13** under *Advanced settings* (the platform default is 3.12; the build is verified on 3.13) | docs.streamlit.io |
| Misinterpretation risk | Mitigated: every page labels the data as fictional and associations as not causal; the governance page lists prohibited uses | App pages |

**Residual risks if public:** anyone can view the app (acceptable: the data is fictional and public); the app may be asleep when the examiner opens it (open it a minute before the demonstration, and keep the local run as the fallback); Streamlit's free-tier terms can change.

## Steps (account owner, about 10 minutes, no payment details needed)
1. Sign in at https://share.streamlit.io with GitHub (the account that can see `ShamScripts/TalentIQ`).
2. *Create app* > repository `ShamScripts/TalentIQ`, branch `main`, main file `app/TalentIQ.py`, app URL e.g. `talentiq-capstone`.
3. *Advanced settings*: Python **3.13**; leave Secrets **empty**.
4. Deploy, wait for the build, then open all 8 pages and ask one answered and one refused question.
5. Visibility: public (if approved) or *Only specific people can view this app*.
6. Record the URL in `00_Project_Management/integration_status.json` (`streamlit_deploy`) and take one screenshot of the deployed app as evidence.
