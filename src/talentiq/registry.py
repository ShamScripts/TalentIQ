"""Model registry entry: ties the model artifact to its training data, code version and metrics by hash."""
import hashlib, json, subprocess
from datetime import datetime, timezone
from .config import ML, ROOT


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    m = json.loads((ML / "ml_metrics.json").read_text(encoding="utf-8"))
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip() or "uncommitted"
    except OSError:
        commit = "unknown"
    entry = {"model_version": m["model_version"], "registered_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "code_commit_at_registration": commit, "selected_model": m["selected_model"], "seed": m["seed"],
             "artifact_sha256": sha(ML / "artifacts/attrition_model.joblib"),
             "training_data_sha256": sha(ROOT / "data/silver/employee_model_base.parquet"),
             "raw_source_sha256": json.loads((ROOT / "data/bronze/_manifest.json").read_text(encoding="utf-8"))["source_sha256"],
             "test_roc_auc": round(m["test"]["selected_threshold_F2"]["roc_auc"], 4), "test_pr_auc": round(m["test"]["selected_threshold_F2"]["pr_auc"], 4),
             "thresholds": m["threshold"], "status": "prototype - retrospective classifier; not approved for decisions about real employees"}
    (ML / "artifacts/model_registry.json").write_text(json.dumps(entry, indent=2), encoding="utf-8")
    print("registered", entry["model_version"], entry["artifact_sha256"][:12])


if __name__ == "__main__":
    main()
