
import os
import sys
from pathlib import Path

# Hadoop and Python configuration
HADOOP_HOME = r"D:\hadoop"
os.environ["HADOOP_HOME"] = HADOOP_HOME
os.environ["PATH"] = HADOOP_HOME + r"\bin;" + os.environ["PATH"]
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, trim, when

# Project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = PROJECT_DIR / "data" / "input"
OUTPUT_DIR = PROJECT_DIR / "data" / "processed" / "cleaned_occurrences"

# Start Spark
spark = (
    SparkSession.builder
    .appName("AviationSafetyDataCleaning")
    .master("local[*]")
    .config("spark.sql.shuffle.partitions", "4")
    .config("spark.pyspark.python", sys.executable)
    .config("spark.pyspark.driver.python", sys.executable)
    .config("spark.hadoop.hadoop.home.dir", HADOOP_HOME)
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

print("Reading aviation data...")

df = spark.read.parquet(str(INPUT_DIR / "*.parquet"))

# Standardize column names
for old_name in df.columns:
    df = df.withColumnRenamed(old_name, old_name.strip().lower())

# Remove duplicate records using unique occurrence ID
before_count = df.count()
df = df.dropDuplicates(["id"])
after_count = df.count()

# Clean text fields without replacing missing values
text_columns = [
    "occurrence_type", "severity", "country_iso",
    "aircraft_category", "phase", "category",
    "primary_source", "type_full"
]

for column_name in text_columns:
    df = df.withColumn(
        column_name,
        when(
            trim(col(column_name)) == "",
            None
        ).otherwise(trim(col(column_name)))
    )

# Add date precision indicator.
# Preserve original event_date because some dates are only YYYY-MM.
df = df.withColumn(
    "date_precision",
    when(
        col("event_date").rlike(r"^\d{4}-\d{2}-\d{2}$"),
        "day"
    ).when(
        col("event_date").rlike(r"^\d{4}-\d{2}$"),
        "month"
    ).when(
        col("event_date").rlike(r"^\d{4}$"),
        "year"
    ).otherwise("unknown")
)

# Save cleaned data
print("Saving cleaned data...")

df.write.mode("overwrite").parquet(str(OUTPUT_DIR))

print("\n========== CLEANING SUMMARY ==========")
print("Records before deduplication:", before_count)
print("Records after deduplication:", after_count)
print("Duplicate records removed:", before_count - after_count)
print("Output location:", OUTPUT_DIR)
print("Output records:", df.count())

spark.stop()

print("\n========== CLEANING COMPLETED ==========")
