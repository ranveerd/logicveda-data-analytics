from pathlib import Path
import sys

import duckdb

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from pipeline.ingest import main


DATA_DIR = PROJECT_ROOT / "data"

FORWARD_DB = DATA_DIR / "test_forward.duckdb"
REVERSE_DB = DATA_DIR / "test_reverse.duckdb"


def remove_test_databases():
    for db_path in [FORWARD_DB, REVERSE_DB]:
        if db_path.exists():
            db_path.unlink()


def get_database_results(db_path):
    conn = duckdb.connect(str(db_path), read_only=True)

    monthly_results = conn.execute("""
        SELECT
            r.source_file,
            COUNT(*) AS raw_rows,
            COUNT(DISTINCT r.source_row_number) AS unique_source_rows,
            COUNT(DISTINCT r.source_file || ':' ||
                CAST(r.source_row_number AS VARCHAR)) AS unique_row_keys,
            COUNT(DISTINCT l.pipeline_run_id) AS run_count,
            SUM(l.rows_read) AS rows_read,
            SUM(l.rows_loaded) AS rows_loaded,
            SUM(l.rows_rejected) AS rows_rejected
        FROM raw_complaints r
        JOIN pipeline_run_log l
            ON r.source_file = l.source_file
        GROUP BY r.source_file
        ORDER BY r.source_file
    """).fetchall()

    log_counts = conn.execute("""
        SELECT source_file, COUNT(*) AS run_count
        FROM pipeline_run_log
        WHERE run_status = 'SUCCESS'
        GROUP BY source_file
        ORDER BY source_file
    """).fetchall()

    totals = conn.execute("""
        SELECT
            (SELECT COUNT(*) FROM raw_complaints),
            (SELECT COUNT(*) FROM rejected_complaints),
            (SELECT COUNT(*) FROM pipeline_run_log)
    """).fetchone()

    duplicate_keys = conn.execute("""
        SELECT COUNT(*)
        FROM (
            SELECT source_file, source_row_number
            FROM raw_complaints
            GROUP BY source_file, source_row_number
            HAVING COUNT(*) > 1
        )
    """).fetchone()[0]

    conn.close()

    return monthly_results, log_counts, totals, duplicate_keys


def main_test():
    print("\nSTARTING LOAD ORDER TEST")

    remove_test_databases()

    print("\nLoading in forward order...")
    main(order="forward", db_name=FORWARD_DB.name)

    print("\nLoading in reverse order...")
    main(order="reverse", db_name=REVERSE_DB.name)

    forward = get_database_results(FORWARD_DB)
    reverse = get_database_results(REVERSE_DB)

    print("\nFORWARD TOTALS:", forward[2])
    print("REVERSE TOTALS:", reverse[2])

    assert forward[0] == reverse[0], (
        "Monthly row counts differ between loading orders"
    )

    assert forward[1] == reverse[1], (
        "Run-log entries differ between loading orders"
    )

    assert forward[2] == reverse[2], (
        "Final database totals differ"
    )

    assert len(forward[1]) == 12, "Expected 12 run-log entries"

    assert all(count == 1 for _, count in forward[1]), (
        "A month appears more than once in the forward run log"
    )

    assert all(count == 1 for _, count in reverse[1]), (
        "A month appears more than once in the reverse run log"
    )

    assert forward[2] == (31845, 357, 12), (
        "Unexpected final row counts"
    )

    assert forward[3] == 0 and reverse[3] == 0, (
        "Duplicate source-row keys found"
    )

    print("\nPASS: Forward and reverse counts match.")
    print("PASS: All 12 months appear once in each run log.")
    print("PASS: No duplicate source-row keys.")
    print("PASS: Final totals match expected values.")
    print("\nALL LOAD ORDER TESTS PASSED!")


if __name__ == "__main__":
    main_test()
