"""
model.py
Demand forecasting with Linear Regression.
"""

import sqlite3
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

DB_FILE = "clicks.db"


def load_time_series():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT timestamp FROM clicks", conn)
    conn.close()

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["minute"] = df["timestamp"].dt.floor("min")

    ts = df.groupby("minute").size().reset_index(name="clicks")
    ts = ts.sort_values("minute").reset_index(drop=True)
    ts["t"] = np.arange(len(ts))
    return ts


def train_and_predict(ts, forecast_steps=5):
    if len(ts) < 3:
        print("Not enough data. Run simulate_clicks.py for at least 3 minutes first.")
        return

    X = ts[["t"]]
    y = ts["clicks"]

    model = LinearRegression()
    model.fit(X, y)

    mae = mean_absolute_error(y, model.predict(X))

    print(f"\n{'='*40}")
    print("DEMAND FORECASTING MODEL")
    print(f"{'='*40}")
    print(f"  Training samples : {len(ts)} minutes")
    print(f"  MAE              : {mae:.2f} clicks/min")

    last_t = ts["t"].max()
    future_t = np.arange(last_t + 1, last_t + 1 + forecast_steps).reshape(-1, 1)
    future_clicks = model.predict(future_t)
    last_time = ts["minute"].max()

    print(f"\n  Forecast for next {forecast_steps} minutes:")
    for i, clicks in enumerate(future_clicks):
        future_time = last_time + pd.Timedelta(minutes=i + 1)
        print(f"    {future_time.strftime('%H:%M')}  ->  {max(0, round(clicks))} clicks predicted")

    print(f"\n  Trend: {'INCREASING' if model.coef_[0] > 0 else 'DECREASING'} ({model.coef_[0]:+.2f} clicks/min)")


def main():
    ts = load_time_series()
    train_and_predict(ts)


if __name__ == "__main__":
    main()
