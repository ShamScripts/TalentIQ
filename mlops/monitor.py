"""MLOps STARTER: model integrity + input drift monitoring.
- Integrity: the deployed model artifact must match the SHA-256 in artifacts/model_registry.json.
- Drift: Population Stability Index (PSI) per model feature between the training reference and a new batch.
  PSI < 0.10 stable, 0.10-0.25 monitor, > 0.25 investigate (common rule of thumb).
Usage: python mlops/monitor.py [path/to/new_batch.parquet]   (default batch = current Silver model base, i.e. a no-drift baseline)
Writes mlops/monitoring_report.json; exit code 1 if integrity fails or any feature PSI > 0.25.
Status: starter. Handover tasks: scheduled runs, alerting, performance monitoring once outcomes arrive, retraining policy."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from talentiq.features import CAT, NUM  # noqa: E402


def psi_numeric(ref: pd.Series, cur: pd.Series, bins: int = 10) -> float:
    edges = np.unique(np.quantile(ref.dropna(), np.linspace(0, 1, bins + 1)))
    if len(edges) < 3:
        return psi_categorical(ref.astype(str), cur.astype(str))
    edges[0], edges[-1] = -np.inf, np.inf
    r = np.histogram(ref, edges)[0] / len(ref); c = np.histogram(cur, edges)[0] / len(cur)
    r, c = np.clip(r, 1e-4, None), np.clip(c, 1e-4, None)
    return float(np.sum((c - r) * np.log(c / r)))


def psi_categorical(ref: pd.Series, cur: pd.Series) -> float:
    cats = sorted(set(ref) | set(cur))
    r = ref.value_counts(normalize=True).reindex(cats, fill_value=0).clip(lower=1e-4)
    c = cur.value_counts(normalize=True).reindex(cats, fill_value=0).clip(lower=1e-4)
    return float(np.sum((c - r) * np.log(c / r)))


def load_config() -> dict:
    cfg_path = ROOT / "mlops/monitor_config.json"
    if cfg_path.exists():
        return json.loads(cfg_path.read_text(encoding="utf-8"))
    return {"psi_monitor_threshold": 0.10, "psi_alert_threshold": 0.25}


def run(batch: pd.DataFrame | None = None) -> dict:
    cfg = load_config()
    mon_t = float(cfg.get("psi_monitor_threshold", 0.10))
    alt_t = float(cfg.get("psi_alert_threshold", 0.25))
    ref = pd.read_parquet(ROOT / "data/silver/employee_model_base.parquet")
    cur = ref if batch is None else batch
    reg = json.loads((ROOT / "06_Machine_Learning/artifacts/model_registry.json").read_text(encoding="utf-8"))
    art = hashlib.sha256((ROOT / "06_Machine_Learning/artifacts/attrition_model.joblib").read_bytes()).hexdigest()
    rows = [{"feature": f, "type": "numeric", "psi": round(psi_numeric(ref[f], cur[f]), 4)} for f in NUM] + \
           [{"feature": f, "type": "categorical", "psi": round(psi_categorical(ref[f], cur[f]), 4)} for f in CAT]
    for r in rows:
        r["status"] = "investigate" if r["psi"] > alt_t else "monitor" if r["psi"] > mon_t else "stable"
    integrity_ok = art == reg["artifact_sha256"]
    alerts = [r["feature"] for r in rows if r["status"] == "investigate"]
    monitors = [r["feature"] for r in rows if r["status"] == "monitor"]
    overall_status = "ALERT" if (not integrity_ok or alerts) else ("WARN" if monitors else "OK")
    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "model_version": reg["model_version"],
        "integrity_ok": integrity_ok,
        "batch_rows": int(len(cur)),
        "thresholds": {"monitor": mon_t, "investigate": alt_t},
        "alert_summary": {
            "overall_status": overall_status,
            "total_features": len(rows),
            "stable": sum(1 for r in rows if r["status"] == "stable"),
            "monitor": len(monitors),
            "investigate": len(alerts),
        },
        "features": rows,
        "alerts": alerts,
    }
    (ROOT / "mlops/monitoring_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    b = pd.read_parquet(sys.argv[1]) if len(sys.argv) > 1 else None
    rep = run(b)
    print({k: v for k, v in rep.items() if k != "features"})
    sys.exit(0 if rep["integrity_ok"] and not rep["alerts"] else 1)
