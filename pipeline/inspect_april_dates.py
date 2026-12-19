
import duckdb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "civicpulse.duckdb"

conn = duckdb.connect(str(DB_PATH), read_only=True)

query = """
SELECT
    r.source_row_number,
    r.COMP_NO,
    r.REG_DT,
    r.CLOSE_DT,
    r.RESOLVED_DT
FROM raw_complaints r
INNER JOIN rejected_complaints x
    ON r.source_file = x.source_file
    AND r.source_row_number = x.source_row_number
WHERE r.source_file = 'KJSL_complaints_2026_04.csv'
  AND x.reason_code = 'INVALID_DATE_SEQUENCE'
ORDER BY r.source_row_number
LIMIT 15
"""

results = conn.execute(query).fetchall()

print("\nAPRIL 2026 — REJECTED DATE SAMPLES")
print("=" * 80)

for row in results:
    print(row)

conn.close()
