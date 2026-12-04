"""Read-only data access for the TalentIQ app. All queries are parameterised aggregates over the Gold warehouse;
groups below MIN_GROUP employees are suppressed. KPI definitions match SQL (05_analytics.sql) and DAX."""
from __future__ import annotations

import json

import duckdb
import pandas as pd

from .assistant import DIMENSIONS, FROM, MIN_GROUP
from .config import GOLD, ML, ROOT, SQL_OUT, WAREHOUSE

FILTER_DIMS = ["department", "level_band", "overtime", "tenure_band"]
AGG = """COUNT(*) AS headcount, SUM(f.attrition_flag)::INTEGER AS leavers,
ROUND(AVG(f.attrition_flag) * 100, 1) AS attrition_rate,
ROUND(AVG(f.satisfaction_index), 3) AS satisfaction_index,
ROUND(AVG(CASE WHEN f.job_satisfaction >= 3 THEN 1.0 ELSE 0 END) * 100, 1) AS job_satisfied_pct,
ROUND(AVG(f.work_life_balance), 2) AS work_life_balance,
ROUND(AVG(f.training_times_last_year), 2) AS training_sessions,
ROUND(MEDIAN(f.monthly_income), 0) AS median_income, ROUND(AVG(f.monthly_income), 0) AS avg_income,
ROUND(AVG(CASE WHEN f.internal_pay_ratio < 0.85 THEN 1.0 ELSE 0 END) * 100, 1) AS below_pay_median_pct,
ROUND(AVG(f.years_since_last_promotion), 2) AS years_since_promotion, ROUND(AVG(f.years_at_company), 2) AS tenure_years,
ROUND(AVG(CASE WHEN w.overtime = 'Yes' THEN 1.0 ELSE 0 END) * 100, 1) AS overtime_pct,
ROUND(AVG(CASE WHEN k.risk_band = 'High' THEN 1.0 ELSE 0 END) * 100, 1) AS high_risk_pct,
ROUND(AVG(k.risk_probability) * 100, 1) AS avg_risk_pct"""
ORDER = {"tenure_band": "t.tenure_band_key", "job_level": "l.job_level", "age_band": "e.age_band", "risk_band": "k.risk_band_order"}


def con():
    return duckdb.connect(str(WAREHOUSE), read_only=True)


def _where(filters: dict) -> tuple[str, list]:
    cl, ps = [], []
    for k, vals in (filters or {}).items():
        if not vals:
            continue
        if k not in DIMENSIONS:
            raise ValueError(k)
        vals = [vals] if isinstance(vals, str) else list(vals)
        cl.append(f"{DIMENSIONS[k]} IN ({', '.join('?' * len(vals))})"); ps += [str(v) for v in vals]
    return ("WHERE " + " AND ".join(cl)) if cl else "", ps


def _freeze(filters):
    return tuple(sorted((k, tuple(v) if isinstance(v, (list, tuple)) else v) for k, v in (filters or {}).items()))


_CACHE: dict = {}


def summary(by: list[str] | str | None = None, filters: dict | None = None, suppress: bool = True) -> pd.DataFrame:
    """Cached wrapper: identical (by, filters) requests reuse the result (data only changes on rebuild)."""
    key = (tuple([by] if isinstance(by, str) else (by or [])), _freeze(filters), suppress, WAREHOUSE.stat().st_mtime if WAREHOUSE.exists() else 0)
    if key not in _CACHE:
        _CACHE[key] = _summary(by, filters, suppress)
    return _CACHE[key].copy()


def _summary(by: list[str] | str | None = None, filters: dict | None = None, suppress: bool = True) -> pd.DataFrame:
    by = [by] if isinstance(by, str) else (by or [])
    for b in by:
        if b not in DIMENSIONS:
            raise ValueError(b)
    where, ps = _where(filters)
    sel = ", ".join(f"{DIMENSIONS[b]} AS {b}" for b in by)
    grp = f"GROUP BY {', '.join(DIMENSIONS[b] for b in by)}" if by else ""
    order = ", ".join(f"MIN({ORDER[b]})" if b in ORDER else DIMENSIONS[b] for b in by)
    sql = f"SELECT {sel + ', ' if sel else ''}{AGG} {FROM} {where} {grp} {'ORDER BY ' + order if by else ''}"
    with con() as c:
        df = c.execute(sql, ps).df()
    if suppress and by:
        small = df.headcount < MIN_GROUP
        df.loc[small, [x for x in df.columns if x not in by + ["headcount"]]] = None
    return df


def distinct(dim: str) -> list[str]:
    with con() as c:
        return [r[0] for r in c.execute(f"SELECT {DIMENSIONS[dim]} AS v, MIN({ORDER.get(dim, DIMENSIONS[dim])}) AS o {FROM} GROUP BY 1 ORDER BY 2").fetchall()]


def risk_scores(filters: dict | None = None) -> pd.DataFrame:
    """Probabilities only (no identifiers) for distribution charts."""
    where, ps = _where(filters)
    with con() as c:
        return c.execute(f"SELECT k.risk_probability, k.risk_band, f.attrition_flag {FROM} {where}", ps).df()


def income_distribution(filters: dict | None = None) -> pd.DataFrame:
    where, ps = _where(filters)
    with con() as c:
        return c.execute(f"SELECT l.job_level, f.monthly_income, f.attrition_flag {FROM} {where}", ps).df()


def sql_output(name: str) -> pd.DataFrame:
    return pd.read_csv(SQL_OUT / f"{name}.csv")


def ml_metrics() -> dict:
    return json.loads((ML / "ml_metrics.json").read_text(encoding="utf-8"))


def ml_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(ML / name)


def insights() -> list[dict]:
    return json.loads((ROOT / "08_AI_Insights/insights.json").read_text(encoding="utf-8"))["insights"]


def manifest() -> dict:
    return json.loads((ROOT / "data/bronze/_manifest.json").read_text(encoding="utf-8"))


def training_demo(level: str = "programme") -> pd.DataFrame:
    return sql_output({"programme": "q19_training_demo_by_programme", "department": "q20_training_demo_by_department",
                       "overall": "q18_training_demo_kpis"}[level])


def gold_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(GOLD / f"{name}.csv")


BENCHMARK_CAVEAT = ("Real external data shown for context only: never joined to employee records or used by the model. "
                    "IBM's attrition rate is a snapshot share in a fictional company and is not comparable with these figures.")


def benchmark_status() -> dict | None:
    """Benchmark panel data, built from the loader's status file and the committed source manifests.
    Returns None when the benchmark files have not been loaded (the panel then stays hidden)."""
    p = ROOT / "04_SQL_Analytics/output/benchmark_status.json"
    if not p.exists():
        return None
    st = json.loads(p.read_text(encoding="utf-8"))
    out = []
    for key, folder in (("uci", "uci_absenteeism"), ("jolts", "bls_jolts")):
        man = ROOT / "01_Raw_Datasets" / folder / "_manifest.json"
        if st.get("available", {}).get(key) and man.exists():
            m = json.loads(man.read_text(encoding="utf-8"))
            out.append({"name": m.get("name"), "publisher": m.get("publisher"), "licence": m.get("licence"), "source": m.get("page")})
    if not out:
        return {"status": "awaiting_download", "benchmarks": []}
    facts = {}
    try:
        q = pd.read_csv(ROOT / "04_SQL_Analytics/output/q23_jolts_annual.csv")
        q = q[q.series_id == "JTS000000000000000QUR"]
        facts["us_quits_latest_year"] = int(q.year.max())
        facts["us_quits_latest"] = float(q[q.year == q.year.max()].annual_rate_pct.iloc[0])
        u = pd.read_csv(ROOT / "04_SQL_Analytics/output/q21_uci_absence_duration_profile.csv").set_index("duration_band").loc["over 24 h"]
        facts["uci_long_absence_pct_hours"] = float(u.pct_hours)
    except (OSError, KeyError, IndexError, ValueError):
        pass
    return {"status": "available", "benchmarks": out, "facts": facts, "comparability_caveat": BENCHMARK_CAVEAT}
