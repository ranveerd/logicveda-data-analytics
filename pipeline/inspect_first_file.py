
from pathlib import Path
import polars as pl

# Locate the first monthly CSV
project_root = Path(__file__).resolve().parent.parent
file_path = project_root / "dataset" / "KJSL_complaints_2025_11.csv"

# Read CSV without automatically changing data types
df = pl.read_csv(file_path, infer_schema=False)

print("\nColumn Names:")
print(df.columns)

print("\nFirst 5 Rows:")
print(df.head(5))

print("\nTotal Rows:")
print(df.height)

print("\nData Schema:")
print(df.schema)
