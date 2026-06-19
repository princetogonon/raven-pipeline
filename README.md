# Job Costing & Crew Performance Pipeline

A Python ETL pipeline that automates a weekly reporting workflow originally built for a roofing company's operations team — replacing a manual process of pulling job data from multiple sources and rebuilding the same Excel report every week.

## What it does

1. **Extract** — pulls raw exports from two separate source systems (job costing, crew hours)
2. **Clean** — standardizes inconsistent formatting, removes duplicate rows from re-pulled exports, handles missing values, parses mixed date formats
3. **Transform** — merges sources and calculates business KPIs: gross margin, margin %, revenue per labor hour, and a below-target margin flag for early cost overrun detection
4. **Load** — writes the model-ready table to a SQL database (SQLite here; Azure SQL in production) and a clean CSV for direct Power BI consumption

## Why it matters

The original manual process took a few hours every week and produced a stale, static report. This pipeline runs in seconds and feeds a live Power BI dashboard, so leadership checks real numbers every morning instead of week-old spreadsheets — and catches margin problems on active jobs instead of after invoicing.

## Stack

- **Python** (pandas) — extraction, cleaning, transformation
- **SQLite** — stand-in for the Azure SQL backend used in production
- **Power BI** — DAX measures and dashboard built on top of the clean output table

## Files

| File | Purpose |
|---|---|
| `generate_sample_data.py` | Generates realistic messy sample source data (for demo purposes) |
| `pipeline.py` | Main ETL pipeline — extract, clean, transform, load |
| `source_job_costing.csv` | Raw job costing export (sample) |
| `source_crew_hours.csv` | Raw crew hours export (sample) |
| `job_performance_clean.csv` | Clean output — what Power BI connects to |

## Run it

```bash
python generate_sample_data.py
python pipeline.py
```

## Note on data

Source data in this repo is synthetically generated to demonstrate the pipeline logic without exposing real client data. The structure and transformation logic mirror the production version.
