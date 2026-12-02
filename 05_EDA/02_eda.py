# %% [markdown]
# # TalentIQ | Notebook 02: Exploratory data analysis
# **Question:** which workforce characteristics are *associated* with attrition in this snapshot?
#
# **Caveats that govern every finding below**
# - Fictional IBM dataset; one undated snapshot of 1,470 employees. Findings illustrate a method, not a real organisation.
# - The attrition rate is a snapshot proportion, not an annual turnover rate.
# - All results are associations. Nothing here establishes that changing a factor would change attrition.
# - Tenure and other fields for leavers were recorded at/near exit, so some associations partly reflect *when* people leave.

# %%
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
ROOT = Path.cwd(); sys.path.insert(0, str(ROOT / "src"))
import viz_style as vs; vs.apply()
import matplotlib.pyplot as plt
FIG = ROOT / "05_EDA/figures"; FIG.mkdir(parents=True, exist_ok=True)
df = pd.read_parquet("data/silver/employee_model_base.parquet")
BASE = df.attrition_flag.mean() * 100
print(df.shape, f"overall snapshot attrition = {BASE:.2f}%  ({df.attrition_flag.sum()} of {len(df)})")
summary = {"headcount": int(len(df)), "leavers": int(df.attrition_flag.sum()), "attrition_rate_pct": round(BASE, 2)}

# %%
def rate_table(col, order=None, min_n=0):
    t = df.groupby(col, observed=True).attrition_flag.agg(headcount="size", leavers="sum", rate="mean").reset_index()
    t["rate"] = (t.rate * 100).round(2)
    t = t[t.headcount >= min_n]
    if order is not None:
        t[col] = pd.Categorical(t[col], order, ordered=True); t = t.sort_values(col)
    else:
        t = t.sort_values("rate", ascending=False)
    return t.reset_index(drop=True)

def chi2(col):
    ct = pd.crosstab(df[col], df.attrition_flag)
    c, p, dof, _ = stats.chi2_contingency(ct)
    n = ct.values.sum(); v = np.sqrt(c / (n * (min(ct.shape) - 1)))
    return {"chi2": round(c, 2), "p_value": float(f"{p:.3g}"), "cramers_v": round(v, 3)}

# %% [markdown]
# ## 1. Where is attrition concentrated? Department and job role

# %%
dept, role = rate_table("department"), rate_table("job_role")
fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [1, 1.6]})
vs.rate_bars(axes[0], dept.department, dept.rate, BASE, title="Attrition by department", n=dept.headcount.tolist())
vs.rate_bars(axes[1], role.job_role, role.rate, BASE, title="Attrition by job role", n=role.headcount.tolist())
fig.tight_layout(); fig.savefig(FIG / "01_attrition_department_role.png"); plt.show()
summary["department"] = dept.to_dict("records"); summary["job_role"] = role.to_dict("records")
print("department:", chi2("department")); print("job_role:", chi2("job_role"))
role

# %% [markdown]
# ## 2. Tenure, job level and promotion

# %%
df["tenure_band"] = pd.cut(df.years_at_company, [-1, 1, 4, 9, 19, 99], labels=["0-1 yrs", "2-4 yrs", "5-9 yrs", "10-19 yrs", "20+ yrs"])
df["promo_band"] = pd.cut(df.years_since_last_promotion, [-1, 0, 2, 5, 99], labels=["0", "1-2", "3-5", "6+"])
ten, lvl, promo = rate_table("tenure_band", ["0-1 yrs", "2-4 yrs", "5-9 yrs", "10-19 yrs", "20+ yrs"]), rate_table("job_level", [1, 2, 3, 4, 5]), rate_table("promo_band", ["0", "1-2", "3-5", "6+"])
fig, axes = plt.subplots(1, 3, figsize=(14, 3.8))
vs.rate_bars(axes[0], ten.tenure_band.astype(str), ten.rate, BASE, title="By years at company", n=ten.headcount.tolist())
vs.rate_bars(axes[1], [f"Level {x}" for x in lvl.job_level], lvl.rate, BASE, title="By job level", n=lvl.headcount.tolist())
vs.rate_bars(axes[2], [f"{x} yrs" for x in promo.promo_band.astype(str)], promo.rate, BASE, title="By years since last promotion", n=promo.headcount.tolist())
fig.tight_layout(); fig.savefig(FIG / "02_tenure_level_promotion.png"); plt.show()
summary["tenure_band"] = ten.assign(tenure_band=ten.tenure_band.astype(str)).to_dict("records")
summary["job_level"] = lvl.assign(job_level=lvl.job_level.astype(int)).to_dict("records")
summary["promotion_band"] = promo.assign(promo_band=promo.promo_band.astype(str)).to_dict("records")
mw = stats.mannwhitneyu(df.loc[df.attrition_flag == 1, "years_at_company"], df.loc[df.attrition_flag == 0, "years_at_company"])
print(f"Median tenure leavers {df.loc[df.attrition_flag==1,'years_at_company'].median()} vs stayers {df.loc[df.attrition_flag==0,'years_at_company'].median()} yrs; Mann-Whitney p={mw.pvalue:.2g}")
summary["median_tenure_leavers"] = float(df.loc[df.attrition_flag == 1, "years_at_company"].median())
summary["median_tenure_stayers"] = float(df.loc[df.attrition_flag == 0, "years_at_company"].median())
print("Promotion pattern is non-monotonic: recently promoted staff show higher attrition, mostly because they are early-tenure. Not evidence that promotion causes exits.")

# %% [markdown]
# ## 3. Pay: absolute level and internal position
# The dataset has **no external market benchmark**, so *salary competitiveness cannot be measured*. We show (a) absolute monthly income and
# (b) **internal pay ratio** = income ÷ median income of the same job role and level (an internal-equity view only).

# %%
fig, axes = plt.subplots(1, 2, figsize=(12, 3.8))
bins = np.linspace(1000, 20000, 39)
axes[0].hist(df.loc[df.attrition_flag == 0, "monthly_income"], bins=bins, color=vs.BLUE, alpha=0.75, label="Stayed")
axes[0].hist(df.loc[df.attrition_flag == 1, "monthly_income"], bins=bins, color=vs.ORANGE, alpha=0.85, label="Left")
axes[0].set_title("Monthly income distribution", loc="left"); axes[0].set_xlabel("Monthly income (dataset units)"); axes[0].legend()
df["pay_pos"] = pd.cut(df.internal_pay_ratio, [0, 0.85, 1.15, 99], labels=["Below 0.85", "0.85-1.15", "Above 1.15"])
pay = rate_table("pay_pos", ["Below 0.85", "0.85-1.15", "Above 1.15"])
vs.rate_bars(axes[1], pay.pay_pos.astype(str), pay.rate, BASE, title="By internal pay ratio (role+level median)", n=pay.headcount.tolist())
fig.tight_layout(); fig.savefig(FIG / "03_pay.png"); plt.show()
med_l, med_s = df.loc[df.attrition_flag == 1, "monthly_income"].median(), df.loc[df.attrition_flag == 0, "monthly_income"].median()
print(f"Median income leavers {med_l:.0f} vs stayers {med_s:.0f}")
summary["median_income_leavers"], summary["median_income_stayers"] = float(med_l), float(med_s)
summary["internal_pay"] = pay.assign(pay_pos=pay.pay_pos.astype(str)).to_dict("records")
print("internal pay position:", chi2("pay_pos"))

# %% [markdown]
# ## 4. Workload: overtime and business travel

# %%
ot, tr = rate_table("overtime"), rate_table("business_travel", ["Non-Travel", "Travel Rarely", "Travel Frequently"])
fig, axes = plt.subplots(1, 2, figsize=(11, 3.2))
vs.rate_bars(axes[0], ot.overtime, ot.rate, BASE, title="By overtime", n=ot.headcount.tolist(), color=vs.TEAL)
vs.rate_bars(axes[1], tr.business_travel.astype(str), tr.rate, BASE, title="By business travel", n=tr.headcount.tolist(), color=vs.TEAL)
fig.tight_layout(); fig.savefig(FIG / "04_overtime_travel.png"); plt.show()
print("overtime:", chi2("overtime"), "| travel:", chi2("business_travel"))
summary["overtime"] = ot.to_dict("records"); summary["business_travel"] = tr.assign(business_travel=tr.business_travel.astype(str)).to_dict("records")
summary["overtime_chi2"] = chi2("overtime")

# %% [markdown]
# ## 5. Employee experience: satisfaction, environment, work-life balance, involvement

# %%
items = ["job_satisfaction", "environment_satisfaction", "relationship_satisfaction", "work_life_balance", "job_involvement"]
exp = pd.DataFrame({i: df.groupby(i).attrition_flag.mean().mul(100).round(2) for i in items}).T
exp.columns = [f"score {c}" for c in exp.columns]
fig, ax = plt.subplots(figsize=(8, 3.6))
x = np.arange(4); w = 0.16
for k, (item, color) in enumerate(zip(items, [vs.BLUE, vs.TEAL, vs.ORANGE, "#7A5BA6", vs.MUTED])):
    ax.bar(x + (k - 2) * w, exp.loc[item].values, width=w * 0.9, color=color, label=item.replace("_", " "))
ax.axhline(BASE, color=vs.MUTED, ls="--", lw=1); ax.set_xticks(x, ["1 (low)", "2", "3", "4 (high)"])
ax.set_ylabel("Attrition rate (%)"); ax.set_title("Attrition by survey score (1 = lowest)", loc="left"); ax.legend(fontsize=8, ncol=2)
fig.tight_layout(); fig.savefig(FIG / "05_experience.png"); plt.show()
summary["experience_rates"] = exp.to_dict()
sat_l, sat_s = df.loc[df.attrition_flag == 1, "satisfaction_index"].mean(), df.loc[df.attrition_flag == 0, "satisfaction_index"].mean()
print(f"Mean satisfaction index leavers {sat_l:.2f} vs stayers {sat_s:.2f} (1-4 scale)")
summary["satisfaction_index_leavers"], summary["satisfaction_index_stayers"] = round(sat_l, 3), round(sat_s, 3)
exp

# %% [markdown]
# ## 6. Learning participation (training effectiveness is NOT measurable)
# The only training field is `TrainingTimesLastYear` (count of sessions). There is no training outcome, assessment or before/after measure,
# so **training effectiveness cannot be measured** from this data. We report participation and its association with attrition only.

# %%
trn = rate_table("training_times_last_year", list(range(7)))
fig, ax = plt.subplots(figsize=(7, 3.2))
vs.rate_bars(ax, [f"{x} sessions" for x in trn.training_times_last_year], trn.rate, BASE, title="Attrition by training sessions last year", n=trn.headcount.tolist(), color=vs.TEAL)
fig.tight_layout(); fig.savefig(FIG / "06_training.png"); plt.show()
summary["training"] = trn.to_dict("records")
rho = stats.spearmanr(df.training_times_last_year, df.attrition_flag)
print(f"Spearman rho(training, attrition) = {rho.statistic:.3f}, p={rho.pvalue:.2g}; zero-training group n=54 is small.")
summary["training_spearman"] = {"rho": round(float(rho.statistic), 3), "p_value": float(f"{rho.pvalue:.3g}")}

# %% [markdown]
# ## 7. Combined segment: early tenure × overtime × level

# %%
df["tenure_grp"] = np.where(df.years_at_company <= 2, "0-2 yrs", "3+ yrs")
seg = df.groupby(["tenure_grp", "overtime", "job_level"]).attrition_flag.agg(headcount="size", leavers="sum", rate="mean").reset_index()
seg["rate"] = (seg.rate * 100).round(1)
seg = seg[seg.headcount >= 20].sort_values("rate", ascending=False)
summary["top_segments"] = seg.head(5).to_dict("records")
seg.head(8)

# %% [markdown]
# ## 8. Correlation of numeric drivers with attrition (point-biserial)

# %%
num = ["age", "monthly_income", "internal_pay_ratio", "years_at_company", "years_in_current_role", "years_with_curr_manager",
       "years_since_last_promotion", "total_working_years", "num_companies_worked", "distance_from_home", "percent_salary_hike",
       "stock_option_level", "job_level", "training_times_last_year", "satisfaction_index", "work_life_balance", "job_involvement", "performance_rating"]
corr = df[num].corrwith(df.attrition_flag).sort_values()
fig, ax = plt.subplots(figsize=(7, 5))
ax.barh(corr.index, corr.values, color=[vs.ORANGE if v > 0 else vs.BLUE for v in corr.values], height=0.6)
ax.axvline(0, color=vs.INK, lw=0.8); ax.set_title("Correlation with attrition (r)", loc="left"); ax.set_xlabel("orange = higher value, more attrition")
for i, v in enumerate(corr.values): ax.text(v + (0.004 if v >= 0 else -0.004), i, f"{v:.2f}", va="center", ha="left" if v >= 0 else "right", fontsize=8, color=vs.INK)
ax.grid(axis="y", visible=False); fig.tight_layout(); fig.savefig(FIG / "07_correlations.png"); plt.show()
summary["correlations"] = corr.round(3).to_dict()

# %% [markdown]
# ## 9. Reconciliation with SQL and saved summary

# %%
sql = pd.read_csv("04_SQL_Analytics/output/q02_attrition_by_department.csv").set_index("department_name").attrition_rate_pct
py = dept.set_index("department").rate
assert (sql.sort_index() - py.sort_index()).abs().max() < 0.01, "Python and SQL disagree"
print("Department attrition rates reconcile between SQL and Python (max diff < 0.01 pp).")
(ROOT / "05_EDA/eda_summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
print("saved 05_EDA/eda_summary.json and", len(list(FIG.glob('*.png'))), "figures")

# %% [markdown]
# ## Observed findings (associations only)
# 1. Attrition concentrates in early tenure, entry-level roles and Sales Representatives / Laboratory Technicians.
# 2. Overtime is the strongest single categorical association; combined with early tenure and entry level it produces the highest-rate segments.
# 3. Lower satisfaction, environment satisfaction, work-life balance and job involvement scores are associated with higher attrition.
# 4. Lower pay is associated with attrition, but it is entangled with job level and tenure; internal pay position shows a smaller gap.
# 5. Training participation shows a weak association; training *effectiveness* is unmeasurable here.
#
# Exact values are in the outputs above and `05_EDA/eda_summary.json`.
