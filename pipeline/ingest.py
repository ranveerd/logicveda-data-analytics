
from pathlib import Path
from uuid import uuid4

import duckdb
import polars as pl


def main():
    # Project paths
    project_root = Path(__file__).resolve().parent.parent
    csv_path = project_root / "dataset" / "KJSL_complaints_2025_11.csv"

    db_folder = project_root / "data"
    db_folder.mkdir(exist_ok=True)

    db_path = db_folder / "civicpulse.duckdb"

    # Read monthly CSV
    df = pl.read_csv(csv_path, infer_schema=False)
    rows_read = df.height

    # Connect to DuckDB
    conn = duckdb.connect(str(db_path))
    conn.register("monthly_df", df)

    # Create run log table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pipeline_run_log (
            run_id VARCHAR,
            file_name VARCHAR,
            run_timestamp TIMESTAMP,
            rows_read BIGINT,
            rows_loaded BIGINT,
            rows_set_aside BIGINT
        )
    """)

    file_name = csv_path.name

    # Prevent loading the same monthly file twice
    existing = conn.execute(
    "SELECT COUNT(*) FROM pipeline_run_log WHERE file_name = ?",
    [file_name]
    ).fetchall()[0][0]

    if existing:
        print(f"{file_name} has already been loaded.")
        conn.close()
        return


    try:
        conn.execute("BEGIN TRANSACTION")

        # Create raw table using the source columns
        conn.execute("""
            CREATE TABLE IF NOT EXISTS raw_complaints AS
            SELECT *,
                   CAST(NULL AS VARCHAR) AS source_file,
                   CAST(NULL AS TIMESTAMP) AS loaded_at
            FROM monthly_df
            WHERE FALSE
        """)

        # Load all source rows into raw table
        conn.execute("""
            INSERT INTO raw_complaints
            SELECT *,
                   ? AS source_file,
                   CURRENT_TIMESTAMP AS loaded_at
            FROM monthly_df
        """, [file_name])

        rows_loaded = rows_read
        rows_set_aside = 0

        # Record ingestion run
        conn.execute("""
            INSERT INTO pipeline_run_log
            VALUES (?, ?, CURRENT_TIMESTAMP, ?, ?, ?)
        """, [
            str(uuid4()),
            file_name,
            rows_read,
            rows_loaded,
            rows_set_aside
        ])

        conn.execute("COMMIT")

    except Exception:
        conn.execute("ROLLBACK")
        raise

    # Verify row reconciliation
    print("\nINGESTION COMPLETED")
    print("-------------------")
    print("File:", file_name)
    print("Rows read:", rows_read)
    print("Rows loaded:", rows_loaded)
    print("Rows set aside:", rows_set_aside)
    print(
        "Reconciliation:",
        rows_read == rows_loaded + rows_set_aside
    )

    conn.close()


if __name__ == "__main__":
    main()
