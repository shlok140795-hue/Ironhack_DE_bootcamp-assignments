
import os
import sys
from pathlib import Path

# Configure Python for PySpark inside the Airflow container.
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lit, trim, when


INPUT_DIR = Path("/opt/airflow/data/input")
OUTPUT_DIR = Path("/opt/airflow/data/processed/cleaned_occurrences")


def main():
    spark = (
        SparkSession.builder
        .appName("AviationSafetyAirflowCleaning")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "4")
        .getOrCreate()
    )

    try:
        print("Reading source Parquet files...")

        df = spark.read.parquet(str(INPUT_DIR))

        # Normalize column names.
        for old_name in df.columns:
            df = df.withColumnRenamed(
                old_name, old_name.lower()
            )

        records_before = df.count()
        print(f"Records before cleaning: {records_before:,}")

        # Remove duplicate occurrence IDs.
        df = df.dropDuplicates(["id"])

        # Trim text fields and convert blank values to null.
        for field in df.schema.fields:
            if field.dataType.simpleString() == "string":
                df = df.withColumn(
                    field.name,
                    when(
                        trim(col(field.name)) == "",
                        lit(None)
                    ).otherwise(trim(col(field.name)))
                )

        # Preserve the original event_date text.
        # Classify its available date precision.
        df = df.withColumn(
            "date_precision",
            when(
                col("event_date").rlike(r"^\d{4}-\d{2}-\d{2}$"),
                lit("day")
            ).when(
                col("event_date").rlike(r"^\d{4}-\d{2}$"),
                lit("month")
            ).when(
                col("event_date").rlike(r"^\d{4}$"),
                lit("year")
            ).otherwise(lit("unknown"))
        )

        records_after = df.count()
        print(f"Records after cleaning: {records_after:,}")
        print(f"Duplicate records removed: {records_before - records_after:,}")

        # Replace the previous cleaned output when this script runs.
        print(f"Writing cleaned data to: {OUTPUT_DIR}")

        (
            df.write
            .mode("overwrite")
            .parquet(str(OUTPUT_DIR))
        )

        print("PySpark cleaning completed successfully.")

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
