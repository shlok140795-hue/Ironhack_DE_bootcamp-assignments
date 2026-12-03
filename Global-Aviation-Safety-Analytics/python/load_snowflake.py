
from pathlib import Path
import os
import pandas as pd

from dotenv import load_dotenv
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_DIR / "data" / "input"

# Load credentials
load_dotenv(PROJECT_DIR / ".env")

conn = None

try:
    # Find all Parquet files
    files = sorted(DATA_FOLDER.glob("*.parquet"))

    if len(files) != 3:
        raise ValueError(f"Expected 3 Parquet files, found {len(files)}")

    # Read and combine the files
    frames = [pd.read_parquet(file) for file in files]
    df = pd.concat(frames, ignore_index=True)

    print("Total records:", len(df))

    if len(df) != 223623:
        raise ValueError("Record count does not match the inspected dataset.")

    if df["id"].duplicated().any():
        raise ValueError("Duplicate IDs detected. Loading stopped.")

    # Prepare column names for Snowflake
    df.columns = [
        col.strip().upper()
        for col in df.columns
    ]

    # Convert event date to datetime
    #df["EVENT_DATE"] = pd.to_datetime(
    #    df["EVENT_DATE"],
    #    errors="raise"
    #) 
    

    # Preserve original date values, including year-month dates
    df["EVENT_DATE"] = df["EVENT_DATE"].astype("string")

    # Connect to Snowflake
    conn = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema="RAW"
    )

    cursor = conn.cursor()

    # Prevent accidental duplicate loading
    cursor.execute("""
        SELECT COUNT(*)
        FROM AVIATION_SAFETY_DB.INFORMATION_SCHEMA.TABLES
        WHERE TABLE_SCHEMA = 'RAW'
          AND TABLE_NAME = 'RAW_OCCURRENCES'
    """)

    if cursor.fetchone()[0] > 0:
        raise RuntimeError(
            "RAW_OCCURRENCES already exists. "
            "Loading stopped to prevent duplicate records."
        )

    print("Uploading records to Snowflake...")

    success, nchunks, nrows, output = write_pandas(
        conn=conn,
        df=df,
        table_name="RAW_OCCURRENCES",
        database="AVIATION_SAFETY_DB",
        schema="RAW",
        auto_create_table=True,
        overwrite=False,
        quote_identifiers=False,
        use_logical_type=True
    )

    if not success or nrows != len(df):
        raise RuntimeError(
            f"Upload incomplete. Success={success}, rows={nrows}"
        )

    cursor.execute("""
        SELECT COUNT(*)
        FROM AVIATION_SAFETY_DB.RAW.RAW_OCCURRENCES
    """)

    snowflake_count = cursor.fetchone()[0]

    print("\n========== LOAD COMPLETED ==========")
    print("Upload successful:", success)
    print("Chunks uploaded:", nchunks)
    print("Rows uploaded:", nrows)
    print("Rows in Snowflake:", snowflake_count)

except Exception as error:
    print("\nLOAD FAILED:")
    print(error)

finally:
    if conn:
        conn.close()
