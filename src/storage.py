import csv
import os
import sqlite3
from datetime import datetime


OUTPUT_DIR = "output"
DB_PATH = os.path.join(OUTPUT_DIR, "tickets.db")

ANALYZED_COLUMNS = ["ticket_id", "message", "category", "priority", "sentiment",
                    "product", "suggested_reply", "processed_at"]
SKIPPED_COLUMNS = ["ticket_id", "message", "reason"]
ERROR_COLUMNS = ["ticket_id", "message", "error"]


def save_to_csv(filename, columns, rows):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    return path


def save_to_database(analyzed, skipped, errors):
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Start fresh each run (simple and predictable for a proof of concept)
    cursor.execute("DROP TABLE IF EXISTS analyzed_tickets")
    cursor.execute("DROP TABLE IF EXISTS skipped_messages")
    cursor.execute("DROP TABLE IF EXISTS processing_errors")

    cursor.execute("""
        CREATE TABLE analyzed_tickets (
            ticket_id TEXT PRIMARY KEY,
            message TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            sentiment TEXT NOT NULL,
            product TEXT NOT NULL,
            suggested_reply TEXT NOT NULL,
            processed_at TEXT NOT NULL
        )""")
    cursor.execute("""
        CREATE TABLE skipped_messages (
            ticket_id TEXT PRIMARY KEY,
            message TEXT,
            reason TEXT NOT NULL
        )""")
    cursor.execute("""
        CREATE TABLE processing_errors (
            ticket_id TEXT PRIMARY KEY,
            message TEXT,
            error TEXT NOT NULL
        )""")

    cursor.executemany(
        "INSERT INTO analyzed_tickets VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [[row[col] for col in ANALYZED_COLUMNS] for row in analyzed],
    )
    cursor.executemany(
        "INSERT INTO skipped_messages VALUES (?, ?, ?)",
        [[row[col] for col in SKIPPED_COLUMNS] for row in skipped],
    )
    cursor.executemany(
        "INSERT INTO processing_errors VALUES (?, ?, ?)",
        [[row[col] for col in ERROR_COLUMNS] for row in errors],
    )

    connection.commit()
    connection.close()


def save_results(analyzed, skipped, errors):
    """Save everything to SQLite and CSV files. Returns the list of files written."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    timestamp = datetime.now().isoformat(timespec="seconds")
    analyzed = [dict(row, processed_at=timestamp) for row in analyzed]

    save_to_database(analyzed, skipped, errors)

    return [
        DB_PATH,
        save_to_csv("analyzed_tickets.csv", ANALYZED_COLUMNS, analyzed),
        save_to_csv("skipped_messages.csv", SKIPPED_COLUMNS, skipped),
        save_to_csv("processing_errors.csv", ERROR_COLUMNS, errors),
    ]

