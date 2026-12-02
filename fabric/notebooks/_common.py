# %% [markdown]
# Shared setup cell (paste at the top of every Fabric notebook, or %run this notebook in Fabric).
# In Fabric: attach the Lakehouse `talentiq_lh`; `spark` already exists; tables are written as Delta via saveAsTable.
# Locally (for testing): set TALENTIQ_FABRIC_LOCAL=1 and TALENTIQ_ROOT; tables are written as Parquet under fabric/_local_lakehouse.

# %%
import hashlib, os
from datetime import datetime, timezone

LOCAL = os.environ.get("TALENTIQ_FABRIC_LOCAL") == "1"
if LOCAL:
    from pyspark.sql import SparkSession
    spark = SparkSession.builder.master("local[2]").appName("talentiq-fabric-local").config("spark.ui.enabled", "false") \
        .config("spark.sql.shuffle.partitions", "4").getOrCreate()
    ROOT = os.environ["TALENTIQ_ROOT"]
    RAW_PATH = f"{ROOT}/01_Raw_Datasets/ibm_hr_attrition/emp_attrition.csv"
    LAKE = f"{ROOT}/fabric/_local_lakehouse/Tables"
else:
    RAW_PATH = "Files/raw/emp_attrition.csv"            # Spark path inside the attached Lakehouse
    RAW_LOCAL = "/lakehouse/default/Files/raw/emp_attrition.csv"  # same file via the notebook's local mount
    LAKE = None
SOURCE_URL = "https://raw.githubusercontent.com/IBM/employee-attrition-aif360/master/data/emp_attrition.csv"
EXPECTED_SHA256 = "a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659"


def save(df, name):
    """Write a table: Delta table in Fabric, Parquet folder locally."""
    if LOCAL:
        df.write.mode("overwrite").parquet(f"{LAKE}/{name}")
    else:
        df.write.mode("overwrite").format("delta").option("overwriteSchema", "true").saveAsTable(name)
    df.createOrReplaceTempView(name)


def load(name):
    df = spark.read.parquet(f"{LAKE}/{name}") if LOCAL else spark.table(name)
    df.createOrReplaceTempView(name)
    return df
