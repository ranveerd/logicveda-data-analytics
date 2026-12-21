# CivicPulse – Complaint Monitoring and Service Analytics

## Project Overview

CivicPulse is a data analytics project developed as part of the LogicVeda Data Analytics Internship.

The project processes complaint records for Kshipra Jal Seva Limited (KJSL) through a Python-based data pipeline, validates incoming records, builds an analytical warehouse using DuckDB and SQL, calculates service metrics, and provides an interactive Streamlit dashboard.

## Key Features

- Monthly complaint data ingestion and validation.
- Data-quality checks and reconciliation.
- DuckDB analytical warehouse with fact and dimension tables.
- SQL-based complaint and incident modelling.
- Complaint volume and service-performance measures.
- Data-quality and timestamp-completeness analysis.
- Interactive dashboard with date, category and zone filters.
- Automated unit tests using Python unittest.
- Docker configuration for dashboard deployment.

## Technology Stack

- Python 3.11
- Pandas
- DuckDB
- SQL
- Streamlit
- Docker
- Python unittest
- Git and GitHub Actions

## Project Structure

```text
logicveda-data-analytics/
├── .github/
│   └── workflows/
│       └── ci.yml
├── dashboard/
│   └── app.py
├── docs/
├── metrics/
├── pipeline/
├── public_data/
├── report/
│   └── charts/
├── sql/
├── tests/
├── Dockerfile
├── measures.py
├── requirements.txt
└── run_pipeline.py
```

## Environment Setup

Create a virtual environment:

```bash
python -m venv .venv
```

Activate on Windows:

```cmd
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Pipeline

Place the authorized input files in the expected local dataset directory.

Run:

```bash
python run_pipeline.py
```

The pipeline performs ingestion, validation, reconciliation and warehouse construction.

**Note:** KJSL source datasets and database files are not included in this repository. Pipeline execution requires authorized local input data.

## Running the Dashboard

The Streamlit dashboard requires the authorized aggregate dataset at:

```text
public_data/complaints_aggregate.csv
```

Run locally:

```bash
streamlit run dashboard/app.py
```

The dashboard provides interactive date, complaint-category and zone filters, a ranked complaint table and a daily complaint trend.

## Running Tests

Run the independent unit tests:

```bash
python -m unittest tests.test_measures -v
```

GitHub Actions automatically executes these tests on pushes and pull requests.

Additional integration tests require the authorized local KJSL datasets.

## Data Privacy

Raw complaint records and database files are excluded from version control.

Personal fields are restricted to the raw data layer and excluded from analytical outputs. Client-derived aggregate data is subject to applicable publication authorization.

## Project Documentation

Technical documentation, data-quality reviews, analytical findings and privacy verification notes are available in the `docs/` and `report/` directories.

## Author

**Ranveer Deshmukh**

LogicVeda Data Analytics Internship

Project: CivicPulse – Complaint Monitoring and Service Analytics
