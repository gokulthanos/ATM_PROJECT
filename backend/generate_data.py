"""
ATM Cash Demand Forecasting — Synthetic Data Generator
Generates realistic historical ATM withdrawal data for 10 ATMs over 2 years.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

# ── Seed for reproducibility ──────────────────────────────────────────────────
np.random.seed(42)

ATM_CONFIGS = [
    {"atm_id": "ATM-001", "location": "City Centre Branch",     "type": "Urban",    "base_demand": 380000},
    {"atm_id": "ATM-002", "location": "Airport Terminal 2",     "type": "Urban",    "base_demand": 510000},
    {"atm_id": "ATM-003", "location": "Suburb North Plaza",     "type": "Suburban", "base_demand": 220000},
    {"atm_id": "ATM-004", "location": "Suburb East Mall",       "type": "Suburban", "base_demand": 195000},
    {"atm_id": "ATM-005", "location": "Downtown Office Hub",    "type": "Urban",    "base_demand": 430000},
    {"atm_id": "ATM-006", "location": "Westside Retail Park",   "type": "Suburban", "base_demand": 260000},
    {"atm_id": "ATM-007", "location": "University Campus",      "type": "Urban",    "base_demand": 315000},
    {"atm_id": "ATM-008", "location": "Hospital Complex",       "type": "Urban",    "base_demand": 290000},
    {"atm_id": "ATM-009", "location": "Rural Market Town",      "type": "Rural",    "base_demand": 140000},
    {"atm_id": "ATM-010", "location": "Industrial Estate",      "type": "Suburban", "base_demand": 175000},
]

# Public / bank holidays (India-inspired generic calendar)
HOLIDAYS = {
    datetime(2023, 1, 26), datetime(2023, 3, 8), datetime(2023, 4, 7),
    datetime(2023, 4, 14), datetime(2023, 8, 15), datetime(2023, 10, 2),
    datetime(2023, 10, 24), datetime(2023, 11, 14), datetime(2023, 12, 25),
    datetime(2024, 1, 1),  datetime(2024, 1, 26), datetime(2024, 3, 25),
    datetime(2024, 4, 14), datetime(2024, 8, 15), datetime(2024, 10, 2),
    datetime(2024, 11, 1), datetime(2024, 12, 25),
}

# Salary credit dates — spikes on 1st and 30th/31st of each month
SALARY_DAYS = {1, 28, 29, 30, 31}


def day_of_week_multiplier(dow: int) -> float:
    """Weekend spikes, Monday dip."""
    return {0: 0.88, 1: 0.92, 2: 0.95, 3: 1.0, 4: 1.12, 5: 1.35, 6: 1.25}[dow]


def generate_demand(date: datetime, cfg: dict) -> float:
    base = cfg["base_demand"]

    # Day-of-week pattern
    mult = day_of_week_multiplier(date.weekday())

    # Monthly seasonality: end-of-month payroll spike
    if date.day in SALARY_DAYS:
        mult *= 1.40

    # Holiday effect — high demand the day before, lower on the day
    if date in HOLIDAYS:
        mult *= 0.72
    elif (date + timedelta(days=1)) in HOLIDAYS:
        mult *= 1.55

    # Annual seasonality: festival months (Oct & Dec)
    if date.month in (10, 11, 12):
        mult *= 1.15
    elif date.month in (1, 2):
        mult *= 0.90

    # Random noise
    noise = np.random.normal(1.0, 0.08)

    demand = base * mult * noise
    # Clip to realistic bounds
    return max(10_000, round(demand, -3))


def main():
    start = datetime(2023, 1, 1)
    end   = datetime(2024, 12, 31)
    date_range = [start + timedelta(days=i) for i in range((end - start).days + 1)]

    rows = []
    for cfg in ATM_CONFIGS:
        for date in date_range:
            demand = generate_demand(date, cfg)
            rows.append({
                "date":          date.strftime("%Y-%m-%d"),
                "atm_id":        cfg["atm_id"],
                "location":      cfg["location"],
                "atm_type":      cfg["type"],
                "day_of_week":   date.weekday(),
                "month":         date.month,
                "day_of_month":  date.day,
                "is_weekend":    int(date.weekday() >= 5),
                "is_holiday":    int(date in HOLIDAYS),
                "is_salary_day": int(date.day in SALARY_DAYS),
                "cash_demand":   demand,
            })

    df = pd.DataFrame(rows)
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/atm_historical.csv", index=False)
    print(f"[OK] Generated {len(df):,} rows -> data/atm_historical.csv")
    return df


if __name__ == "__main__":
    main()
