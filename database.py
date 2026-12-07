import csv
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS applications (
    application_id TEXT PRIMARY KEY,
    role TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending', 'open', 'closed')),
    submitted_date TEXT NOT NULL,
    reviewer_role TEXT NOT NULL
);
"""

def connect(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database(db_path, csv_path):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = connect(db_path)
    try:
        conn.executescript(SCHEMA)
        count = conn.execute('SELECT COUNT(*) FROM applications').fetchone()[0]
        if count == 0:
            with open(csv_path, newline='', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                expected = ['application_id', 'role', 'status', 'submitted_date', 'reviewer_role']
                if reader.fieldnames != expected:
                    raise ValueError(f'Unexpected input columns: {reader.fieldnames}')
                rows = [tuple((r[k] or '').strip() for k in expected) for r in reader]
            conn.executemany(
                'INSERT INTO applications (application_id, role, status, submitted_date, reviewer_role) VALUES (?, ?, ?, ?, ?)',
                rows
            )
            conn.commit()
    finally:
        conn.close()

def row_to_dict(row):
    return dict(row)
