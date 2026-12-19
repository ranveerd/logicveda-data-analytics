
from pathlib import Path
import polars as pl

project_root = Path(__file__).resolve().parent.parent
csv_path = project_root / "dataset" / "KJSL_complaints_2025_11.csv"

df = pl.read_csv(csv_path, infer_schema=False)

# Check date columns
for col in ["REG_DT", "CLOSE_DT", "RESOLVED_DT"]:
    missing = df[col].null_count()
    empty = df[col].str.strip_chars().eq("").sum()

    print(f"\n{col}")
    print("Total:", df[col].len())
    print("Missing:", missing)
    print("Empty:", empty)

# Check distinct status values
print("\nSTATUS VALUES:")
print(df["STATUS"].unique().sort().to_list())

# Check distinct complaint types
print("\nCOMP_TYPE VALUES:")
print(df["COMP_TYPE"].unique().sort().to_list())
