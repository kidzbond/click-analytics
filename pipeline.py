"""
pipeline.py
Watches clicks.csv for new rows and stores them in a SQLite database.
"""

import csv
import sqlite3
import time
import os

CSV_FILE = "clicks.csv"
DB_FILE = "clicks.db"


def init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS clicks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            user_id TEXT,
            product TEXT,
            page TEXT,
            session_duration_sec INTEGER
        )
    """)
    conn.commit()


def ingest_new_rows(conn, last_line):
    new_last_line = last_line
    rows_inserted = 0

    with open(CSV_FILE, "r") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i < last_line:
                continue
            conn.execute(
                "INSERT INTO clicks (timestamp, user_id, product, page, session_duration_sec) VALUES (?, ?, ?, ?, ?)",
                (row["timestamp"], row["user_id"], row["product"], row["page"], row["session_duration_sec"])
            )
            new_last_line = i + 1
            rows_inserted += 1

    if rows_inserted:
        conn.commit()
        print(f"Inserted {rows_inserted} new row(s) into SQLite.")

    return new_last_line


def main():
    conn = sqlite3.connect(DB_FILE)
    init_db(conn)

    last_line = 0
    print(f"Watching {CSV_FILE} for new clicks... Press Ctrl+C to stop.\n")

    try:
        while True:
            if os.path.exists(CSV_FILE):
                last_line = ingest_new_rows(conn, last_line)
            time.sleep(2)
    except KeyboardInterrupt:
        print("\nPipeline stopped.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
