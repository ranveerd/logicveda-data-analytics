
from pathlib import Path
import subprocess
import sys

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "civicpulse.duckdb"
INGEST_SCRIPT = PROJECT_ROOT / "pipeline" / "ingest.py"

# One month to verify
MONTH_FILE = "KJSL_complaints_2025_11.csv"


def get_month_counts():
    """Return accepted, rejected and total row counts for one month."""
    conn = duckdb.connect(str(DB_PATH), read_only=True)

    accepted = conn.execute(
        """
        SELECT COUNT(*)
        FROM raw_complaints
        WHERE source_file = ?
        """,
        [MONTH_FILE],
    ).fetchone()[0]

    rejected = conn.execute(
        """
        SELECT COUNT(*)
        FROM rejected_complaints
        WHERE source_file = ?
        """,
        [MONTH_FILE],
    ).fetchone()[0]

    conn.close()

    return accepted, rejected, accepted + rejected


def run_ingestion():
    """Run the existing ingestion pipeline."""
    subprocess.run(
        [sys.executable, str(INGEST_SCRIPT)],
        cwd=PROJECT_ROOT,
        check=True,
    )


def main():
    print("REPEAT-LOAD TEST")
    print(f"Testing month: {MONTH_FILE}")

    # First ingestion
    run_ingestion()
    first_counts = get_month_counts()

    # Second ingestion of the same monthly dataset
    run_ingestion()
    second_counts = get_month_counts()

    print("\nFirst load:")
    print(f"Accepted: {first_counts[0]}")
    print(f"Rejected: {first_counts[1]}")
    print(f"Total:    {first_counts[2]}")

    print("\nSecond load:")
    print(f"Accepted: {second_counts[0]}")
    print(f"Rejected: {second_counts[1]}")
    print(f"Total:    {second_counts[2]}")

    assert first_counts == second_counts, (
        "FAIL: Row counts changed after repeat loading!"
    )

    print("\nPASS: Repeat loading did not change row counts.")


if __name__ == "__main__":
    main()
