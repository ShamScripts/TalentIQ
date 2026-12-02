"""TalentIQ web application (Streamlit). Run from the repository root:  streamlit run app/TalentIQ.py
Reads the Gold warehouse, SQL outputs and saved model artifacts. No hard-coded results. Aggregate views only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import streamlit as st  # noqa: E402

st.set_page_config(page_title="TalentIQ | Workforce Intelligence", page_icon="◆", layout="wide")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from talentiq.bootstrap import ensure_warehouse  # noqa: E402

with st.spinner("Preparing the TalentIQ warehouse (first run only)..."):
    ensure_warehouse()
import talentiq_ui as ui  # noqa: E402

ui.setup()
pg = st.navigation({"Overview": [st.Page(ui.page_overview, title="Executive Overview", icon="📊", default=True)],
                    "Analytics": [st.Page(ui.page_workforce, title="Workforce Analytics", icon="👥"), st.Page(ui.page_attrition, title="Attrition Intelligence", icon="📉"),
                                  st.Page(ui.page_comp, title="Compensation & Career", icon="💼"), st.Page(ui.page_experience, title="Experience & Learning", icon="🎓")],
                    "Intelligence": [st.Page(ui.page_risk, title="Predictive Retention", icon="🎯"), st.Page(ui.page_assistant, title="AI Workforce Assistant", icon="💬")],
                    "Trust": [st.Page(ui.page_governance, title="Governance & Transparency", icon="🛡️")]})
pg.run()
