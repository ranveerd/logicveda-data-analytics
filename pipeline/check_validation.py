
from pathlib import Path
from datetime import datetime
import polars as pl

project_root = Path(__file__).resolve().parent.parent
csv_path = project_root / "dataset" / "KJSL_complaints_2025_11.csv"

df = pl.read_csv(csv_path, infer_schema=False)

date_formats = [
    "%d/%m/%y %I:%M %p",
    "%d/%m/%Y %I:%M %p",
    "%d-%m-%Y %H:%M",
    "%d-%m-%y %H:%M",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%d %H:%M:%S",
]

def is_valid_date(value):
    if value is None or value.strip() == "":
        return True

    for fmt in date_formats:
        try:
            datetime.strptime(value.strip(), fmt)
            return True
        except ValueError:
            pass

    return False


for col in ["REG_DT", "CLOSE_DT", "RESOLVED_DT"]:
    invalid = [
        value
        for value in df[col].to_list()
        if not is_valid_date(value)
    ]

    print(f"\n{col} unparseable values: {len(invalid)}")
    print("Examples:", invalid[:10])


print("\nZONE VALUES:")
print(df["ZONE"].unique().sort().to_list())

print("\nSOURCE VALUES:")
print(df["SOURCE"].unique().sort().to_list())
