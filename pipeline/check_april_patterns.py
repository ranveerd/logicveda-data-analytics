
import duckdb
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "civicpulse.duckdb"

conn = duckdb.connect(str(DB), read_only=True)

query = """
SELECT
    COUNT(*) AS total_rows,
    COUNT(*) FILTER (
        WHERE TRY_STRPTIME(REG_DT, '%d-%m-%Y %H:%M') IS NOT NULL
           OR TRY_STRPTIME(REG_DT, '%d/%m/%y %I:%M %p') IS NOT NULL
    ) AS registration_dates_parsed,
    COUNT(*) FILTER (
        WHERE TRY_STRPTIME(CLOSE_DT, '%d-%m-%Y %H:%M') IS NOT NULL
           OR TRY_STRPTIME(CLOSE_DT, '%d/%m/%y %I:%M %p') IS NOT NULL
    ) AS close_dates_parsed,
    COUNT(*) FILTER (
        WHERE TRY_STRPTIME(RESOLVED_DT, '%d-%m-%Y %H:%M') IS NOT NULL
    ) AS resolved_dates_parsed,
    COUNT(*) FILTER (
        WHERE TRY_STRPTIME(RESOLVED_DT, '%d-%m-%Y %H:%M')
            < TRY_STRPTIME(REG_DT, '%d-%m-%Y %H:%M')
    ) AS resolved_before_registration
FROM raw_complaints
WHERE source_file = 'KJSL_complaints_2026_04.csv'
"""

print(conn.execute(query).fetchall())
conn.close()
