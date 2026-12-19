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