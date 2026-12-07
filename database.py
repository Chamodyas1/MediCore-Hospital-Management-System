
import sqlite3
import os
import hashlib
import secrets
import hmac

DB_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "hospital.db"
)

HASH_ITERATIONS = 260000


# ---------------- PASSWORD SECURITY ----------------

def hash_password(password):

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        HASH_ITERATIONS
    ).hex()

    return (
        f"pbkdf2_sha256${HASH_ITERATIONS}"
        f"${salt}${password_hash}"
    )


def verify_password(password, stored_password):

    try:

        algorithm, iterations, salt, saved_hash = (
            stored_password.split("$")
        )

        if algorithm != "pbkdf2_sha256":
            return False

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            int(iterations)
        ).hex()

        return hmac.compare_digest(
            calculated_hash,
            saved_hash
        )

    except (ValueError, TypeError):

        return False


# ---------------- DATABASE INITIALIZATION ----------------

def initialize_database():

    connection = sqlite3.connect(DB_PATH)

    try:

        connection.execute("PRAGMA foreign_keys = ON")

        cursor = connection.cursor()

        # USERS TABLE

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
            )
        """)

        cursor.execute("PRAGMA table_info(users)")

        columns = [
            column[1]
            for column in cursor.fetchall()
        ]

        if "is_active" not in columns:

            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1
            """)

        # PATIENTS TABLE

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER,
                gender TEXT,
                phone TEXT,
                address TEXT,
                blood_group TEXT,
                disease TEXT
            )
        """)

        # DOCTORS TABLE

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specialization TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                gender TEXT,
                available_days TEXT
            )
        """)

        # APPOINTMENTS TABLE

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                appointment_date TEXT NOT NULL,
                appointment_time TEXT NOT NULL,
                reason TEXT,
                status TEXT NOT NULL DEFAULT 'Scheduled',

                FOREIGN KEY (patient_id)
                REFERENCES patients(id),

                FOREIGN KEY (doctor_id)
                REFERENCES doctors(id)
            )
        """)

        # MEDICAL RECORDS TABLE

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS medical_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                appointment_id INTEGER,
                visit_date TEXT NOT NULL,
                diagnosis TEXT NOT NULL,
                treatment TEXT,
                prescription TEXT,
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (patient_id)
                REFERENCES patients(id),

                FOREIGN KEY (doctor_id)
                REFERENCES doctors(id),

                FOREIGN KEY (appointment_id)
                REFERENCES appointments(id)
            )
        """)

        # BILLING TABLE

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS billing (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                appointment_id INTEGER,
                consultation_fee REAL NOT NULL DEFAULT 0,
                other_charges REAL NOT NULL DEFAULT 0,
                total_amount REAL NOT NULL DEFAULT 0,
                payment_method TEXT NOT NULL DEFAULT 'Cash',
                payment_status TEXT NOT NULL DEFAULT 'Pending',
                bill_date TEXT NOT NULL,
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (patient_id)
                REFERENCES patients(id),

                FOREIGN KEY (appointment_id)
                REFERENCES appointments(id)
            )
        """)

        # AUDIT LOGS TABLE - SRI LANKA TIME

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                role TEXT NOT NULL,
                action TEXT NOT NULL,
                entity_type TEXT,
                entity_id INTEGER,
                details TEXT,
                created_at TEXT DEFAULT (
                    datetime('now', '+5 hours', '+30 minutes')
                )
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at
            ON audit_logs(created_at)
        """)

        # CREATE DEFAULT ADMIN

        cursor.execute(
            "SELECT id FROM users WHERE username = ?",
            ("admin",)
        )

        if cursor.fetchone() is None:

            cursor.execute("""
                INSERT INTO users (
                    username,
                    password,
                    role,
                    is_active
                )
                VALUES (?, ?, ?, ?)
            """, (
                "admin",
                hash_password("1234"),
                "admin",
                1
            ))

        # SECURE EXISTING PASSWORDS

        cursor.execute("""
            SELECT id, password
            FROM users
        """)

        users = cursor.fetchall()

        for user_id, stored_password in users:

            if not stored_password.startswith(
                "pbkdf2_sha256$"
            ):

                cursor.execute(
                    """
                    UPDATE users
                    SET password = ?
                    WHERE id = ?
                    """,
                    (
                        hash_password(stored_password),
                        user_id
                    )
                )

        connection.commit()

        print("Database initialized successfully!")
        print("Password security enabled!")
        print("User account activation support enabled!")
        print("Appointments table is ready!")
        print("Medical Records table is ready!")
        print("Billing table is ready!")
        print("Audit Logs table is ready!")
        print("Audit Logs timezone: Sri Lanka (UTC+5:30)")
        print("Database path:", DB_PATH)

    except sqlite3.Error as error:

        connection.rollback()

        print("Database error:", error)

    finally:

        connection.close()


# ---------------- ACCOUNT STATUS FUNCTIONS ----------------

def activate_user(user_id):

    connection = sqlite3.connect(DB_PATH)

    try:

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE users
            SET is_active = 1
            WHERE id = ?
            AND role IN ('doctor', 'receptionist')
        """, (user_id,))

        connection.commit()

        return cursor.rowcount > 0

    finally:

        connection.close()


def deactivate_user(user_id):

    connection = sqlite3.connect(DB_PATH)

    try:

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE users
            SET is_active = 0
            WHERE id = ?
            AND role IN ('doctor', 'receptionist')
        """, (user_id,))

        connection.commit()

        return cursor.rowcount > 0

    finally:

        connection.close()


def get_user_status(user_id):

    connection = sqlite3.connect(DB_PATH)

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT is_active
            FROM users
            WHERE id = ?
        """, (user_id,))

        result = cursor.fetchone()

        if result is None:
            return None

        return bool(result[0])

    finally:

        connection.close()


# ---------------- AUDIT LOG FUNCTIONS ----------------

def log_action(
    username,
    role,
    action,
    entity_type=None,
    entity_id=None,
    details=None
):

    connection = sqlite3.connect(DB_PATH)

    try:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO audit_logs (
                username,
                role,
                action,
                entity_type,
                entity_id,
                details,
                created_at
            )
            VALUES (
                ?, ?, ?, ?, ?, ?,
                datetime('now', '+5 hours', '+30 minutes')
            )
        """, (
            username,
            role,
            action,
            entity_type,
            entity_id,
            details
        ))

        connection.commit()

        return True

    except sqlite3.Error as error:

        connection.rollback()

        print("Audit Log Error:", error)

        return False

    finally:

        connection.close()


def get_audit_logs(limit=500):

    connection = sqlite3.connect(DB_PATH)

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                id,
                username,
                role,
                action,
                entity_type,
                entity_id,
                details,
                created_at
            FROM audit_logs
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))

        return cursor.fetchall()

    finally:

        connection.close()


# ---------------- RUN DATABASE ----------------

if __name__ == "__main__":

    initialize_database()
