
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_DIR = Path("report/chart_data")
CHART_DIR = Path("report/charts")
CHART_DIR.mkdir(parents=True, exist_ok=True)

# Chart 1: Monthly leakage complaint trend
df = pd.read_csv(DATA_DIR / "monthly_leakage.csv")
df["month"] = pd.to_datetime(df["month"])

plt.figure(figsize=(10, 5))
plt.plot(df["month"], df["complaints"], marker="o")
plt.title("Monthly Leakage Complaints")
plt.xlabel("Month")
plt.ylabel("Registered complaints")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig(CHART_DIR / "monthly_leakage.png", dpi=150)
plt.close()

# Chart 2: Zone-wise leakage complaint volume
df = pd.read_csv(DATA_DIR / "zone_leakage.csv")
df = df.sort_values("complaints", ascending=True)

plt.figure(figsize=(10, 7))
plt.barh(df["ZONE"], df["complaints"])
plt.title("Leakage Complaints by Zone")
plt.xlabel("Registered complaints")
plt.ylabel("Zone")
plt.tight_layout()
plt.savefig(CHART_DIR / "zone_leakage.png", dpi=150)
plt.close()

# Chart 3: Monthly missing resolution timestamps
df = pd.read_csv(DATA_DIR / "monthly_missing_timestamps.csv")
df["month"] = pd.to_datetime(df["month"])

plt.figure(figsize=(10, 5))
plt.plot(df["month"], df["missing_percentage"], marker="o")
plt.title("Monthly Missing Resolution Timestamps")
plt.xlabel("Month")
plt.ylabel("Missing timestamps (%)")
plt.xticks(rotation=45)
plt.ylim(0, 105)
plt.grid(True)
plt.tight_layout()
plt.savefig(CHART_DIR / "monthly_missing_timestamps.png", dpi=150)
plt.close()

print("All three charts generated successfully.")
print("Output folder:", CHART_DIR)
