"""External benchmarks: UCI Absenteeism at Work (CC BY 4.0) and BLS JOLTS (U.S. public domain).

Rules enforced here (see DATA_SOURCES.md and 10_Documentation/12_External_Benchmarks.md):
* Benchmarks live in their own `benchmark` schema. They are never joined to IBM employees and never
  used as model features.
* UCI health, lifestyle, family and disciplinary fields are dropped on ingestion (data minimisation).
  Only the minimised file is committed; the raw download stays local and git-ignored.
* JOLTS is reduced to a small set of national series, committed as a public-domain extract.

Inputs (manual downloads, git-ignored), in 01_Raw_Datasets/external_downloads/:
  Absenteeism_at_work.csv   (inside UCI's absenteeism+at+work.zip; semicolon separated)
  jt.series, jt.data.1.AllItems   (BLS JOLTS flat files, tab separated)
Outputs (committed): 01_Raw_Datasets/uci_absenteeism/uci_absence_minimised.csv,
  01_Raw_Datasets/bls_jolts/jolts_selected.csv, jolts_series.csv, and a manifest per source.
"""
from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

import pandas as pd

from talentiq.config import ROOT

DL = ROOT / "01_Raw_Datasets/external_downloads"
UCI_DIR = ROOT / "01_Raw_Datasets/uci_absenteeism"
JOLTS_DIR = ROOT / "01_Raw_Datasets/bls_jolts"
UCI_OUT = UCI_DIR / "uci_absence_minimised.csv"
JOLTS_OUT = JOLTS_DIR / "jolts_selected.csv"
JOLTS_SERIES_OUT = JOLTS_DIR / "jolts_series.csv"

UCI_SOURCE = {
    "name": "Absenteeism at work",
    "creators": "Andrea Martiniano; Ricardo Ferreira",
    "publisher": "UCI Machine Learning Repository",
    "doi": "https://doi.org/10.24432/C5X882",
    "page": "https://archive.ics.uci.edu/dataset/445/absenteeism+at+work",
    "licence": "CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)",
    "licence_verified": "2026-12-03, UCI dataset page",
    "changes": "Health, lifestyle, family, education, pay-related and disciplinary fields dropped; worker ID replaced by a sequential pseudonym; age banded; rows otherwise unchanged.",
}
# Raw column -> kept column. Everything not listed is dropped.
UCI_KEEP = {
    "Month of absence": "month_of_absence",
    "Day of the week": "day_of_week_code",
    "Seasons": "season_code",
    "Distance from Residence to Work": "distance_km",
    "Service time": "service_years",
    "Age": "age",  # banded below, then dropped
    "Work load Average/day": "workload_avg_per_day",
    "Hit target": "hit_target_pct",
    "Absenteeism time in hours": "absence_hours",
}
UCI_DROPPED = ["Reason for absence", "Transportation expense", "Disciplinary failure", "Education", "Son",
               "Social drinker", "Social smoker", "Pet", "Weight", "Height", "Body mass index"]
DAY = {2: "Monday", 3: "Tuesday", 4: "Wednesday", 5: "Thursday", 6: "Friday"}
SEASON = {1: "Summer", 2: "Autumn", 3: "Winter", 4: "Spring"}  # UCI coding (Southern Hemisphere, Brazil)

JOLTS_SOURCE = {
    "name": "Job Openings and Labor Turnover Survey (JOLTS)",
    "publisher": "U.S. Bureau of Labor Statistics",
    "page": "https://www.bls.gov/jlt/",
    "flat_files": "https://download.bls.gov/pub/time.series/jt/",
    "licence": "U.S. federal government work (public domain); see https://www.bls.gov/opub/copyright-information.htm",
}
# Seasonally adjusted national rates (percent of employment).
JOLTS_SERIES = [
    "JTS000000000000000QUR",  # Total nonfarm, quits rate
    "JTS000000000000000TSR",  # Total nonfarm, total separations rate
    "JTS000000000000000LDR",  # Total nonfarm, layoffs and discharges rate
    "JTS000000000000000HIR",  # Total nonfarm, hires rate
    "JTS300000000000000QUR",  # Manufacturing, quits rate
    "JTS540099000000000QUR",  # Professional and business services, quits rate
    "JTS620000000000000QUR",  # Health care and social assistance, quits rate
]
JOLTS_FIRST_YEAR = 2015


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _age_band(a: int) -> str:
    return "18-29" if a < 30 else "30-39" if a < 40 else "40-49" if a < 50 else "50+"


def minimise_uci(raw: Path) -> pd.DataFrame:
    df = pd.read_csv(raw, sep=";")
    df.columns = [c.strip() for c in df.columns]
    missing = [c for c in UCI_KEEP if c not in df.columns]
    if missing:
        raise ValueError(f"UCI file is missing expected columns: {missing}")
    # Sequential pseudonym in order of first appearance (does not reuse the source ID).
    pseudo = {v: f"W{i + 1:02d}" for i, v in enumerate(pd.unique(df["ID"]))}
    out = df[list(UCI_KEEP)].rename(columns=UCI_KEEP)
    out.insert(0, "worker_pseudonym", df["ID"].map(pseudo))
    out.insert(0, "absence_record_id", range(1, len(out) + 1))
    out["age_band"] = out.pop("age").map(_age_band)
    out["day_of_week"] = out["day_of_week_code"].map(DAY)
    out["season"] = out["season_code"].map(SEASON)
    return out


def prepare_uci() -> dict:
    raw = DL / "Absenteeism_at_work.csv"
    if raw.exists():
        UCI_DIR.mkdir(parents=True, exist_ok=True)
        out = minimise_uci(raw)
        out.to_csv(UCI_OUT, index=False, lineterminator="\n")
        man = dict(UCI_SOURCE, raw_file=raw.name, raw_sha256=sha256(raw), raw_rows=int(len(out)),
                   dropped_columns=UCI_DROPPED, minimised_sha256=sha256(UCI_OUT), prepared=str(date.today()))
        (UCI_DIR / "_manifest.json").write_text(json.dumps(man, indent=2), encoding="utf-8")
        return {"uci": "prepared from raw download", "rows": len(out)}
    if UCI_OUT.exists():
        man = json.loads((UCI_DIR / "_manifest.json").read_text(encoding="utf-8"))
        if sha256(UCI_OUT) != man["minimised_sha256"]:
            raise ValueError("uci_absence_minimised.csv does not match its manifest hash")
        return {"uci": "committed minimised file, hash verified", "rows": man["raw_rows"]}
    return {"uci": "awaiting manual download"}


def prepare_jolts() -> dict:
    data, series = DL / "jt.data.1.AllItems", DL / "jt.series"
    if data.exists() and series.exists():
        JOLTS_DIR.mkdir(parents=True, exist_ok=True)
        s = pd.read_csv(series, sep="\t", dtype=str)
        s.columns = [c.strip() for c in s.columns]
        s = s.apply(lambda c: c.str.strip())
        s = s[s.series_id.isin(JOLTS_SERIES)]
        d = pd.read_csv(data, sep="\t", dtype=str)
        d.columns = [c.strip() for c in d.columns]
        d = d.apply(lambda c: c.str.strip())
        d = d[d.series_id.isin(JOLTS_SERIES) & d.period.str.match(r"M(0[1-9]|1[0-2])$")]
        d = d[d.year.astype(int) >= JOLTS_FIRST_YEAR]
        d = d.assign(year=d.year.astype(int), month=d.period.str[1:].astype(int), rate_pct=d.value.astype(float))
        d = d[["series_id", "year", "month", "rate_pct"]].sort_values(["series_id", "year", "month"])
        d.to_csv(JOLTS_OUT, index=False, lineterminator="\n")
        keep = [c for c in ["series_id", "seasonal", "industry_code", "dataelement_code", "ratelevel_code", "series_title"] if c in s.columns]
        s[keep].to_csv(JOLTS_SERIES_OUT, index=False, lineterminator="\n")
        found = sorted(set(d.series_id))
        man = dict(JOLTS_SOURCE, raw_files={data.name: sha256(data), series.name: sha256(series)},
                   series_requested=JOLTS_SERIES, series_found=found, first_year=JOLTS_FIRST_YEAR,
                   last_period=f"{d.year.max()}-{d[d.year == d.year.max()].month.max():02d}",
                   extract_sha256=sha256(JOLTS_OUT), prepared=str(date.today()))
        (JOLTS_DIR / "_manifest.json").write_text(json.dumps(man, indent=2), encoding="utf-8")
        if len(found) != len(JOLTS_SERIES):
            raise ValueError(f"JOLTS series not found: {sorted(set(JOLTS_SERIES) - set(found))}")
        return {"jolts": "prepared from raw download", "rows": len(d)}
    if JOLTS_OUT.exists():
        man = json.loads((JOLTS_DIR / "_manifest.json").read_text(encoding="utf-8"))
        if sha256(JOLTS_OUT) != man["extract_sha256"]:
            raise ValueError("jolts_selected.csv does not match its manifest hash")
        return {"jolts": "committed extract, hash verified"}
    return {"jolts": "awaiting manual download"}


def available() -> dict:
    return {"uci": UCI_OUT.exists(), "jolts": JOLTS_OUT.exists() and JOLTS_SERIES_OUT.exists()}
