"""
generate_sample_data.py

Creates two messy raw source files to simulate the kind of inputs
the real pipeline ingested: a job costing export and a crew time log.
Intentionally includes the kind of mess real exports have -
inconsistent casing, stray whitespace, mixed date formats, duplicates.
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

random.seed(42)
np.random.seed(42)

CREWS = ["Crew A", "Crew B", "Crew C", "Crew D"]
JOB_TYPES = ["Re-Roof", "Repair", "Inspection", "New Install"]
REGIONS = ["North", "South", "East", "West"]

n_jobs = 60
start_date = datetime(2025, 1, 1)

rows = []
for i in range(1, n_jobs + 1):
    job_id = f"RR-{1000 + i}"
    job_date = start_date + timedelta(days=random.randint(0, 180))
    # mix date formats on purpose, like a real messy export
    date_str = job_date.strftime("%m/%d/%Y") if i % 3 else job_date.strftime("%Y-%m-%d")

    revenue = round(random.uniform(2500, 18000), 2)
    material_cost = round(revenue * random.uniform(0.25, 0.45), 2)
    labor_cost = round(revenue * random.uniform(0.15, 0.30), 2)

    crew = random.choice(CREWS)
    # inconsistent casing/whitespace on purpose
    crew_messy = crew.lower() if i % 4 == 0 else f" {crew} " if i % 5 == 0 else crew

    job_type = random.choice(JOB_TYPES)
    region = random.choice(REGIONS)

    rows.append({
        "JobID": job_id,
        "JobDate": date_str,
        "Crew": crew_messy,
        "JobType": job_type,
        "Region": region,
        "Revenue": revenue,
        "MaterialCost": material_cost,
        "LaborCost": labor_cost,
    })

jobs_df = pd.DataFrame(rows)

# inject a few duplicate rows, like a re-pulled export would have
dupes = jobs_df.sample(4, random_state=1)
jobs_df = pd.concat([jobs_df, dupes], ignore_index=True)

# inject a couple nulls to simulate missing field entries
jobs_df.loc[5, "MaterialCost"] = np.nan
jobs_df.loc[12, "LaborCost"] = np.nan

jobs_df.to_csv("source_job_costing.csv", index=False)

# --- second source: crew hours log, separate system export ---
hours_rows = []
for i in range(1, n_jobs + 1):
    job_id = f"RR-{1000 + i}"
    crew = random.choice(CREWS)
    hours = round(random.uniform(8, 60), 1)
    hours_rows.append({
        "Job_ID": job_id,           # different column naming convention on purpose
        "Crew_Name": crew,
        "HoursLogged": hours,
    })

hours_df = pd.DataFrame(hours_rows)
hours_df.to_csv("source_crew_hours.csv", index=False)

print("Generated source_job_costing.csv and source_crew_hours.csv")
print(f"Job costing rows: {len(jobs_df)} (includes {len(dupes)} intentional duplicates)")
print(f"Crew hours rows: {len(hours_df)}")
