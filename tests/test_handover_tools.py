"""Frozen-core guard used by team branches (tools/check_frozen.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_frozen as cf  # noqa: E402


def test_frozen_and_open_paths():
    assert cf._match("06_Machine_Learning/ml_metrics.json", cf.FROZEN)
    assert cf._match("src/talentiq/benchmarks.py", cf.FROZEN)
    assert cf._match("data/gold/fact_workforce_snapshot.csv", cf.FROZEN)
    for open_path in ["07_PowerBI/build_pbip.py", "fabric/notebooks/nb01_bronze_ingest.py", "app/talentiq_ui.py",
                      "src/talentiq/rag.py", "src/talentiq/assistant.py", "src/talentiq/llm.py", "mlops/monitor.py",
                      "deploy/STREAMLIT_CLOUD.md", "tests/test_app.py"]:
        assert not cf._match(open_path, cf.FROZEN), open_path
    assert cf._match("requirements.txt", cf.SHARED)
