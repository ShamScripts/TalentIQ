# Deploying the TalentIQ app (owner: Siddhi Mishra). Do not deploy publicly without all three members' approval.

## Streamlit Community Cloud
1. Repository: public `ShamScripts/TalentIQ`. A public repo does **not** mean a public app: when deploying, restrict viewers in the app's sharing settings,
   and make the app public only with all three members' approval. Verify current plan limits on the Streamlit site before relying on them.
2. share.streamlit.io > Create app > repo `ShamScripts/TalentIQ`, branch `main`, main file `app/TalentIQ.py`, Python 3.13.
3. Secrets: paste `.streamlit/secrets.toml.example` values (LLM stays disabled by default).
4. Access: keep the app **private / viewer-restricted** until approval. Data is fictional and public, but labelling and claims must be reviewed first.
5. Evidence: app URL, a screenshot of each page from the deployed app, and the deploy log.

## Docker (alternative)
`docker build -t talentiq .` then `docker run -p 8501:8501 talentiq`; health check at `/_stcore/health`.

## Acceptance
All 8 pages load on the deployed app; filters work; assistant refuses unsafe questions; no secrets in the repo or logs.
