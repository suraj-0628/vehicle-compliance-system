
import sqlite3

DB_NAME = "vehicles.db"

def initialize_database():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vehicles (
        plate TEXT PRIMARY KEY,
        violations INTEGER DEFAULT 0,
        license_status TEXT DEFAULT 'ACTIVE'
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS violations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate TEXT,
        type TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


def add_violation(plate, violation_type):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO violations (plate, type)
    VALUES (?, ?)
    """, (plate, violation_type))

    cursor.execute("""
    INSERT INTO vehicles (plate, violations)
    VALUES (?, 1)
    ON CONFLICT(plate)
    DO UPDATE SET violations = violations + 1
    """, (plate,))

    conn.commit()
    conn.close()


def get_vehicle(plate):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM vehicles WHERE plate=?", (plate,))
    data = cursor.fetchone()

    conn.close()
    return data


def update_license(plate, status):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE vehicles
    SET license_status=?
    WHERE plate=?
    """, (status, plate))

    conn.commit()
    conn.close()
