import sqlite3
from config import DATABASE_PATH


def get_connection():
    """Create database connection"""
    conn = sqlite3.connect(DATABASE_PATH)
    return conn


def initialize_database():
    """
    Create tables if they do not exist.
    """

    conn = get_connection()
    cursor = conn.cursor()

    # Vehicle information table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vehicles (
        plate_number TEXT PRIMARY KEY,
        owner_name TEXT,
        insurance_expiry TEXT,
        license_status TEXT
    )
    """)

    # Violations table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS violations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate_number TEXT,
        violation_type TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


def add_vehicle(plate_number, owner_name, insurance_expiry):
    """
    Add a new vehicle to database
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT OR REPLACE INTO vehicles 
    VALUES (?, ?, ?, 'ACTIVE')
    """, (plate_number, owner_name, insurance_expiry))

    conn.commit()
    conn.close()


def record_violation(plate_number, violation_type):
    """
    Store a violation event
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO violations (plate_number, violation_type)
    VALUES (?, ?)
    """, (plate_number, violation_type))

    conn.commit()
    conn.close()


def get_violation_count(plate_number):
    """
    Count number of violations for a vehicle
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT COUNT(*) FROM violations
    WHERE plate_number = ?
    """, (plate_number,))

    count = cursor.fetchone()[0]

    conn.close()
    return count


def get_insurance_expiry(plate_number):
    """
    Get insurance expiry date
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT insurance_expiry FROM vehicles
    WHERE plate_number = ?
    """, (plate_number,))

    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]
    return None


def update_license_status(plate_number, status):
    """
    Update license status (ACTIVE / REVOKED)
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE vehicles
    SET license_status = ?
    WHERE plate_number = ?
    """, (status, plate_number))

    conn.commit()
    conn.close()