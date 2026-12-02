"""Central configuration. Precedence: environment variables > config.yaml > config.example.yaml defaults.
All paths are resolved relative to the repository root, so the project runs on Windows, macOS and Linux."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(os.environ.get("TALENTIQ_ROOT", Path(__file__).resolve().parents[2]))


@lru_cache(maxsize=1)
def settings() -> dict:
    cfg = yaml.safe_load((ROOT / "config.example.yaml").read_text(encoding="utf-8"))
    local = ROOT / "config.yaml"
    if local.exists():
        cfg.update(yaml.safe_load(local.read_text(encoding="utf-8")) or {})
    cfg["random_seed"] = int(os.environ.get("TALENTIQ_SEED", cfg.get("random_seed", 42)))
    return cfg


def path(key: str) -> Path:
    return ROOT / settings()["paths"][key]


WAREHOUSE = ROOT / "warehouse" / "talentiq.duckdb"
GOLD = ROOT / "data" / "gold"
DEMO = ROOT / "data" / "demo"
SQL_OUT = ROOT / "04_SQL_Analytics" / "output"
ML = ROOT / "06_Machine_Learning"
