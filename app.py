
from pathlib import Path
import duckdb
import pandas as pd
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="CivicPulse Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("CivicPulse – Complaint Analytics Dashboard")
st.caption("KJSL | Complaint Monitoring and Service Analytics")

# Database connection
PROJECT_ROOT = Path(__file__).resolve().parent
DB_PATH = PROJECT_ROOT / "data" / "civicpulse.duckdb"


@st.cache_data
def load_filter_data():
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        dates = con.execute("""
            SELECT
                MIN(DATE(registration_datetime)),
                MAX(DATE(registration_datetime))
            FROM fact_complaints
        """).fetchone()
        categories = con.execute("""
            SELECT DISTINCT
                COALESCE(ct.COMP_TYPE, 'Unmapped') AS category
            FROM fact_complaints f
            LEFT JOIN dim_complaint_type ct
                ON f.complaint_type_id = ct.complaint_type_id
            ORDER BY category
        """).fetchdf()["category"].tolist()

        zones = con.execute("""
            SELECT DISTINCT
                COALESCE(z.ZONE, 'Unallocated') AS zone
            FROM fact_complaints f
            LEFT JOIN dim_zone z
                ON f.zone_id = z.zone_id
            ORDER BY zone
        """).fetchdf()["zone"].tolist()

    return dates, categories, zones


@st.cache_data
def load_dashboard_data(start_date, end_date, category, zone):
    conditions = [
        "DATE(f.registration_datetime) BETWEEN ? AND ?"
    ]
    params = [start_date, end_date]

    if category != "All":
        conditions.append("COALESCE(ct.COMP_TYPE, 'Unmapped') = ?")
        params.append(category)

    if zone != "All":
        conditions.append("COALESCE(z.ZONE, 'Unallocated') = ?")
        params.append(zone)

    where_clause = " AND ".join(conditions)

    with duckdb.connect(str(DB_PATH), read_only=True) as con:

        # Ranked complaint categories
        ranked = con.execute(f"""
            SELECT
                COALESCE(ct.COMP_TYPE, 'Unmapped') AS category,
                COUNT(*) AS complaint_count
            FROM fact_complaints f
            LEFT JOIN dim_complaint_type ct
                ON f.complaint_type_id = ct.complaint_type_id
            LEFT JOIN dim_zone z
                ON f.zone_id = z.zone_id
            WHERE {where_clause}
            GROUP BY 1
            ORDER BY complaint_count DESC
        """, params).fetchdf()

        # Daily complaint trend
        trend = con.execute(f"""
            SELECT
                DATE(f.registration_datetime) AS complaint_date,
                COUNT(*) AS complaints
            FROM fact_complaints f
            LEFT JOIN dim_complaint_type ct
                ON f.complaint_type_id = ct.complaint_type_id
            LEFT JOIN dim_zone z
                ON f.zone_id = z.zone_id
            WHERE {where_clause}
            GROUP BY 1
            ORDER BY 1
        """, params).fetchdf()

        # Total complaints
        total = con.execute(f"""
            SELECT COUNT(*)
            FROM fact_complaints f
            LEFT JOIN dim_complaint_type ct
                ON f.complaint_type_id = ct.complaint_type_id
            LEFT JOIN dim_zone z
                ON f.zone_id = z.zone_id
            WHERE {where_clause}
        """, params).fetchone()[0]

    return ranked, trend, total


# Check database
if not DB_PATH.exists():
    st.error("DuckDB database not found. Run the data pipeline first.")
    st.stop()

try:
    (min_date, max_date), categories, zones = load_filter_data()
except Exception as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.stop()

if min_date is None:
    st.warning("No complaint records are available.")
    st.stop()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

date_range = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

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

# Load filtered data
try:
    ranked, trend, total = load_dashboard_data(
        start_date, end_date, category, zone
    )
except Exception as error:
    st.error(f"Dashboard query failed: {error}")
    st.stop()

# Key metric
st.subheader("Complaint Overview")

col1, col2 = st.columns(2)

col1.metric("Total Complaints", f"{total:,}")
col2.metric("Categories in Results", len(ranked))

st.divider()

# Ranked table
st.subheader("Complaint Category Ranking")

if ranked.empty:
    st.info("No complaints found for the selected filters.")
else:
    ranked.insert(0, "Rank", range(1, len(ranked) + 1))
    st.dataframe(ranked, use_container_width=True, hide_index=True)

st.divider()

# Daily trend
st.subheader("Daily Complaint Trend")

if trend.empty:
    st.info("No daily trend data available.")
else:
    trend = trend.set_index("complaint_date")
    st.line_chart(trend["complaints"])

st.caption(
    "Source: CivicPulse DuckDB warehouse. "
    "Resolution-time and service-target metrics are pending "
    "business-rule confirmation."
)
