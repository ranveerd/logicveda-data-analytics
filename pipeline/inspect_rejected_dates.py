
from pathlib import Path
from datetime import datetime

import duckdb
import polars as pl

project_root = Path(__file__).resolve().parent.parent

csv_path = project_root / "dataset" / "KJSL_complaints_2025_11.csv"
db_path = project_root / "data" / "civicpulse.duckdb"

formats = [
    "%d/%m/%y %I:%M %p",
    "%d/%m/%Y %I:%M %p",
    "%d-%m-%Y %H:%M",
    "%d-%m-%y %H:%M",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%d %H:%M:%S",
]

def parse_date(value):
    if value is None or not str(value).strip():
        return None

    for fmt in formats:
        try:
            return datetime.strptime(str(value).strip(), fmt)
        except ValueError:
            continue

    return None


df = pl.read_csv(csv_path, infer_schema=False)

conn = duckdb.connect(str(db_path), read_only=True)

rejected = conn.execute("""
    SELECT source_row_number, COMP_NO
    FROM rejected_complaints
    ORDER BY source_row_number
""").fetchall()

conn.close()

print("INVESTIGATING REJECTED RECORDS")
print("--------------------------------")

for row_number, comp_no in rejected:
    row = df.row(row_number - 1, named=True)

    reg = parse_date(row["REG_DT"])
    close = parse_date(row["CLOSE_DT"])
    resolved = parse_date(row["RESOLVED_DT"])

    print(f"\nCSV row: {row_number}")
    print("Complaint:", comp_no)
    print("Registration:", row["REG_DT"])
    print("Closing:", row["CLOSE_DT"])
    print("Resolution:", row["RESOLVED_DT"])

    if reg and close:
        print("Closing before registration:", close < reg)

    if reg and resolved:
        print("Resolution before registration:", resolved < reg)
