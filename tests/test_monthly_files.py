
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_ROOT / "dataset"

monthly_files = sorted(
    file for file in DATASET_DIR.glob("KJSL_complaints_*.csv")
    if file.stem != "KJSL_complaints_targets"
)

print("Total monthly files:", len(monthly_files))

print("\nForward order:")
for file in monthly_files:
    print(file.name)

print("\nReverse order:")
for file in reversed(monthly_files):
    print(file.name)

assert len(monthly_files) == 12, "Expected exactly 12 monthly files"

print("\nPASS: All 12 monthly files discovered.")
