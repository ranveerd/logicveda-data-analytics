[![LogicVeda Technologies: Data Science & Analytics intern](https://api.logicveda.in/api/profile/public/ranveer-sachin-deshmukh-757c3/badge.svg)](https://logicveda.in/p/ranveer-sachin-deshmukh-757c3)

# CivicPulse – Complaint Monitoring and Service Analytics

## Project Overview

CivicPulse is a data analytics project developed as part of the LogicVeda Data Analytics Internship.

It demonstrates an end-to-end complaint analytics workflow using Python, SQL and DuckDB. The project includes data ingestion, validation, warehouse construction, analytical measures and an interactive Streamlit dashboard.

## Key Features

- Monthly CSV ingestion and validation.
- Data-quality checks and reconciliation.
- DuckDB analytical warehouse with fact and dimension tables.
- SQL-based complaint and incident modelling.
- Complaint volume and service-performance measures.
- Interactive dashboard with date, category and zone filters.
- Automated unit tests using Python unittest.
- GitHub Actions continuous integration.
- Docker configuration for deployment.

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
civicpulse/
├── .github/
│   └── workflows/
│       └── ci.yml
├── dashboard/
│   └── app.py
├── pipeline/
├── report/
│   └── create_charts.py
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

The pipeline requires authorized input CSV files in the expected local dataset directory.

Run:

```bash
python run_pipeline.py
```

The pipeline performs ingestion, validation, reconciliation and warehouse construction.

Input datasets and generated database files are not included in this public repository. Pipeline execution requires authorized local input data.

## Running the Dashboard

The dashboard requires an authorized aggregate CSV file at:

```text
public_data/complaints_aggregate.csv
```

This data file is intentionally excluded from the public repository.

Run locally after supplying the required file:

```bash
streamlit run dashboard/app.py
```

The dashboard provides interactive date, complaint-category and zone filters, a ranked complaint table and a daily trend chart.

## Running Tests

Run the independent unit tests:

```bash
python -m unittest tests.test_measures -v
```

GitHub Actions automatically executes these tests on pushes and pull requests.

Some integration checks require authorized local input datasets.

## Data Privacy

Raw records, database files and client-derived analytical datasets are excluded from this public repository.

Any local data processing or publication must follow the applicable data-access and confidentiality requirements.

## Author

**Ranveer Deshmukh**

LogicVeda Data Analytics Internship

Project: CivicPulse – Complaint Monitoring and Service Analytics
