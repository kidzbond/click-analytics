"""
simulate_clicks.py
Generates fake user click events and writes them to clicks.csv in real time.
"""

import csv
import random
import time
import os
from datetime import datetime

PRODUCTS = [
    "Laptop", "Smartphone", "Headphones", "Keyboard", "Monitor",
    "Mouse", "Tablet", "Webcam", "Speaker", "Charger"
]

PAGES = ["home", "product", "cart", "checkout", "search"]

CSV_FILE = "clicks.csv"


def generate_click():
    return {
        "timestamp": datetime.now().isoformat(),
        "user_id": f"user_{random.randint(1, 50)}",
        "product": random.choices(
            PRODUCTS,
            weights=[30, 25, 15, 10, 8, 5, 3, 2, 1, 1],
            k=1
        )[0],
        "page": random.choice(PAGES),
        "session_duration_sec": random.randint(5, 300),
    }


def main():
    file_exists = os.path.exists(CSV_FILE)

    with open(CSV_FILE, "a", newline="") as f:
        fieldnames = ["timestamp", "user_id", "product", "page", "session_duration_sec"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        print("Simulating click events... Press Ctrl+C to stop.\n")
        try:
            while True:
                click = generate_click()
                writer.writerow(click)
                f.flush()
                print(f"[{click['timestamp']}] {click['user_id']} clicked {click['product']} on {click['page']}")
                time.sleep(random.uniform(0.3, 1.2))
        except KeyboardInterrupt:
            print("\nSimulation stopped.")


if __name__ == "__main__":
    main()
