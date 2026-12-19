# LogicVeda Data Analytics Internship

## Project Overview
Initial setup for the LogicVeda Data Analytics project.

## Technology Stack
- Python 3.11+
- DuckDB
- Polars
- Pandas
- Pandera
- Streamlit
- Docker

## Environment Setup

Create virtual environment:

    python -m venv .venv

Activate on Windows:

    .venv\Scripts\activate

Install dependencies:

    pip install -r requirements.txt

## Run Pipeline

    python run_pipeline.py

## Docker

Build:

    docker build -t logicveda-pipeline .

Run:

    docker run logicveda-pipeline



## Team Role Allocation

| Role      | Team Member             | Confirmation          |
|-----------|-------------------------|-----------------------|
| Loader    | Self (Ranveer Deshmukh) | Pending clarification |
| Checks    | Self (Ranveer Deshmukh) | Pending clarification |
| Warehouse | Self (Ranveer Deshmukh) | Pending clarification |
| Measures  | Self (Ranveer Deshmukh) | Pending clarification |
| Dashboard | Self (Ranveer Deshmukh) | Pending clarification |
| Report    | Self (Ranveer Deshmukh) | Pending clarification |

**Note:** Currently, Team No. 5 has only one listed member. All six roles are provisionally assigned to the available member. Final role allocation and confirmation are subject to clarification from the LogicVeda coordinator/mentor.




## Week 2 – Task 1: Monthly Data Ingestion

**File:** KJSL_complaints_2025_11.csv

**Technology:** Python, Polars, DuckDB

### Ingestion Results

| Metric | Count |
|---|---:|
| Rows Read | 2,101 |
| Rows Loaded | 2,101 |
| Rows Set Aside | 0 |

### Verification
- Monthly CSV successfully read using Polars.
- Data loaded into DuckDB raw_complaints table.
- pipeline_run_log records the ingestion run.
- Raw table count verified: 2,101.
- Reconciliation passed: 2,101 = 2,101 + 0.

**Note:** Initial raw ingestion is complete. Data-quality validation and rejection handling are pending.
