
from pathlib import Path
import pandas as pd

DATA_FOLDER = Path(__file__).resolve().parent.parent / "data" / "input"

files = sorted(DATA_FOLDER.glob("*.parquet"))

print("Number of Parquet files found:", len(files))

if not files:
    raise FileNotFoundError(f"No Parquet files found in {DATA_FOLDER}")

for file in files:
    print("\n" + "=" * 60)
    print("FILE:", file.name)

    df = pd.read_parquet(file)

    print("Rows:", len(df))
    print("Columns:", len(df.columns))

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nFirst 5 records:")
    print(df.head().to_string())
