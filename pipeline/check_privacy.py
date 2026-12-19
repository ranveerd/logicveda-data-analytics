
import duckdb

conn = duckdb.connect(
    "data/civicpulse.duckdb",
    read_only=True
)

for table in ["raw_complaints", "rejected_complaints"]:
    columns = conn.execute("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_name = ?
        ORDER BY ordinal_position
    """, [table]).fetchall()

    column_names = [row[0].upper() for row in columns]

    print(f"\n{table.upper()}")
    print("Has CONSUMER:", "CONSUMER" in column_names)
    print("Has MOBILE:", "MOBILE" in column_names)

    if table == "rejected_complaints":
        assert "CONSUMER" not in column_names
        assert "MOBILE" not in column_names

print("\nPRIVACY CHECK PASSED")
conn.close()
