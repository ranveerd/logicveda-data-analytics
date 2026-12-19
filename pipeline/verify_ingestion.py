from pathlib import Path
import duckdb


def main():
    project_root = Path(__file__).resolve().parent.parent
    db_path = project_root / "data" / "civicpulse.duckdb"

    conn = duckdb.connect(str(db_path), read_only=True)

    print("\nMONTHLY INGESTION LOG")
    print("=" * 80)

    results = conn.execute("""
        SELECT
            source_file,
            rows_read,
            rows_loaded,
            rows_rejected,
            run_status
        FROM pipeline_run_log
        ORDER BY source_file
    """).fetchall()

    for row in results:
        print(row)

    print("\nREJECTION REASONS BY MONTH")
    print("=" * 80)

    results = conn.execute("""
        SELECT
            source_file,
            reason_code,
            COUNT(*) AS rejected_count
        FROM rejected_complaints
        GROUP BY source_file, reason_code
        ORDER BY source_file, rejected_count DESC
    """).fetchall()

    for row in results:
        print(row)

    print("\nTOTAL DATABASE COUNTS")
    print("=" * 80)

    for table in ["raw_complaints", "rejected_complaints", "pipeline_run_log"]:
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]
        print(f"{table}: {count}")

    conn.close()


if __name__ == "__main__":
    main()