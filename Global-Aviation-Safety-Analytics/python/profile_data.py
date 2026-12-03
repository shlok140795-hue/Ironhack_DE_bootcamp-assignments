
from pathlib import Path
import pandas as pd

DATA_FOLDER = Path(__file__).resolve().parent.parent / "data" / "input"

files = sorted(DATA_FOLDER.glob("*.parquet"))

if not files:
    raise FileNotFoundError("No Parquet files found.")

# Read and combine all files
frames = [pd.read_parquet(file) for file in files]
df = pd.concat(frames, ignore_index=True)

print("\n========== DATASET OVERVIEW ==========")
print("Total records:", len(df))
print("Total columns:", len(df.columns))
print("Total files:", len(files))

print("\n========== DATE RANGE ==========")
dates = pd.to_datetime(df["event_date"], errors="coerce")
print("Earliest date:", dates.min())
print("Latest date:", dates.max())

print("\n========== DUPLICATE CHECK ==========")
print("Duplicate IDs:", df["id"].duplicated().sum())

print("\n========== MISSING VALUES (%) ==========")
missing = (df.isnull().mean() * 100).round(2)
print(missing.sort_values(ascending=False).to_string())

print("\n========== OCCURRENCE TYPES ==========")
print(df["occurrence_type"].value_counts(dropna=False).to_string())

print("\n========== SEVERITY ==========")
print(df["severity"].value_counts(dropna=False).to_string())

print("\n========== PRIMARY SOURCES ==========")
print(df["primary_source"].value_counts(dropna=False).head(15).to_string())

print("\n========== AI ENRICHMENT ==========")
print(df["llm_enriched"].value_counts(dropna=False).to_string())

print("\n========== DATASET PROFILE COMPLETED ==========")
