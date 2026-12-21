
from pathlib import Path
from datetime import datetime
from uuid import uuid4
import re

import duckdb
import polars as pl


DATE_FORMATS = [
    "%d/%m/%y %I:%M %p",
    "%d/%m/%Y %I:%M %p",
    "%d-%m-%Y %H:%M",
    "%d-%m-%y %H:%M",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%d %H:%M:%S",
]

VALID_STATUSES = {
    "OPEN",
    "IN PROGRESS",
    "CLOSED",
    "RESOLVED",
}

SOURCE_COLUMNS = [
    "COMP_NO",
    "REG_DT",
    "CLOSE_DT",
    "COMP_TYPE",
    "ZONE",
    "STATUS",
    "SOURCE",
    "CONSUMER",
    "MOBILE",
    "LOCALITY",
    "RESOLVED_DT",
]


def parse_date(value):
    if value is None or not str(value).strip():
        return None

    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(str(value).strip(), fmt)
        except ValueError:
            continue

    return None



def validate_row(row):
    reasons = []

    comp_no = row["COMP_NO"]
    reg_value = row["REG_DT"]
    close_value = row["CLOSE_DT"]
    resolved_value = row["RESOLVED_DT"]
    status = row["STATUS"]
    source = row["SOURCE"]

    if comp_no is None or not comp_no.strip():
        reasons.append("MISSING_COMP_NO")

    reg_date = parse_date(reg_value)

    if reg_date is None:
        reasons.append("INVALID_REG_DT")

    close_date = None

    if close_value and close_value.strip():
        close_date = parse_date(close_value)

        if close_date is None:
            reasons.append("INVALID_CLOSE_DT")

    resolved_date = None

    if resolved_value and resolved_value.strip():
        resolved_date = parse_date(resolved_value)

        if resolved_date is None:
            reasons.append("INVALID_RESOLVED_DT")

    # Validate registration against closure date.
    if reg_date is not None and close_date is not None:
        if close_date < reg_date:
            reasons.append("INVALID_DATE_SEQUENCE")

    # RESOLVED_DT earlier than REG_DT is not currently
    # a rejection condition. Its business meaning needs confirmation.

    if status is None or status.strip().upper() not in VALID_STATUSES:
        reasons.append("INVALID_STATUS")

    if source is None or not source.strip():
        reasons.append("INVALID_SOURCE")

    return reasons



def create_tables(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pipeline_run_log (
            pipeline_run_id VARCHAR,
            source_file VARCHAR,
            reporting_month VARCHAR,
            start_timestamp TIMESTAMP,
            end_timestamp TIMESTAMP,
            rows_read BIGINT,
            rows_loaded BIGINT,
            rows_rejected BIGINT,
            run_status VARCHAR,
            error_message VARCHAR
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw_complaints (
            COMP_NO VARCHAR,
            REG_DT VARCHAR,
            CLOSE_DT VARCHAR,
            COMP_TYPE VARCHAR,
            ZONE VARCHAR,
            STATUS VARCHAR,
            SOURCE VARCHAR,
            CONSUMER VARCHAR,
            MOBILE VARCHAR,
            LOCALITY VARCHAR,
            RESOLVED_DT VARCHAR,
            source_row_number BIGINT,
            source_file VARCHAR,
            pipeline_run_id VARCHAR,
            ingestion_timestamp TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS rejected_complaints (
            reject_id VARCHAR,
            pipeline_run_id VARCHAR,
            source_file VARCHAR,
            source_row_number BIGINT,
            COMP_NO VARCHAR,
            reason_code VARCHAR,
            rejection_timestamp TIMESTAMP
        )
    """)



def process_file(conn, csv_path, reporting_month):
    file_name = csv_path.name
    run_id = str(uuid4())
    start_timestamp = datetime.now()

    print(f"\nProcessing: {file_name}")

    df = pl.read_csv(csv_path, infer_schema=False)

    missing_columns = set(SOURCE_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"{file_name} is missing columns: {missing_columns}"
        )

    rows_read = df.height
    accepted_rows = []
    rejected_rows = []

    for index, row in enumerate(
        df.iter_rows(named=True),
        start=1
    ):
        reasons = validate_row(row)

        if reasons:
            rejected_rows.append({
                "pipeline_run_id": run_id,
                "source_file": file_name,
                "source_row_number": index,
                "COMP_NO": row["COMP_NO"],
                "reason_code": reasons[0],
            })
        else:
            accepted_rows.append(index)

    rows_loaded = len(accepted_rows)
    rows_rejected = len(rejected_rows)

    if rows_read != rows_loaded + rows_rejected:
        raise ValueError(
            f"Reconciliation failed for {file_name}"
        )

    raw_df = df.with_row_index(
        name="source_row_number",
        offset=1
    )

    raw_df = raw_df.with_columns([
        pl.lit(file_name).alias("source_file"),
        pl.lit(run_id).alias("pipeline_run_id"),
    ])

    reject_df = (
        pl.DataFrame(rejected_rows)
        if rejected_rows
        else None
    )

    raw_registered = False
    reject_registered = False
    transaction_started = False

    try:
        # Check duplicate before registering DataFrames
        existing_result = conn.execute("""
            SELECT COUNT(*)
            FROM pipeline_run_log
            WHERE source_file = ?
            AND run_status = 'SUCCESS'
        """, [file_name]).fetchall()

        existing = existing_result[0][0]

        if existing:
            print("Already loaded. Skipping this file.")
            return False

        conn.register("raw_df", raw_df)
        raw_registered = True

        if reject_df is not None:
            conn.register("reject_df", reject_df)
            reject_registered = True

        conn.execute("BEGIN TRANSACTION")
        transaction_started = True

        conn.execute("""
            INSERT INTO raw_complaints
            SELECT
                COMP_NO,
                REG_DT,
                CLOSE_DT,
                COMP_TYPE,
                ZONE,
                STATUS,
                SOURCE,
                CONSUMER,
                MOBILE,
                LOCALITY,
                RESOLVED_DT,
                source_row_number,
                source_file,
                pipeline_run_id,
                CURRENT_TIMESTAMP
            FROM raw_df
        """)

        if reject_registered:
            conn.execute("""
                INSERT INTO rejected_complaints
                SELECT
                    CAST(uuid() AS VARCHAR),
                    pipeline_run_id,
                    source_file,
                    source_row_number,
                    COMP_NO,
                    reason_code,
                    CURRENT_TIMESTAMP
                FROM reject_df
            """)

        conn.execute("""
            INSERT INTO pipeline_run_log
            VALUES (
                ?, ?, ?,
                ?, CURRENT_TIMESTAMP,
                ?, ?, ?,
                'SUCCESS',
                NULL
            )
        """, [
            run_id,
            file_name,
            reporting_month,
            start_timestamp,
            rows_read,
            rows_loaded,
            rows_rejected,
        ])

        conn.execute("COMMIT")
        transaction_started = False

        print("Rows read:", rows_read)
        print("Rows accepted:", rows_loaded)
        print("Rows rejected:", rows_rejected)
        print("Reconciliation: PASS")

        return True

    except Exception:
        if transaction_started:
            conn.execute("ROLLBACK")
            transaction_started = False
        raise

    finally:
        if reject_registered:
            conn.unregister("reject_df")

        if raw_registered:
            conn.unregister("raw_df")


def main(order="forward", db_name="civicpulse.duckdb"):
    project_root = Path(__file__).resolve().parent.parent

    dataset_folder = project_root / "dataset"
    db_folder = project_root / "data"

    db_folder.mkdir(exist_ok=True)

    db_path = db_folder / db_name

    if not dataset_folder.exists():
        raise FileNotFoundError(dataset_folder)

    pattern = re.compile(
        r"^(?:[A-Za-z0-9-]+_)?complaints_(\d{4})_(\d{2})\.csv$",
        re.IGNORECASE,
    )

    monthly_files = []

    for csv_path in dataset_folder.glob("*.csv"):
        match = pattern.match(csv_path.name)

        if match:
            year = int(match.group(1))
            month = int(match.group(2))

            if 1 <= month <= 12:
                reporting_month = f"{year:04d}-{month:02d}"
                monthly_files.append(
                    (reporting_month, csv_path)
                )

    if order == "forward":
        monthly_files.sort(key=lambda item: item[0])
    elif order == "reverse":
        monthly_files.sort(key=lambda item: item[0], reverse=True)
    else:
        raise ValueError("Order must be 'forward' or 'reverse'")

    if not monthly_files:
        raise FileNotFoundError(
            "No matching monthly complaint CSV files found."
        )

    print("Monthly files discovered:", len(monthly_files))

    conn = duckdb.connect(str(db_path))

    processed_count = 0
    skipped_count = 0

    try:
        create_tables(conn)

        for reporting_month, csv_path in monthly_files:
            was_processed = process_file(
                conn,
                csv_path,
                reporting_month
            )

            if was_processed:
                processed_count += 1
            else:
                skipped_count += 1

    finally:
        conn.close()

    print("\n" + "=" * 40)
    print("MONTHLY INGESTION SUMMARY")
    print("=" * 40)
    print("Files discovered:", len(monthly_files))
    print("New files processed:", processed_count)
    print("Previously loaded files skipped:", skipped_count)
    print("Total files handled:", processed_count + skipped_count)


if __name__ == "__main__":
    main()