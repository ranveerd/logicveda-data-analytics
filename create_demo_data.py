
from pathlib import Path
import pandas as pd
import random
from datetime import date, timedelta

random.seed(42)

categories = [
    "LEAKAGE",
    "NO WATER",
    "LOW PRESSURE",
    "SEWER OVERFLOW",
    "CONTAMINATED WATER",
    "METER FAULT"
]

zones = [
    "ZONE 1", "ZONE 2", "ZONE 3",
    "ZONE 4", "ZONE 5", "ZONE 6", "ZONE 7"
]

start_date = date(2025, 11, 1)
records = []

for _ in range(29000):
    complaint_date = start_date + timedelta(
        days=random.randint(0, 364)
    )

    records.append({
        "complaint_date": complaint_date,
        "category": random.choice(categories),
        "zone": random.choice(zones),
        "complaints": 1
    })

df = pd.DataFrame(records)

output = Path("public_data/demo_complaints.csv")
df.to_csv(output, index=False)

print("Demo dataset created successfully.")
print("Total simulated complaints:", len(df))
print("Saved to:", output)
