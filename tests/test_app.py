"""Headless smoke tests: every app page renders without exceptions (Streamlit AppTest)."""
import pytest
from streamlit.testing.v1 import AppTest

PAGES = ["page_overview", "page_workforce", "page_attrition", "page_comp", "page_experience", "page_risk", "page_assistant", "page_governance"]


def _script(page_name):
    import sys
    from pathlib import Path
    root = Path.cwd()
    sys.path.insert(0, str(root / "app"))
    import talentiq_ui as ui
    ui.setup()
    getattr(ui, page_name)()


@pytest.mark.parametrize("page", PAGES)
def test_page_renders(page):
    at = AppTest.from_function(_script, args=(page,), default_timeout=90)
    at.run()
    assert not at.exception, [e.value for e in at.exception]


def test_navigation_app_runs():
    at = AppTest.from_file("../app/TalentIQ.py", default_timeout=90)
    at.run()
    assert not at.exception


def test_filters_change_kpis():
    at = AppTest.from_function(_script, args=("page_overview",), default_timeout=90); at.run()
    at.sidebar.multiselect(key="f_department").set_value(["Sales"]).run()
    assert not at.exception
    assert any(">446<" in m.value for m in at.markdown)


def test_assistant_chat_roundtrip():
    at = AppTest.from_function(_script, args=("page_assistant",), default_timeout=90); at.run()
    at.chat_input[0].set_value("Which department has the highest attrition?").run()
    assert not at.exception
    assert any("highest is Sales" in m.value for m in at.markdown)
