"""Reusable, leakage-safe feature transformers (importable so saved models load outside the notebook)."""
from __future__ import annotations

import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

NUM = ["years_at_company", "years_in_current_role", "years_since_last_promotion", "years_with_curr_manager",
       "total_working_years", "num_companies_worked", "distance_from_home", "monthly_income", "percent_salary_hike",
       "stock_option_level", "job_level", "education_level", "performance_rating", "job_involvement", "job_satisfaction",
       "environment_satisfaction", "relationship_satisfaction", "work_life_balance", "training_times_last_year"]
CAT = ["department", "job_role", "business_travel", "overtime", "education_field"]
PROTECTED = ["gender", "age", "marital_status"]


class InternalPayRatio(BaseEstimator, TransformerMixin):
    """Adds income / median income of the same job role and level. Medians are learned on the fitting data only."""

    def fit(self, X, y=None):
        self.medians_ = X.groupby(["job_role", "job_level"]).monthly_income.median()
        self.global_ = float(X.monthly_income.median())
        return self

    def transform(self, X):
        X = X.copy()
        keys = pd.MultiIndex.from_frame(X[["job_role", "job_level"]])
        med = self.medians_.reindex(keys).fillna(self.global_).values
        X["internal_pay_ratio"] = X.monthly_income / med
        return X
