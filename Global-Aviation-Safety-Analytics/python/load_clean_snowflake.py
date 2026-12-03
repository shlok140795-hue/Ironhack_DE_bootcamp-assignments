
import os
import sys
from pathlib import Path

# Hadoop configuration
HADOOP_HOME = r"D:\hadoop"
os.environ["HADOOP_HOME"] = HADOOP_HOME
os.environ["PATH"] = HADOOP_HOME + r"\bin;" + os.environ["PATH"]

from dotenv import load_dotenv
import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_DIR / "data" / "processed" / "cleaned_occurrences"

# Load environment variables
load_dotenv(PROJECT_DIR / ".env")

# Read cleaned Parquet files
print("Reading cleaned Parquet files...")

parquet_files = list(CLEAN_DIR.glob("*.parquet"))

if not parquet_files:
    raise FileNotFoundError(f"No Parquet files found in {CLEAN_DIR}")

df = pd.concat(
    [pd.read_parquet(file) for file in parquet_files],
    ignore_index=True
)

# Add date precision using the same rules as PySpark
date = df["event_date"].astype("string")

df["date_precision"] = "unknown"
df.loc[date.str.fullmatch(r"\d{4}-\d{2}-\d{2}", na=False), "date_precision"] = "day"
df.loc[date.str.fullmatch(r"\d{4}-\d{2}", na=False), "date_precision"] = "month"
df.loc[date.str.fullmatch(r"\d{4}", na=False), "date_precision"] = "year"

# Convert pandas missing values to None for Snowflake
df = df.astype(object).where(pd.notna(df), None)

# Snowflake connection
conn = snowflake.connector.connect(
    account=os.getenv("SNOWFLAKE_ACCOUNT"),
    user=os.getenv("SNOWFLAKE_USER"),
    password=os.getenv("SNOWFLAKE_PASSWORD"),
    warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
    database=os.getenv("SNOWFLAKE_DATABASE"),
    schema="CLEAN"
)

try:
    # Replace existing CLEAN table data, not the table structure
    #cursor = conn.cursor()
    #cursor.execute(
    #    "TRUNCATE TABLE AVIATION_SAFETY_DB.CLEAN.CLEAN_OCCURRENCES"
    #)

    print("Uploading cleaned records to Snowflake...")

    success, nchunks, nrows, output = write_pandas(
        conn=conn,
        df=df,
        table_name="CLEAN_OCCURRENCES",
        database="AVIATION_SAFETY_DB",
        schema="CLEAN",
        quote_identifiers=False
    )

    print("\n========== CLEAN LOAD SUMMARY ==========")
    print("Upload successful:", success)
    print("Chunks uploaded:", nchunks)
    print("Rows uploaded:", nrows)

finally:
    conn.close()

print("\nCLEAN Snowflake load completed.")
