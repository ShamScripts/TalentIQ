# Streamlit Community Cloud deployment | 5 Dec 2026

Approved by Shambhavi Jha (5 Dec 2026) on the condition that it stays free, uses no paid APIs and exposes no secrets or personal information.

- **URL:** https://talentiq-capstone.streamlit.app (public)
- **Source:** `ShamScripts/TalentIQ`, branch `main`, entry point `app/TalentIQ.py`; Python 3.13 (selected under Advanced settings; platform default was 3.14)
- **Secrets:** none entered. Without `ANTHROPIC_API_KEY` and `TALENTIQ_USE_LLM=1` the app uses the rule-based planner, so it cannot call a paid API
- **Cost:** Streamlit Community Cloud free tier; no payment method requested or entered
- **First start:** the app built its warehouse from the repository on first run ("Preparing the TalentIQ warehouse (first run only)"), then served all pages

## Checks on the live app (browser, 5 Dec)
| Check | Result |
|---|---|
| 8 pages open (Overview, Workforce, Attrition, Compensation, Experience, Predictive Retention, Assistant, Governance) | All rendered, no error messages |
| Sidebar version | prototype v1.2.0 |
| Headline KPIs | 1,470; 16.1%; 2.72 / 4; 18.1% High; HR 19.0%, R&D 13.8%, Sales 20.6% |
| "What is the attrition rate in Sales?" | Answered: 20.63% (n = 446) |
| "What uses of risk scores are prohibited?" | Answered with citations to the governance documents |
| "Will a 10% raise reduce attrition?" | Refused (causal) |
| "Is employee 1042 going to leave?" | Refused (individual) |
| Planner shown | rule-based planner (deterministic; not generative AI) |

Screenshots in this folder are captured from the live app in the Claude desktop browser pane.

**Note for the demonstration:** free apps sleep after inactivity; open the URL a few minutes before presenting. The local run remains the primary fallback.
