# %% [markdown]
# # TalentIQ Fabric | nb01 Bronze ingestion
# Lands the raw IBM CSV as six logical source extracts with ingestion metadata (same contract as `02_Data_Engineering/ingest_bronze.py`).

# %%
# %run _common   (Fabric)  |  locally the runner prepends _common.py

# %%
# Land the raw file in Files/raw (Fabric): download from IBM's GitHub and verify the SHA-256 before use.
if not LOCAL:
    import urllib.request
    os.makedirs(os.path.dirname(RAW_LOCAL), exist_ok=True)
    if not os.path.exists(RAW_LOCAL):
        urllib.request.urlretrieve(SOURCE_URL, RAW_LOCAL)
    digest = hashlib.sha256(open(RAW_LOCAL, "rb").read()).hexdigest()
    assert digest == EXPECTED_SHA256, f"hash mismatch: {digest}"
    print("raw file verified", digest)

# %%
from pyspark.sql import functions as F
raw = spark.read.option("header", True).option("inferSchema", True).option("encoding", "UTF-8").csv(RAW_PATH)
raw = raw.toDF(*[c.lstrip("﻿") for c in raw.columns])
assert raw.count() == 1470 and len(raw.columns) == 35, (raw.count(), len(raw.columns))
if LOCAL:  # file hash gate (Fabric verifies in the cell above)
    assert hashlib.sha256(open(RAW_PATH, "rb").read()).hexdigest() == EXPECTED_SHA256
batch = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
EXTRACTS = {
    "bronze_hrms": ["EmployeeNumber", "Age", "Gender", "MaritalStatus", "Education", "EducationField", "Department", "JobRole", "JobLevel",
                    "BusinessTravel", "DistanceFromHome", "OverTime", "NumCompaniesWorked", "TotalWorkingYears", "YearsAtCompany",
                    "YearsInCurrentRole", "YearsSinceLastPromotion", "YearsWithCurrManager", "EmployeeCount", "Over18", "StandardHours"],
    "bronze_payroll": ["EmployeeNumber", "MonthlyIncome", "PercentSalaryHike", "StockOptionLevel", "DailyRate", "HourlyRate", "MonthlyRate"],
    "bronze_performance_reviews": ["EmployeeNumber", "PerformanceRating", "JobInvolvement"],
    "bronze_engagement_survey": ["EmployeeNumber", "JobSatisfaction", "EnvironmentSatisfaction", "RelationshipSatisfaction", "WorkLifeBalance"],
    "bronze_training_records": ["EmployeeNumber", "TrainingTimesLastYear"],
    "bronze_exit_data": ["EmployeeNumber", "Attrition"],
}
assert sorted({c for v in EXTRACTS.values() for c in v}) == sorted(raw.columns)
for name, cols in EXTRACTS.items():
    df = raw.select(*cols).withColumn("_batch_id", F.lit(batch)).withColumn("_ingested_at_utc", F.current_timestamp()) \
            .withColumn("_source_file", F.lit("emp_attrition.csv"))
    save(df, name)
    print(name, df.count())
