# %% [markdown]
# # TalentIQ | Notebook 03: Attrition prediction and retention risk scoring
# **What this model is:** a *retrospective classifier* trained on one undated snapshot of a fictional IBM dataset. It learns which profiles
# resemble employees who had left. It is **not** a validated forecast of future resignations (no time ordering exists in the data).
#
# **Design decisions (defensible in viva)**
# 1. Split *before* any preprocessing: 80% development / 20% held-out test, stratified, seed 42. The test set is used once.
# 2. All preprocessing (scaling, one-hot encoding, the internal pay ratio) lives inside sklearn pipelines and is fitted on training folds only.
# 3. **Protected / sensitive attributes excluded from features:** gender, age, marital status. They are kept only to audit fairness.
#    A sensitivity run measures what excluding them costs.
# 4. Excluded as undocumented/noise: DailyRate, HourlyRate, MonthlyRate. Excluded as identifiers/constants: EmployeeNumber, EmployeeCount, Over18, StandardHours.
#    No post-exit fields exist in the source; the target (`Attrition`) is the only exit field and is never a feature.
# 5. Candidates: dummy baseline, logistic regression, random forest, gradient boosting (LightGBM). Selection by 5-fold CV PR-AUC (imbalanced target).
# 6. Decision threshold chosen on *out-of-fold development predictions*, never on test.
# 7. Risk scores for the dashboard are *out-of-fold*: no employee is scored by a model that was trained on them.

# %%
import json, sys, warnings, time
from pathlib import Path
import numpy as np, pandas as pd, joblib
from sklearn.base import BaseEstimator, TransformerMixin, clone
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, brier_score_loss, confusion_matrix, f1_score,
                             precision_recall_curve, precision_score, recall_score, roc_auc_score, roc_curve)
from sklearn.calibration import calibration_curve
from sklearn.inspection import permutation_importance
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_validate, train_test_split, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from lightgbm import LGBMClassifier
warnings.filterwarnings("ignore")
ROOT = Path.cwd(); sys.path.insert(0, str(ROOT / "src"))
import viz_style as vs; vs.apply()
import matplotlib.pyplot as plt
SEED = 42
OUT = ROOT / "06_Machine_Learning"; FIG = OUT / "figures"; ART = OUT / "artifacts"
FIG.mkdir(parents=True, exist_ok=True); ART.mkdir(parents=True, exist_ok=True)
df = pd.read_parquet("data/silver/employee_model_base.parquet")
print(df.shape, "positive rate", round(df.attrition_flag.mean(), 4))

# %% [markdown]
# ## 1. Feature set and split

# %%
NUM = ["years_at_company", "years_in_current_role", "years_since_last_promotion", "years_with_curr_manager",
       "total_working_years", "num_companies_worked", "distance_from_home", "monthly_income", "percent_salary_hike",
       "stock_option_level", "job_level", "education_level", "performance_rating", "job_involvement", "job_satisfaction",
       "environment_satisfaction", "relationship_satisfaction", "work_life_balance", "training_times_last_year"]
CAT = ["department", "job_role", "business_travel", "overtime", "education_field"]
PROTECTED = ["gender", "age", "marital_status"]
EXCLUDED = {"employee_number": "identifier", "gender": "protected (audit only)", "age": "protected (audit only)",
            "marital_status": "sensitive (audit only)", "internal_pay_ratio": "recomputed inside pipeline (fit on train only)",
            "satisfaction_index": "redundant with its three components", "attrition_flag": "target"}
assert not set(NUM + CAT) & set(PROTECTED) and "attrition_flag" not in NUM + CAT
y = df.attrition_flag.values
X = df[NUM + CAT + PROTECTED + ["employee_number"]]
X_dev, X_test, y_dev, y_test = train_test_split(X, y, test_size=0.20, stratify=y, random_state=SEED)
print(f"development {len(X_dev)} rows ({y_dev.mean():.3f} positive) | held-out test {len(X_test)} rows ({y_test.mean():.3f} positive)")
assert not set(X_dev.employee_number) & set(X_test.employee_number), "overlap between dev and test"

# %%
class InternalPayRatio(BaseEstimator, TransformerMixin):
    """Adds income / median income of same job role+level. Medians are learned on the fitting data only (leakage-safe)."""
    def fit(self, X, y=None):
        self.medians_ = X.groupby(["job_role", "job_level"]).monthly_income.median()
        self.global_ = X.monthly_income.median()
        return self
    def transform(self, X):
        X = X.copy()
        keys = pd.MultiIndex.from_frame(X[["job_role", "job_level"]])
        med = self.medians_.reindex(keys).fillna(self.global_).values
        X["internal_pay_ratio"] = X.monthly_income / med
        return X

def make_pipeline(model, num=NUM, cat=CAT, scale=True):
    num_cols = num + ["internal_pay_ratio"]
    pre = ColumnTransformer([("num", StandardScaler() if scale else "passthrough", num_cols),
                             ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat)])
    return Pipeline([("pay", InternalPayRatio()), ("pre", pre), ("model", model)])

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
SCORING = {"roc_auc": "roc_auc", "pr_auc": "average_precision", "brier": "neg_brier_score"}

# %% [markdown]
# ## 2. Candidate comparison (5-fold CV on the development set only)
# Logistic regression's regularisation strength is tuned with an inner grid search (nested inside each outer fold).

# %%
candidates = {
    "Dummy (prior)": make_pipeline(DummyClassifier(strategy="prior")),
    "Logistic regression": make_pipeline(GridSearchCV(LogisticRegression(max_iter=5000), {"C": [0.03, 0.1, 0.3, 1.0]},
                                                      scoring="average_precision", cv=StratifiedKFold(4, shuffle=True, random_state=SEED))),
    "Random forest": make_pipeline(RandomForestClassifier(n_estimators=500, min_samples_leaf=3, max_features="sqrt", random_state=SEED, n_jobs=-1), scale=False),
    "Gradient boosting (LightGBM)": make_pipeline(LGBMClassifier(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=20,
                                                                 subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=1.0,
                                                                 random_state=SEED, verbose=-1), scale=False),
}
rows = []
for name, pipe in candidates.items():
    t = time.time()
    r = cross_validate(pipe, X_dev, y_dev, cv=cv, scoring=SCORING)
    rows.append({"model": name, "cv_roc_auc_mean": r["test_roc_auc"].mean(), "cv_roc_auc_sd": r["test_roc_auc"].std(),
                 "cv_pr_auc_mean": r["test_pr_auc"].mean(), "cv_pr_auc_sd": r["test_pr_auc"].std(),
                 "cv_brier_mean": -r["test_brier"].mean(), "seconds": round(time.time() - t, 1)})
cv_table = pd.DataFrame(rows).round(4)
cv_table.to_csv(OUT / "cv_model_comparison.csv", index=False)
cv_table

# %%
best_name = cv_table.loc[cv_table.cv_pr_auc_mean.idxmax(), "model"]
print("Selected by CV PR-AUC:", best_name)
final_pipe = clone(candidates[best_name])

# %% [markdown]
# ## 3. Sensitivity: what does excluding protected attributes cost?

# %%
sens_pipe = make_pipeline(clone(candidates[best_name].named_steps["model"]), num=NUM + ["age"], cat=CAT + ["gender", "marital_status"],
                          scale=best_name != "Random forest" and "LightGBM" not in best_name)
rs = cross_validate(sens_pipe, X_dev, y_dev, cv=cv, scoring=SCORING)
sensitivity = {"with_protected_cv_pr_auc": round(rs["test_pr_auc"].mean(), 4), "with_protected_cv_roc_auc": round(rs["test_roc_auc"].mean(), 4),
               "without_protected_cv_pr_auc": float(cv_table.set_index("model").loc[best_name, "cv_pr_auc_mean"]),
               "without_protected_cv_roc_auc": float(cv_table.set_index("model").loc[best_name, "cv_roc_auc_mean"])}
sensitivity

# %% [markdown]
# ## 4. Threshold selection on out-of-fold development predictions (test untouched)
# Interventions here are supportive conversations (stay interviews, workload review), so missing a leaver costs more than an extra check-in.
# We therefore pick the threshold that maximises **F2** (recall weighted 2× precision) on OOF predictions, and report F1-optimal for comparison.

# %%
oof_dev = cross_val_predict(final_pipe, X_dev, y_dev, cv=cv, method="predict_proba")[:, 1]
grid = np.round(np.arange(0.05, 0.81, 0.01), 2)
def fbeta(p, r, b): return 0 if p + r == 0 else (1 + b * b) * p * r / (b * b * p + r)
thr_rows = []
for t in grid:
    pred = (oof_dev >= t).astype(int)
    p, r = precision_score(y_dev, pred, zero_division=0), recall_score(y_dev, pred)
    thr_rows.append({"threshold": t, "precision": p, "recall": r, "f1": fbeta(p, r, 1), "f2": fbeta(p, r, 2), "flag_rate": pred.mean()})
thr = pd.DataFrame(thr_rows)
THRESH = float(thr.loc[thr.f2.idxmax(), "threshold"]); THRESH_F1 = float(thr.loc[thr.f1.idxmax(), "threshold"])
thr.round(4).to_csv(OUT / "threshold_analysis_oof_dev.csv", index=False)
print(f"F2-optimal threshold {THRESH} | F1-optimal threshold {THRESH_F1}")
thr[thr.threshold.isin([THRESH, THRESH_F1, 0.5])].round(3)

# %% [markdown]
# ## 5. Final fit on all development data, single evaluation on the held-out test set

# %%
final_pipe.fit(X_dev, y_dev)
p_test = final_pipe.predict_proba(X_test)[:, 1]
def evaluate(y_true, p, t):
    pred = (p >= t).astype(int); tn, fp, fn, tp = confusion_matrix(y_true, pred).ravel()
    return {"threshold": t, "roc_auc": roc_auc_score(y_true, p), "pr_auc": average_precision_score(y_true, p), "brier": brier_score_loss(y_true, p),
            "accuracy": accuracy_score(y_true, pred), "precision": precision_score(y_true, pred, zero_division=0), "recall": recall_score(y_true, pred),
            "f1": f1_score(y_true, pred), "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp), "n": int(len(y_true)), "positives": int(y_true.sum())}
test_metrics = {"selected_threshold_F2": evaluate(y_test, p_test, THRESH), "F1_threshold": evaluate(y_test, p_test, THRESH_F1),
                "default_0.5": evaluate(y_test, p_test, 0.5)}
# Baseline on the same test set
dummy = clone(candidates["Dummy (prior)"]).fit(X_dev, y_dev); p_dummy = dummy.predict_proba(X_test)[:, 1]
test_metrics["dummy_baseline"] = {"roc_auc": roc_auc_score(y_test, p_dummy), "pr_auc": average_precision_score(y_test, p_dummy),
                                  "brier": brier_score_loss(y_test, p_dummy), "accuracy_always_stay": accuracy_score(y_test, np.zeros_like(y_test))}
# Bootstrap 95% CI for test ROC-AUC and PR-AUC (small test set: 59 leavers)
rng = np.random.default_rng(SEED); boots = []
for _ in range(2000):
    i = rng.integers(0, len(y_test), len(y_test))
    if y_test[i].sum() in (0, len(i)): continue
    boots.append((roc_auc_score(y_test[i], p_test[i]), average_precision_score(y_test[i], p_test[i])))
boots = np.array(boots)
test_metrics["bootstrap_95ci"] = {"roc_auc": np.percentile(boots[:, 0], [2.5, 97.5]).round(3).tolist(), "pr_auc": np.percentile(boots[:, 1], [2.5, 97.5]).round(3).tolist()}
pd.DataFrame({k: v for k, v in test_metrics.items() if k not in ("bootstrap_95ci",)}).round(4)

# %%
print("Bootstrap 95% CI:", test_metrics["bootstrap_95ci"])
m = test_metrics["selected_threshold_F2"]
print(f"At threshold {THRESH}: {m['tp']} of {m['positives']} test leavers flagged (recall {m['recall']:.2f}); "
      f"{m['fp']} stayers also flagged; precision {m['precision']:.2f}.")

# %% [markdown]
# ## 6. Evaluation charts: ROC, precision-recall, calibration, confusion matrix

# %%
fig, axes = plt.subplots(1, 4, figsize=(17, 4))
fpr, tpr, _ = roc_curve(y_test, p_test)
axes[0].plot(fpr, tpr, color=vs.BLUE, lw=2, label=f"{best_name} (AUC {m['roc_auc']:.3f})"); axes[0].plot([0, 1], [0, 1], ls="--", color=vs.MUTED, lw=1, label="random")
axes[0].set(xlabel="False positive rate", ylabel="True positive rate"); axes[0].set_title("ROC, held-out test", loc="left"); axes[0].legend(fontsize=8)
pr, rc, _ = precision_recall_curve(y_test, p_test)
axes[1].plot(rc, pr, color=vs.BLUE, lw=2, label=f"PR-AUC {m['pr_auc']:.3f}"); axes[1].axhline(y_test.mean(), ls="--", color=vs.MUTED, lw=1, label=f"base rate {y_test.mean():.3f}")
axes[1].scatter([m["recall"]], [m["precision"]], s=60, color=vs.ORANGE, zorder=3, label=f"threshold {THRESH}")
axes[1].set(xlabel="Recall", ylabel="Precision"); axes[1].set_title("Precision-recall, held-out test", loc="left"); axes[1].legend(fontsize=8)
pt, pp = calibration_curve(y_dev, oof_dev, n_bins=8, strategy="quantile")
axes[2].plot(pp, pt, marker="o", ms=8, color=vs.TEAL, lw=2, label="OOF development"); axes[2].plot([0, 1], [0, 1], ls="--", color=vs.MUTED, lw=1, label="perfect")
axes[2].set(xlabel="Mean predicted probability", ylabel="Observed attrition rate", xlim=(0, 1), ylim=(0, 1)); axes[2].set_title("Calibration (quantile bins)", loc="left"); axes[2].legend(fontsize=8)
cm = np.array([[m["tn"], m["fp"]], [m["fn"], m["tp"]]])
axes[3].imshow(cm, cmap="Blues"); axes[3].grid(False)
for (i, j), v in np.ndenumerate(cm): axes[3].text(j, i, v, ha="center", va="center", fontsize=14, color="white" if v > cm.max() / 2 else vs.INK)
axes[3].set_xticks([0, 1], ["Pred stay", "Pred leave"]); axes[3].set_yticks([0, 1], ["Stayed", "Left"]); axes[3].set_title(f"Confusion matrix @ {THRESH}", loc="left")
fig.tight_layout(); fig.savefig(FIG / "01_evaluation.png"); plt.show()

# %% [markdown]
# ## 7. Explainability: permutation importance (held-out test) and model coefficients

# %%
feat_in = NUM + CAT
pi = permutation_importance(final_pipe, X_test[feat_in + PROTECTED + ["employee_number"]], y_test, scoring="average_precision",
                            n_repeats=30, random_state=SEED, n_jobs=-1)
imp = pd.DataFrame({"feature": X_test.columns, "importance_mean": pi.importances_mean, "importance_sd": pi.importances_std})
imp = imp[imp.feature.isin(feat_in)].sort_values("importance_mean", ascending=False).reset_index(drop=True)
assert imp[imp.feature.isin(PROTECTED)].empty
imp.round(4).to_csv(OUT / "permutation_importance_test.csv", index=False)
top = imp.head(12).iloc[::-1]
fig, ax = plt.subplots(figsize=(7.5, 4.6))
ax.barh(top.feature.str.replace("_", " "), top.importance_mean, xerr=top.importance_sd, color=vs.BLUE, height=0.6, ecolor=vs.MUTED)
ax.set_title("Permutation importance (drop in PR-AUC, test set)", loc="left"); ax.set_xlabel("Mean decrease in PR-AUC over 30 shuffles"); ax.grid(axis="y", visible=False)
fig.tight_layout(); fig.savefig(FIG / "02_permutation_importance.png"); plt.show()
imp.head(12).round(4)

# %%
model = final_pipe.named_steps["model"]
est = model.best_estimator_ if hasattr(model, "best_estimator_") else model
names = final_pipe.named_steps["pre"].get_feature_names_out()
if hasattr(est, "coef_"):
    coefs = pd.DataFrame({"feature": names, "coef_std_units": est.coef_[0]}).assign(odds_ratio=lambda d: np.exp(d.coef_std_units))
    coefs = coefs.reindex(coefs.coef_std_units.abs().sort_values(ascending=False).index).reset_index(drop=True)
    coefs.round(4).to_csv(OUT / "logistic_coefficients.csv", index=False)
    print("Chosen C:", model.best_params_ if hasattr(model, "best_params_") else "n/a")
    display(coefs.head(15).round(3))
else:
    coefs = None
    print("Selected model has no coefficients; permutation importance is the explanation.")

# %% [markdown]
# ## 8. Retention risk scores for every employee (out-of-fold) and risk bands
# Both cut-offs were chosen on out-of-fold *development* predictions (section 4), never on test:
# **High** = probability ≥ F1-optimal threshold (balanced precision/recall: the priority list);
# **Medium** = between the F2-optimal threshold and the F1 threshold (recall-oriented watch list: everyone the operating threshold flags but High excludes);
# **Low** = below the F2 threshold. An early version banded on the 16.1% base rate, but with an F2 threshold of 0.20 the Medium band was nearly empty, so it was replaced.

# %%
X_all = X[feat_in + PROTECTED + ["employee_number"]]
oof_all = cross_val_predict(clone(final_pipe), X_all, y, cv=StratifiedKFold(5, shuffle=True, random_state=SEED + 1), method="predict_proba")[:, 1]
BASE_RATE = float(y.mean())
lo, hi = min(THRESH, THRESH_F1), max(THRESH, THRESH_F1)
assert lo < hi, "band thresholds must differ"
band = np.where(oof_all >= hi, "High", np.where(oof_all >= lo, "Medium", "Low"))
risk = pd.DataFrame({"employee_number": X.employee_number.values, "risk_probability": oof_all.round(5), "risk_band": band,
                     "risk_band_order": pd.Series(band).map({"Low": 1, "Medium": 2, "High": 3}).values, "attrition_flag": y})
band_tbl = risk.groupby("risk_band").agg(employees=("employee_number", "size"), observed_leavers=("attrition_flag", "sum"),
                                         observed_rate=("attrition_flag", "mean"), mean_probability=("risk_probability", "mean")).reindex(["Low", "Medium", "High"])
band_tbl["share_of_all_leavers"] = band_tbl.observed_leavers / y.sum()
print(f"Band cut-offs: Low < {lo:.3f} <= Medium < {hi:.3f} <= High; OOF ROC-AUC all employees = {roc_auc_score(y, oof_all):.3f}")
band_tbl.round(3)

# %% [markdown]
# ## 9. Fairness audit by subgroup (out-of-fold, all 1,470 employees, at the selected threshold)
# Protected attributes are not model inputs, but proxies can still create disparities. We report selection rate, recall (TPR), false positive rate
# and ROC-AUC per group. Groups with fewer than 30 leavers have wide uncertainty and are flagged.

# %%
aud = X[PROTECTED].copy(); aud["age_band"] = pd.cut(aud.age, [17, 29, 39, 49, 99], labels=["18-29", "30-39", "40-49", "50+"]).astype(str)
aud["y"], aud["p"], aud["pred"] = y, oof_all, (oof_all >= THRESH).astype(int)
fr = []
for attr in ["gender", "age_band", "marital_status"]:
    for g, d in aud.groupby(attr):
        pos, neg = d.y.sum(), (1 - d.y).sum()
        fr.append({"attribute": attr, "group": g, "n": len(d), "leavers": int(pos), "observed_rate": d.y.mean(), "selection_rate": d.pred.mean(),
                   "recall_tpr": d.loc[d.y == 1, "pred"].mean() if pos else np.nan, "fpr": d.loc[d.y == 0, "pred"].mean() if neg else np.nan,
                   "roc_auc": roc_auc_score(d.y, d.p) if 0 < pos < len(d) else np.nan, "small_sample_flag": pos < 30})
fair = pd.DataFrame(fr)
fair.round(3).to_csv(OUT / "fairness_audit_oof.csv", index=False)
gaps = fair.groupby("attribute").agg(recall_gap=("recall_tpr", lambda s: s.max() - s.min()), fpr_gap=("fpr", lambda s: s.max() - s.min()),
                                     selection_ratio_min_max=("selection_rate", lambda s: s.min() / s.max()))
display(fair.round(3)); gaps.round(3)

# %% [markdown]
# ## 10. Save artifacts and metrics

# %%
joblib.dump(final_pipe, ART / "attrition_model.joblib")
risk.drop(columns=["attrition_flag"]).assign(model_version="talentiq-attrition-1.0.0", score_type="retrospective out-of-fold classification") \
    .to_csv(ART / "retention_risk_scores_oof.csv", index=False)
metrics = {
    "model_version": "talentiq-attrition-1.0.0", "selected_model": best_name, "seed": SEED,
    "data": {"rows": int(len(df)), "dev_rows": int(len(X_dev)), "test_rows": int(len(X_test)), "positive_rate": round(BASE_RATE, 4)},
    "features": {"numeric": NUM + ["internal_pay_ratio (in-pipeline)"], "categorical": CAT, "excluded": EXCLUDED},
    "cv_comparison": cv_table.to_dict("records"), "sensitivity_protected_attributes": sensitivity,
    "threshold": {"selected_F2_oof_dev": THRESH, "F1_oof_dev": THRESH_F1, "rule": "max F2 on out-of-fold development predictions"},
    "test": test_metrics, "oof_all_roc_auc": roc_auc_score(y, oof_all), "oof_all_pr_auc": average_precision_score(y, oof_all),
    "risk_bands": {"low_upper": lo, "high_lower": hi, "table": band_tbl.reset_index().to_dict("records")},
    "fairness_gaps": gaps.reset_index().to_dict("records"),
    "top_features_permutation": imp.head(10)[["feature", "importance_mean"]].to_dict("records"),
}
(OUT / "ml_metrics.json").write_text(json.dumps(metrics, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
print("saved:", [p.name for p in ART.iterdir()], "+ ml_metrics.json")
