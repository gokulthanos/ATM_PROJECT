"""
ATM Cash Demand Forecasting — Model Training
Trains a GradientBoostingRegressor per ATM and saves models to disk.
"""

import pandas as pd
import numpy as np
import joblib
import os
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_percentage_error, r2_score
from generate_data import main as generate_data

# ── Config ────────────────────────────────────────────────────────────────────
FEATURES = [
    "day_of_week", "month", "day_of_month",
    "is_weekend", "is_holiday", "is_salary_day",
]
TARGET = "cash_demand"
MODEL_DIR = "models"

os.makedirs(MODEL_DIR, exist_ok=True)


def train_for_atm(atm_id: str, df_atm: pd.DataFrame):
    X = df_atm[FEATURES]
    y = df_atm[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, shuffle=False
    )

    model = GradientBoostingRegressor(
        n_estimators=300,
        learning_rate=0.08,
        max_depth=5,
        subsample=0.85,
        min_samples_leaf=4,
        random_state=42,
    )
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mape  = mean_absolute_percentage_error(y_test, preds) * 100
    r2    = r2_score(y_test, preds)
    print(f"  {atm_id}  ->  MAPE: {mape:.2f}%   R2: {r2:.4f}")

    return model, mape, r2


def main():
    # Generate / load data
    if not os.path.exists("data/atm_historical.csv"):
        print("[INFO] Generating synthetic data...")
        generate_data()

    df = pd.read_csv("data/atm_historical.csv")
    print(f"\n[INFO] Training models for {df['atm_id'].nunique()} ATMs...\n")

    results = []
    for atm_id in sorted(df["atm_id"].unique()):
        df_atm = df[df["atm_id"] == atm_id].copy()
        model, mape, r2 = train_for_atm(atm_id, df_atm)
        path = os.path.join(MODEL_DIR, f"{atm_id}.joblib")
        joblib.dump(model, path)
        results.append({"atm_id": atm_id, "mape": mape, "r2": r2})

    summary = pd.DataFrame(results)
    print("\n-- Summary ------------------------------------------")
    print(summary.to_string(index=False))
    print(f"\n[OK] Models saved to ./{MODEL_DIR}/")


if __name__ == "__main__":
    main()
