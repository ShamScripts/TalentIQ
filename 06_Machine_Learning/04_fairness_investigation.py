# %% [markdown]
# # TalentIQ | Notebook 04: Fairness investigation, recall gap for employees aged 50+
# Notebook 03 found that, at the 0.20 operating threshold, out-of-fold recall is much lower for employees aged 50+ than for 18-29.
# This notebook asks **why**, quantifies the **uncertainty** (23 leavers aged 50+), and evaluates mitigation options **without**
# adding protected attributes to the model or tuning results to look better.

# %%
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score, brier_score_loss
ROOT = Path.cwd(); sys.path.insert(0, str(ROOT / "src"))
import viz_style as vs; vs.apply()
import matplotlib.pyplot as plt
base = pd.read_parquet("data/silver/employee_model_base.parquet")
risk = pd.read_csv("06_Machine_Learning/artifacts/retention_risk_scores_oof.csv")
m = json.loads(Path("06_Machine_Learning/ml_metrics.json").read_text(encoding="utf-8"))
THR = m["threshold"]["selected_F2_oof_dev"]
df = base.merge(risk[["employee_number", "risk_probability"]], on="employee_number")
df["age_band"] = pd.cut(df.age, [17, 29, 39, 49, 99], labels=["18-29", "30-39", "40-49", "50+"]).astype(str)
df["flag"] = (df.risk_probability >= THR).astype(int)
print(f"threshold {THR}; n={len(df)}")

# %% [markdown]
# ## 1. Recall by age band with bootstrap 95% intervals

# %%
rng = np.random.default_rng(42)
rows = []
for g, d in df.groupby("age_band"):
    lv = d[d.attrition_flag == 1]
    boots = [lv.flag.values[rng.integers(0, len(lv), len(lv))].mean() for _ in range(5000)]
    rows.append({"age_band": g, "employees": len(d), "leavers": len(lv), "observed_rate": round(d.attrition_flag.mean(), 3),
                 "mean_predicted": round(d.risk_probability.mean(), 3), "recall": round(lv.flag.mean(), 3),
                 "recall_ci_low": round(np.percentile(boots, 2.5), 3), "recall_ci_high": round(np.percentile(boots, 97.5), 3),
                 "fpr": round(d.loc[d.attrition_flag == 0, "flag"].mean(), 3), "roc_auc": round(roc_auc_score(d.attrition_flag, d.risk_probability), 3),
                 "brier": round(brier_score_loss(d.attrition_flag, d.risk_probability), 4)})
rec = pd.DataFrame(rows); rec

# %% [markdown]
# **Calibration-in-the-large by age band** (mean predicted vs observed) shows whether the model systematically under-predicts risk for a group.

# %%
fig, ax = plt.subplots(figsize=(7, 3.6))
x = np.arange(len(rec))
ax.bar(x - 0.18, rec.observed_rate * 100, 0.34, color=vs.BLUE, label="Observed attrition %")
ax.bar(x + 0.18, rec.mean_predicted * 100, 0.34, color=vs.TEAL, label="Mean predicted %")
ax.errorbar(x, rec.recall * 100, yerr=[(rec.recall - rec.recall_ci_low) * 100, (rec.recall_ci_high - rec.recall) * 100], fmt="o", color=vs.ORANGE, ms=8, capsize=4, label="Recall % (95% CI)")
ax.set_xticks(x, rec.age_band); ax.set_ylabel("%"); ax.set_title("Calibration and recall by age band (out-of-fold)", loc="left"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig("06_Machine_Learning/figures/03_age_fairness.png"); plt.show()

# %% [markdown]
# ## 2. Why? Compare leavers aged 50+ with younger leavers on the model's strongest signals

# %%
lv = df[df.attrition_flag == 1].assign(group=lambda d: np.where(d.age >= 50, "50+ leavers", "<50 leavers"))
prof = lv.groupby("group").agg(n=("employee_number", "size"), overtime_pct=("overtime", lambda s: (s == "Yes").mean() * 100),
                               median_tenure=("years_at_company", "median"), median_total_years=("total_working_years", "median"),
                               level1_pct=("job_level", lambda s: (s == 1).mean() * 100), median_income=("monthly_income", "median"),
                               job_sat=("job_satisfaction", "mean"), mean_risk=("risk_probability", "mean"), flagged_pct=("flag", lambda s: s.mean() * 100)).round(2)
prof

# %% [markdown]
# ## 3. Mitigation options considered
# | Option | Effect | Decision |
# |---|---|---|
# | Add age as a feature | Uses a protected characteristic in an employment model | **Rejected** |
# | Group-specific thresholds by age | Different treatment by age; legally and ethically contentious | **Rejected for decisions**; reported below for transparency only |
# | Lower the global threshold | Raises recall for all groups at the cost of more false positives | Shown below as a trade-off |
# | Governance control | Scores never decide who gets support; segment-level planning; monitor recall by age at every retrain | **Adopted** |

# %%
trade = []
for t in [0.10, 0.15, 0.20, 0.25, 0.30]:
    f = (df.risk_probability >= t)
    r50 = f[(df.age >= 50) & (df.attrition_flag == 1)].mean(); rY = f[(df.age < 30) & (df.attrition_flag == 1)].mean()
    trade.append({"global_threshold": t, "flag_rate_all": round(f.mean(), 3), "recall_all": round(f[df.attrition_flag == 1].mean(), 3),
                  "recall_50plus": round(r50, 3), "recall_18_29": round(rY, 3), "fpr_all": round(f[df.attrition_flag == 0].mean(), 3)})
trade = pd.DataFrame(trade); trade

# %%
summary = {"threshold": THR, "by_age_band": rec.to_dict("records"), "leaver_profile": prof.reset_index().to_dict("records"),
           "threshold_tradeoff": trade.to_dict("records")}
Path("06_Machine_Learning/fairness_age_investigation.json").write_text(json.dumps(summary, indent=2, default=float), encoding="utf-8")
print("saved fairness_age_investigation.json")

# %% [markdown]
# ## Conclusion (read with the numbers above)
# The gap is driven mainly by **who leaves at 50+**: older leavers are less likely to fit the patterns that dominate the data
# (early tenure, entry level, overtime). Their predicted probabilities are lower, so fewer cross a single global threshold.
# The interval on 50+ recall is wide because only 23 leavers are aged 50+. TalentIQ does not hide or "fix" this by using age;
# it discloses it, keeps scores out of individual decisions, and requires age-band recall to be reviewed at every retrain.
