"""
ATM Cash Demand Forecasting — FastAPI Backend
Serves historical data and 7-day forecasts via REST API.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime, timedelta
from typing import Optional

# ── App Setup ────────────────────────────────────────────────────────────────
app = FastAPI(
    title="ATM Cash Demand Forecasting API",
    description="ML-powered API to forecast ATM cash demand",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Globals ───────────────────────────────────────────────────────────────────
DATA_PATH  = "data/atm_historical.csv"
MODEL_DIR  = "models"
FEATURES   = ["day_of_week", "month", "day_of_month", "is_weekend", "is_holiday", "is_salary_day"]

HOLIDAYS = {
    "2023-01-26", "2023-03-08", "2023-04-07", "2023-04-14", "2023-08-15",
    "2023-10-02", "2023-10-24", "2023-11-14", "2023-12-25",
    "2024-01-01", "2024-01-26", "2024-03-25", "2024-04-14", "2024-08-15",
    "2024-10-02", "2024-11-01", "2024-12-25",
}
SALARY_DAYS = {1, 28, 29, 30, 31}

df_hist: Optional[pd.DataFrame] = None
models: dict = {}


@app.on_event("startup")
def load_resources():
    global df_hist, models
    if not os.path.exists(DATA_PATH):
        raise RuntimeError("Historical data not found. Run generate_data.py first.")
    df_hist = pd.read_csv(DATA_PATH)

    for fname in os.listdir(MODEL_DIR):
        if fname.endswith(".joblib"):
            atm_id = fname.replace(".joblib", "")
            models[atm_id] = joblib.load(os.path.join(MODEL_DIR, fname))
    print(f"[OK] Loaded {len(models)} ATM models.")


# ── Helpers ───────────────────────────────────────────────────────────────────
def build_features(date: datetime) -> dict:
    date_str = date.strftime("%Y-%m-%d")
    return {
        "day_of_week":   date.weekday(),
        "month":         date.month,
        "day_of_month":  date.day,
        "is_weekend":    int(date.weekday() >= 5),
        "is_holiday":    int(date_str in HOLIDAYS),
        "is_salary_day": int(date.day in SALARY_DAYS),
    }


# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {"message": "ATM Cash Demand Forecasting API is running!"}


@app.get("/atms")
def get_atms():
    """Return list of all ATMs with metadata."""
    atms = (
        df_hist[["atm_id", "location", "atm_type"]]
        .drop_duplicates()
        .sort_values("atm_id")
        .to_dict(orient="records")
    )
    return {"atms": atms}


@app.get("/history/{atm_id}")
def get_history(atm_id: str, days: int = 90):
    """Return last N days of historical cash demand for a given ATM."""
    df = df_hist[df_hist["atm_id"] == atm_id].copy()
    if df.empty:
        raise HTTPException(status_code=404, detail=f"ATM {atm_id} not found")
    df = df.sort_values("date").tail(days)
    return {
        "atm_id": atm_id,
        "history": df[["date", "cash_demand"]].to_dict(orient="records"),
    }


@app.get("/forecast/{atm_id}")
def get_forecast(atm_id: str, days: int = 7):
    """Return N-day ahead cash demand forecast for a given ATM."""
    if atm_id not in models:
        raise HTTPException(status_code=404, detail=f"Model for ATM {atm_id} not found")

    model = models[atm_id]
    last_date_str = df_hist[df_hist["atm_id"] == atm_id]["date"].max()
    last_date = datetime.strptime(last_date_str, "%Y-%m-%d")

    forecast = []
    for i in range(1, days + 1):
        future_date = last_date + timedelta(days=i)
        feats = build_features(future_date)
        X = pd.DataFrame([feats])[FEATURES]
        pred = float(model.predict(X)[0])
        forecast.append({
            "date":     future_date.strftime("%Y-%m-%d"),
            "forecast": round(max(10_000, pred), -3),
        })

    return {"atm_id": atm_id, "forecast": forecast}


@app.get("/summary")
def get_summary():
    """Return aggregate KPIs across all ATMs."""
    latest_30 = df_hist.copy()
    latest_30["date"] = pd.to_datetime(latest_30["date"])
    cutoff = latest_30["date"].max() - timedelta(days=30)
    recent = latest_30[latest_30["date"] >= cutoff]

    total_demand   = int(recent["cash_demand"].sum())
    avg_daily      = int(recent.groupby("date")["cash_demand"].sum().mean())
    peak_day_row   = recent.groupby("date")["cash_demand"].sum().idxmax()
    peak_demand    = int(recent.groupby("date")["cash_demand"].sum().max())
    active_atms    = recent["atm_id"].nunique()

    # 7-day forecast totals for all ATMs
    total_forecast = 0
    for atm_id, model in models.items():
        last_date_str = df_hist[df_hist["atm_id"] == atm_id]["date"].max()
        last_date = datetime.strptime(last_date_str, "%Y-%m-%d")
        for i in range(1, 8):
            fd = last_date + timedelta(days=i)
            feats = build_features(fd)
            X = pd.DataFrame([feats])[FEATURES]
            total_forecast += float(model.predict(X)[0])

    return {
        "total_demand_last_30d": total_demand,
        "avg_daily_demand":      avg_daily,
        "peak_day":              str(peak_day_row.date()),
        "peak_demand":           peak_demand,
        "active_atms":           active_atms,
        "total_7d_forecast":     round(total_forecast, -3),
    }


@app.get("/all_forecasts")
def get_all_forecasts(days: int = 7):
    """Return forecasts for ALL ATMs for the next N days."""
    results = []
    for atm_id in sorted(models.keys()):
        model = models[atm_id]
        last_date_str = df_hist[df_hist["atm_id"] == atm_id]["date"].max()
        last_date = datetime.strptime(last_date_str, "%Y-%m-%d")
        total = 0
        for i in range(1, days + 1):
            fd = last_date + timedelta(days=i)
            feats = build_features(fd)
            X = pd.DataFrame([feats])[FEATURES]
            total += float(model.predict(X)[0])
        meta = df_hist[df_hist["atm_id"] == atm_id][["location", "atm_type"]].iloc[0]
        results.append({
            "atm_id":   atm_id,
            "location": meta["location"],
            "type":     meta["atm_type"],
            "total_forecast": round(total, -3),
        })
    return {"forecasts": results}
