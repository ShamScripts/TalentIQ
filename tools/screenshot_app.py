"""Capture real screenshots of every TalentIQ app page (requires a running server on :8501 and Chrome)."""
import sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = Path(__file__).resolve().parents[1] / "13_Portfolio/screenshots/app"
PAGES = [("", "01_executive_overview"), ("page_workforce", "02_workforce_analytics"), ("page_attrition", "03_attrition_intelligence"),
         ("page_comp", "04_compensation_career"), ("page_experience", "05_experience_learning"), ("page_risk", "06_predictive_retention"),
         ("page_assistant", "07_ai_assistant"), ("page_governance", "08_governance")]
with sync_playwright() as p:
    import os
    chrome = os.environ.get("CHROME_PATH")
    b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"]) if chrome else p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1440, "height": 2400}, device_scale_factor=1)
    for path, name in PAGES:
        pg.goto(f"http://localhost:8501/{path}", wait_until="networkidle")
        pg.wait_for_selector("[data-testid='stAppViewContainer']", timeout=30000)
        time.sleep(6)
        if name == "07_ai_assistant":
            for q in ["Which department has the highest attrition?", "Will a 10% raise reduce attrition?"]:
                pg.get_by_placeholder("Ask a workforce question (aggregates only)").fill(q)
                pg.keyboard.press("Enter"); time.sleep(4)
        pg.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
        print("saved", name)
    b.close()
