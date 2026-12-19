
from pathlib import Path

import duckdb


def main():
    project_root = Path(__file__).resolve().parent.parent
    db_path = project_root / "data" / "civicpulse.duckdb"
    sql_folder = project_root / "sql"

    sql_files = [
        "dim_complaint_type.sql",
        "dim_zone.sql",
        "dim_locality.sql",
        "dim_source.sql",
        "dim_calendar.sql",
        "fact_complaints.sql",
        "fact_incidents.sql",
        "bridge_complaint_incident.sql",
        "daily_complaint_metrics.sql",
    ]

    connection = duckdb.connect(str(db_path))

    try:
        print("\nBUILDING CIVICPULSE WAREHOUSE\n")

        for filename in sql_files:
            sql_path = sql_folder / filename

            print(f"Executing: {filename}")

            sql_query = sql_path.read_text(encoding="utf-8")
            connection.execute(sql_query)

            print(f"SUCCESS: {filename}\n")

        print("ALL WAREHOUSE TABLES CREATED SUCCESSFULLY")

        print("\nFACT TABLE ROWS:")
        print(
            connection.execute(
                "SELECT COUNT(*) FROM fact_complaints"
            ).fetchone()[0]
        )

        print("\nDAILY METRIC ROWS:")
        print(
            connection.execute(
                "SELECT COUNT(*) FROM daily_complaint_metrics"
            ).fetchone()[0]
        )

    except Exception as error:
        print(f"\nWAREHOUSE BUILD FAILED: {error}")
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    main()
