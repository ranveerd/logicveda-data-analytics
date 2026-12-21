
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="CivicPulse Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("CivicPulse – Complaint Analytics Dashboard")
st.caption("CivicPulse | Complaint Monitoring and Service Analytics")

DATA_PATH = (
    Path(__file__).resolve().parent.parent
    / "public_data"
    / "complaints_aggregate.csv"
)


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    df["complaint_date"] = pd.to_datetime(
        df["complaint_date"]
    ).dt.date
    return df


if not DATA_PATH.exists():
    st.error("Dashboard data file not found.")
    st.stop()

try:
    data = load_data()
except Exception as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.stop()

min_date = data["complaint_date"].min()
max_date = data["complaint_date"].max()

st.sidebar.header("Dashboard Filters")

date_range = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

categories = sorted(data["category"].unique().tolist())
zones = sorted(data["zone"].unique().tolist())

category = st.sidebar.selectbox(
    "Complaint Category",
    ["All"] + categories
)

zone = st.sidebar.selectbox(
    "Area / Zone",
    ["All"] + zones
)

if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.info("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = date_range

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()

filtered = data[
    (data["complaint_date"] >= start_date)
    & (data["complaint_date"] <= end_date)
].copy()

if category != "All":
    filtered = filtered[filtered["category"] == category]

if zone != "All":
    filtered = filtered[filtered["zone"] == zone]

ranked = (
    filtered.groupby("category", as_index=False)["complaints"]
    .sum()
    .sort_values("complaints", ascending=False)
    .reset_index(drop=True)
)

trend = (
    filtered.groupby("complaint_date", as_index=False)["complaints"]
    .sum()
    .sort_values("complaint_date")
)

st.subheader("Complaint Overview")

col1, col2 = st.columns(2)
col1.metric("Total Complaints", f"{int(filtered['complaints'].sum()):,}")
col2.metric("Categories in Results", len(ranked))

st.divider()

st.subheader("Complaint Category Ranking")

if ranked.empty:
    st.info("No complaints found for the selected filters.")
else:
    ranked.insert(0, "Rank", range(1, len(ranked) + 1))
    st.dataframe(ranked, use_container_width=True, hide_index=True)

st.divider()

st.subheader("Daily Complaint Trend")

if trend.empty:
    st.info("No daily trend data available.")
else:
    trend = trend.set_index("complaint_date")
    st.line_chart(trend["complaints"])

st.caption("Source: CivicPulse aggregated complaint warehouse.")
