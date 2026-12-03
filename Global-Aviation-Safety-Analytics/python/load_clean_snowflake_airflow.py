
import os
from pathlib import Path

import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas


INPUT_DIR = Path(
    "/opt/airflow/data/processed/cleaned_occurrences"
)

DATABASE = "AVIATION_SAFETY_DB"
SCHEMA = "CLEAN"
TABLE = "CLEAN_OCCURRENCES"
WAREHOUSE = "AVIATION_WH"


def main():
    files = sorted(INPUT_DIR.glob("*.parquet"))

    if not files:
        raise FileNotFoundError(
            f"No Parquet files found in {INPUT_DIR}"
        )

    print(f"Reading {len(files)} cleaned Parquet files...")

    df = pd.concat(
        [pd.read_parquet(file) for file in files],
        ignore_index=True
    )

    # Match Snowflake's uppercase column names.
    df.columns = [column.upper() for column in df.columns]

    if "ID" not in df.columns:
        raise ValueError("Required ID column is missing.")

    if df["ID"].duplicated().any():
        raise ValueError("Duplicate occurrence IDs detected.")

    print(f"Records ready for Snowflake: {len(df):,}")

    connection = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        warehouse=WAREHOUSE,
        database=DATABASE,
        schema=SCHEMA,
    )

    try:
        print("Uploading cleaned records to Snowflake...")

        success, chunks, rows, _ = write_pandas(
            connection,
            df,
            table_name=TABLE,
            database=DATABASE,
            schema=SCHEMA,
            auto_create_table=False,
            overwrite=True,
        )

        if not success or rows != len(df):
            raise RuntimeError(
                f"Snowflake upload incomplete. "
                f"Success={success}, rows uploaded={rows}"
            )

        cursor = connection.cursor()

        try:
            cursor.execute(
                f"SELECT COUNT(*) FROM {DATABASE}.{SCHEMA}.{TABLE}"
            )
            snowflake_count = cursor.fetchone()[0]
        finally:
            cursor.close()

        if snowflake_count != len(df):
            raise RuntimeError(
                f"Row count mismatch: uploaded {len(df):,}, "
                f"Snowflake contains {snowflake_count:,}"
            )

        print(f"Upload successful: {rows:,} rows")
        print(f"Verified Snowflake count: {snowflake_count:,}")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
