
import os
import sys
from pathlib import Path

HADOOP_HOME = r"D:\hadoop"

os.environ["HADOOP_HOME"] = HADOOP_HOME
os.environ["PATH"] = HADOOP_HOME + r"\bin;" + os.environ["PATH"]

# Configure Python interpreter for Spark workers
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.functions import col

# Project directories
PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = PROJECT_DIR / "data" / "input"

# Start Spark
spark = (
    SparkSession.builder
    .appName("AviationSafetyDataTransformation")
    .master("local[*]")
    .config("spark.sql.shuffle.partitions", "4")
    .config("spark.pyspark.python", sys.executable)
    .config("spark.hadoop.fs.file.impl", "org.apache.hadoop.fs.LocalFileSystem")
    .config("spark.pyspark.driver.python", sys.executable)
    .config("spark.hadoop.hadoop.home.dir", HADOOP_HOME)
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

print("\n========== AVIATION DATA PROCESSING ==========")

# Read all Parquet files
df = spark.read.parquet(str(INPUT_DIR / "*.parquet"))

# Display record count
print("\nTotal records:", df.count())

# Display number of columns
print("Total columns:", len(df.columns))

# Display column names
print("\nColumn names:")
print(df.columns)

# Display sample records
print("\nSample records:")
df.show(5, truncate=False)

# Display schema
print("\nDataset schema:")
df.printSchema()

spark.stop()

print("\n========== DATA READING COMPLETED ==========")

