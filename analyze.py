"""
analyze.py
Reads the SQLite database and prints analysis.
"""

import sqlite3
import pandas as pd

DB_FILE = "clicks.db"


def load_data():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM clicks", conn)
    conn.close()
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


def top_products(df, n=5):
    print(f"\n{'='*40}")
    print(f"TOP {n} MOST CLICKED PRODUCTS")
    print(f"{'='*40}")
    top = df["product"].value_counts().head(n)
    for product, count in top.items():
        bar = "#" * (count // max(1, top.max() // 20))
        print(f"  {product:<15} {count:>4} clicks  {bar}")


def clicks_by_page(df):
    print(f"\n{'='*40}")
    print("CLICKS BY PAGE")
    print(f"{'='*40}")
    by_page = df["page"].value_counts()
    for page, count in by_page.items():
        print(f"  {page:<15} {count:>4} clicks")


def detect_anomalies(df):
    print(f"\n{'='*40}")
    print("ANOMALY DETECTION (click spikes)")
    print(f"{'='*40}")

    df["minute"] = df["timestamp"].dt.floor("min")
    per_minute = df.groupby("minute").size()

    mean = per_minute.mean()
    std = per_minute.std()
    threshold = mean + 2 * std

    anomalies = per_minute[per_minute > threshold]

    if anomalies.empty:
        print("  No anomalies detected.")
    else:
        print(f"  Threshold: {threshold:.1f} clicks/min")
        for ts, count in anomalies.items():
            print(f"  SPIKE at {ts}: {count} clicks")


def main():
    df = load_data()
    print(f"\nTotal clicks loaded: {len(df)}")
    top_products(df)
    clicks_by_page(df)
    detect_anomalies(df)


if __name__ == "__main__":
    main()
