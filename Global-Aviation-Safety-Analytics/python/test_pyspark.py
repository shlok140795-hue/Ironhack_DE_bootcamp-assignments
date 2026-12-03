
import os
import sys

# Tell Spark to use Python from this project's virtual environment
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("AviationSafetyAnalytics")
    .master("local[*]")
    .config("spark.sql.shuffle.partitions", "4")
    .config("spark.pyspark.python", sys.executable)
    .config("spark.pyspark.driver.python", sys.executable)
    .getOrCreate()
)

print("Python executable:", sys.executable)
print("Spark version:", spark.version)
print("Spark session created successfully!")

data = [
    (1, "accident", "fatal"),
    (2, "accident", "minor"),
    (3, "incident", "serious_incident")
]

columns = ["id", "occurrence_type", "severity"]

df = spark.createDataFrame(data, columns)

df.show()

print("PySpark test completed successfully!")

spark.stop()
