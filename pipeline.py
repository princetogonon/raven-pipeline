"""
pipeline.py

Job Costing & Crew Performance Pipeline
----------------------------------------
Simulates the weekly reporting pipeline built for a roofing company's
operations team. Originally this fed Azure SQL -> Power BI; here it
loads into a local SQLite file so the same logic can be demoed without
cloud credentials.

Flow:
  1. EXTRACT  - pull raw exports from two source systems (job costing + crew hours)
  2. CLEAN    - standardize formatting, drop duplicates, handle missing values
  3. TRANSFORM- merge sources, calculate margin and labor efficiency KPIs
  4. LOAD     - write the clean, model-ready table to SQLite (stand-in for Azure SQL)

This clean output table is what Power BI then connects to directly.
"""

import pandas as pd
import sqlite3
from pathlib import Path

SOURCE_JOBS = "source_job_costing.csv"
SOURCE_HOURS = "source_crew_hours.csv"
DB_PATH = "raven_pipeline.db"
OUTPUT_TABLE = "job_performance"
OUTPUT_CSV = "job_performance_clean.csv"


def extract():
    """Pull raw exports from both source systems."""
    jobs = pd.read_csv(SOURCE_JOBS)
    hours = pd.read_csv(SOURCE_HOURS)
    print(f"[EXTRACT] Loaded {len(jobs)} job costing rows, {len(hours)} crew hour rows")
    return jobs, hours


def clean(jobs: pd.DataFrame, hours: pd.DataFrame):
    """Standardize formatting and fix data quality issues from raw exports."""

    # Drop exact duplicate rows from re-pulled exports
    before = len(jobs)
    jobs = jobs.drop_duplicates(subset="JobID")
    print(f"[CLEAN] Dropped {before - len(jobs)} duplicate job rows")

    # Normalize crew name casing/whitespace
    jobs["Crew"] = jobs["Crew"].str.strip().str.title()

    # Normalize mixed date formats (MM/DD/YYYY and YYYY-MM-DD both present)
    jobs["JobDate"] = pd.to_datetime(jobs["JobDate"], format="mixed")

    # Fill missing cost fields with 0 rather than dropping the job entirely -
    # a missing cost still needs to show up in revenue reporting
    jobs["MaterialCost"] = jobs["MaterialCost"].fillna(0)
    jobs["LaborCost"] = jobs["LaborCost"].fillna(0)

    # Standardize the second source's column names to match the first
    hours = hours.rename(columns={"Job_ID": "JobID", "Crew_Name": "Crew"})
    hours["Crew"] = hours["Crew"].str.strip().str.title()

    print("[CLEAN] Standardized crew names, parsed mixed date formats, filled missing costs")
    return jobs, hours


def transform(jobs: pd.DataFrame, hours: pd.DataFrame):
    """Merge sources and calculate the KPIs leadership actually cares about."""

    merged = jobs.merge(hours[["JobID", "HoursLogged"]], on="JobID", how="left")

    merged["TotalCost"] = merged["MaterialCost"] + merged["LaborCost"]
    merged["GrossMargin"] = merged["Revenue"] - merged["TotalCost"]
    merged["MarginPct"] = (merged["GrossMargin"] / merged["Revenue"]).round(4)
    merged["RevenuePerHour"] = (merged["Revenue"] / merged["HoursLogged"]).round(2)

    # Flag jobs running below a healthy margin threshold - this is the kind
    # of flag that let leadership catch cost overruns early instead of after invoicing
    merged["MarginFlag"] = merged["MarginPct"].apply(
        lambda x: "Below Target" if x < 0.35 else "On Target"
    )

    print(f"[TRANSFORM] Merged sources, calculated margin & efficiency KPIs for {len(merged)} jobs")
    return merged


def load(df: pd.DataFrame):
    """Write the clean, model-ready table to SQLite and CSV."""
    conn = sqlite3.connect(DB_PATH)
    df.to_sql(OUTPUT_TABLE, conn, if_exists="replace", index=False)
    conn.close()

    df.to_csv(OUTPUT_CSV, index=False)
    print(f"[LOAD] Wrote {len(df)} rows to {DB_PATH} (table: {OUTPUT_TABLE}) and {OUTPUT_CSV}")


def run_summary(df: pd.DataFrame):
    """Quick console summary - the kind of thing you'd sanity check before publishing to Power BI."""
    print("\n--- Summary ---")
    print(f"Total jobs: {len(df)}")
    print(f"Total revenue: ${df['Revenue'].sum():,.2f}")
    print(f"Average margin: {df['MarginPct'].mean():.1%}")
    print(f"Jobs below target margin: {(df['MarginFlag'] == 'Below Target').sum()}")
    print(df.groupby("Crew")["RevenuePerHour"].mean().round(2).to_string())


if __name__ == "__main__":
    jobs_raw, hours_raw = extract()
    jobs_clean, hours_clean = clean(jobs_raw, hours_raw)
    final = transform(jobs_clean, hours_clean)
    load(final)
    run_summary(final)
