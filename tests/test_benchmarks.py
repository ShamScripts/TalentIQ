"""External benchmark rules: minimisation, separation from IBM data, and checks on committed extracts."""
import json, re, subprocess, sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from talentiq import benchmarks as b  # noqa: E402

UCI_HEADER = ("ID;Reason for absence;Month of absence;Day of the week;Seasons;Transportation expense;"
              "Distance from Residence to Work;Service time;Age;Work load Average/day ;Hit target;Disciplinary failure;"
              "Education;Son;Social drinker;Social smoker;Pet;Weight;Height;Body mass index;Absenteeism time in hours")


def test_minimise_drops_sensitive_fields(tmp_path):
    # Three-row TEST FIXTURE in the published UCI layout (values are placeholders, not data).
    rows = ["11;26;7;3;1;289;36;13;33;239,554;97;0;1;2;1;0;1;90;172;30;4",
            "36;0;7;3;1;118;13;18;50;239,554;97;1;1;1;1;0;0;98;178;31;0",
            "11;23;7;4;1;289;36;13;33;239,554;97;0;1;2;1;0;1;90;172;30;2"]
    raw = tmp_path / "Absenteeism_at_work.csv"
    raw.write_text("\n".join([UCI_HEADER] + rows) + "\n", encoding="utf-8")
    out = b.minimise_uci(raw)
    cols = {c.lower() for c in out.columns}
    for bad in ["reason", "weight", "height", "mass", "drink", "smok", "disciplin", "transport", "education"]:
        assert not any(bad in c for c in cols), bad
    assert not cols & {"id", "son", "pet", "age"}
    assert list(out.worker_pseudonym) == ["W01", "W02", "W01"]
    assert list(out.age_band) == ["30-39", "50+", "30-39"]
    assert set(out.day_of_week) == {"Tuesday", "Wednesday"}


def test_benchmarks_never_reach_model_or_features():
    for f in list((ROOT / "06_Machine_Learning").glob("*.py")) + [ROOT / "src/talentiq/features.py"]:
        assert "benchmark" not in f.read_text(encoding="utf-8").lower(), f


@pytest.mark.skipif(not b.UCI_OUT.exists(), reason="UCI benchmark awaiting manual download")
def test_committed_uci_extract():
    man = json.loads((b.UCI_DIR / "_manifest.json").read_text(encoding="utf-8"))
    assert b.sha256(b.UCI_OUT) == man["minimised_sha256"]
    df = pd.read_csv(b.UCI_OUT)
    assert len(df) == 740 and df.worker_pseudonym.nunique() == 36
    assert df.absence_hours.sum() == man["raw_total_absence_hours"] and man["raw_rows"] == 740  # reconciles to raw download
    assert man["download_sha256"] and man["raw_sha256"]
    assert "CC BY 4.0" in man["licence"] and set(man["dropped_columns"]) == set(b.UCI_DROPPED)


@pytest.mark.skipif(not b.JOLTS_OUT.exists(), reason="JOLTS benchmark awaiting manual download")
def test_committed_jolts_extract():
    man = json.loads((b.JOLTS_DIR / "_manifest.json").read_text(encoding="utf-8"))
    assert b.sha256(b.JOLTS_OUT) == man["extract_sha256"]
    df = pd.read_csv(b.JOLTS_OUT)
    assert set(df.series_id) == set(b.JOLTS_SERIES) and df.rate_pct.between(0, 20).all()


def test_loader_runs_and_checks_pass():
    r = subprocess.run([sys.executable, "02_Data_Engineering/load_benchmarks.py"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    st = json.loads((ROOT / "04_SQL_Analytics/output/benchmark_status.json").read_text(encoding="utf-8"))
    assert set(st["available"]) == {"uci", "jolts"}
