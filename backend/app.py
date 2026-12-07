
from flask import Flask, jsonify, request, g
from functools import wraps
import sqlite3
import os
import sys
import secrets

# --------------------------------------------------
# PROJECT SETTINGS
# --------------------------------------------------

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "hospital.db")

sys.path.insert(0, BASE_DIR)

from database import verify_password

# Temporary login tokens (cleared when server restarts)
active_tokens = {}


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_db_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def row_to_dict(row):
    return dict(row) if row else None


def get_json_data():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return None

    return data


def error_response(message, status=400):
    return jsonify({
        "success": False,
        "message": message
    }), status


def success_response(message, data=None, status=200):
    response = {
        "success": True,
        "message": message
    }

    if data is not None:
        response["data"] = data

    return jsonify(response), status


def validate_required(data, fields):
    for field in fields:
        value = data.get(field)

        if value is None or str(value).strip() == "":
            return f"{field} is required"

    return None


def validate_foreign_key(connection, table, record_id):
    allowed_tables = {
        "patients",
        "doctors",
        "appointments"
    }

    if table not in allowed_tables:
        return False

    result = connection.execute(
        f"SELECT id FROM {table} WHERE id = ?",
        (record_id,)
    ).fetchone()

    return result is not None


# --------------------------------------------------
# AUTHENTICATION
# --------------------------------------------------

def token_required(function):

    @wraps(function)
    def decorated(*args, **kwargs):

        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return error_response(
                "Authentication token is required",
                401
            )

        token = auth_header.split(" ", 1)[1].strip()

        if token not in active_tokens:
            return error_response(
                "Invalid or expired token",
                401
            )

        g.current_user = active_tokens[token]

        return function(*args, **kwargs)

    return decorated


# --------------------------------------------------
# HOME AND HEALTH CHECK
# --------------------------------------------------

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "success": True,
        "message": "Welcome to MediCore Hospital Management API",
        "version": "1.0",
        "status": "Running"
    })


@app.route("/api/health", methods=["GET"])
def health():

    try:
        connection = get_db_connection()
        connection.execute("SELECT 1")
        connection.close()

        return jsonify({
            "success": True,
            "message": "API and database are working"
        })

    except sqlite3.Error:
        return error_response(
            "Database connection failed",
            500
        )


# --------------------------------------------------
# LOGIN API
# --------------------------------------------------

@app.route("/api/login", methods=["POST"])
def login():

    data = get_json_data()

    if data is None:
        return error_response("JSON body is required")

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return error_response(
            "Username and password are required"
        )

    connection = get_db_connection()

    try:
        user = connection.execute(
            """
            SELECT id, username, password, role
            FROM users
            WHERE username = ?
            """,
            (username.strip(),)
        ).fetchone()

    finally:
        connection.close()

    if user is None:
        return error_response(
            "Invalid username or password",
            401
        )

    try:
        password_valid = verify_password(
            password,
            user["password"]
        )
    except Exception:
        password_valid = False

    if not password_valid:
        return error_response(
            "Invalid username or password",
            401
        )

    token = secrets.token_urlsafe(32)

    user_data = {
        "id": user["id"],
        "username": user["username"],
        "role": user["role"]
    }

    active_tokens[token] = user_data

    return jsonify({
        "success": True,
        "message": "Login successful",
        "token": token,
        "user": user_data
    }), 200


@app.route("/api/logout", methods=["POST"])
@token_required
def logout():

    auth_header = request.headers.get("Authorization", "")
    token = auth_header.split(" ", 1)[1].strip()

    active_tokens.pop(token, None)

    return success_response("Logout successful")


# --------------------------------------------------
# PATIENT API
# --------------------------------------------------

PATIENT_FIELDS = [
    "name",
    "age",
    "gender",
    "phone",
    "address",
    "blood_group",
    "disease"
]


@app.route("/api/patients", methods=["GET"])
@token_required
def get_patients():

    connection = get_db_connection()

    try:
        patients = connection.execute(
            "SELECT * FROM patients ORDER BY id DESC"
        ).fetchall()

        return success_response(
            "Patients retrieved successfully",
            [row_to_dict(row) for row in patients]
        )

    finally:
        connection.close()


@app.route("/api/patients/<int:patient_id>", methods=["GET"])
@token_required
def get_patient(patient_id):

    connection = get_db_connection()

    try:
        patient = connection.execute(
            "SELECT * FROM patients WHERE id = ?",
            (patient_id,)
        ).fetchone()

        if patient is None:
            return error_response("Patient not found", 404)

        return success_response(
            "Patient retrieved successfully",
            row_to_dict(patient)
        )

    finally:
        connection.close()


@app.route("/api/patients", methods=["POST"])
@token_required
def add_patient():

    data = get_json_data()

    if data is None:
        return error_response("JSON body is required")

    error = validate_required(data, ["name"])

    if error:
        return error_response(error)

    age = data.get("age")

    if age not in (None, ""):
        try:
            age = int(age)
            if age < 0 or age > 130:
                return error_response("Age must be between 0 and 130")
        except (ValueError, TypeError):
            return error_response("Age must be a valid number")
    else:
        age = None

    values = [
        data.get("name"),
        age,
        data.get("gender"),
        data.get("phone"),
        data.get("address"),
        data.get("blood_group"),
        data.get("disease")
    ]

    connection = get_db_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO patients
            (name, age, gender, phone, address, blood_group, disease)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            values
        )

        connection.commit()

        return success_response(
            "Patient added successfully",
            {"patient_id": cursor.lastrowid},
            201
        )

    finally:
        connection.close()


@app.route("/api/patients/<int:patient_id>", methods=["PUT"])
@token_required
def update_patient(patient_id):

    data = get_json_data()

    if data is None:
        return error_response("JSON body is required")

    error = validate_required(data, ["name"])

    if error:
        return error_response(error)

    age = data.get("age")

    if age not in (None, ""):
        try:
            age = int(age)
            if age < 0 or age > 130:
                return error_response("Invalid age")
        except (ValueError, TypeError):
            return error_response("Age must be a valid number")
    else:
        age = None

    connection = get_db_connection()

    try:
        existing = connection.execute(
            "SELECT id FROM patients WHERE id = ?",
            (patient_id,)
        ).fetchone()

        if existing is None:
            return error_response("Patient not found", 404)

        connection.execute(
            """
            UPDATE patients
            SET name = ?, age = ?, gender = ?, phone = ?,
                address = ?, blood_group = ?, disease = ?
            WHERE id = ?
            """,
            (
                data.get("name"),
                age,
                data.get("gender"),
                data.get("phone"),
                data.get("address"),
                data.get("blood_group"),
                data.get("disease"),
                patient_id
            )
        )

        connection.commit()

        return success_response("Patient updated successfully")

    finally:
        connection.close()


@app.route("/api/patients/<int:patient_id>", methods=["DELETE"])
@token_required
def delete_patient(patient_id):

    connection = get_db_connection()

    try:
        existing = connection.execute(
            "SELECT id FROM patients WHERE id = ?",
            (patient_id,)
        ).fetchone()

        if existing is None:
            return error_response("Patient not found", 404)

        connection.execute(
            "DELETE FROM patients WHERE id = ?",
            (patient_id,)
        )

        connection.commit()

        return success_response("Patient deleted successfully")

    except sqlite3.IntegrityError:
        return error_response(
            "Cannot delete patient because related records exist",
            409
        )

    finally:
        connection.close()


# --------------------------------------------------
# DOCTOR API
# --------------------------------------------------

@app.route("/api/doctors", methods=["GET"])
@token_required
def get_doctors():

    connection = get_db_connection()

    try:
        doctors = connection.execute(
            "SELECT * FROM doctors ORDER BY id DESC"
        ).fetchall()

        return success_response(
            "Doctors retrieved successfully",
            [row_to_dict(row) for row in doctors]
        )

    finally:
        connection.close()


@app.route("/api/doctors/<int:doctor_id>", methods=["GET"])
@token_required
def get_doctor(doctor_id):

    connection = get_db_connection()

    try:
        doctor = connection.execute(
            "SELECT * FROM doctors WHERE id = ?",
            (doctor_id,)
        ).fetchone()

        if doctor is None:
            return error_response("Doctor not found", 404)

        return success_response(
            "Doctor retrieved successfully",
            row_to_dict(doctor)
        )

    finally:
        connection.close()


@app.route("/api/doctors", methods=["POST"])
@token_required
def add_doctor():

    data = get_json_data()

    if data is None:
        return error_response("JSON body is required")

    error = validate_required(
        data,
        ["name", "specialization"]
    )

    if error:
        return error_response(error)

    connection = get_db_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO doctors
            (name, specialization, phone, email, gender, available_days)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                data.get("name"),
                data.get("specialization"),
                data.get("phone"),
                data.get("email"),
                data.get("gender"),
                data.get("available_days")
            )
        )

        connection.commit()

        return success_response(
            "Doctor added successfully",
            {"doctor_id": cursor.lastrowid},
            201
        )

    finally:
        connection.close()


@app.route("/api/doctors/<int:doctor_id>", methods=["PUT"])
@token_required
def update_doctor(doctor_id):

    data = get_json_data()

    if data is None:
        return error_response("JSON body is required")

    error = validate_required(
        data,
        ["name", "specialization"]
    )

    if error:
        return error_response(error)

    connection = get_db_connection()

    try:
        existing = connection.execute(
            "SELECT id FROM doctors WHERE id = ?",
            (doctor_id,)
        ).fetchone()

        if existing is None:
            return error_response("Doctor not found", 404)

        connection.execute(
            """
            UPDATE doctors
            SET name = ?, specialization = ?, phone = ?,
                email = ?, gender = ?, available_days = ?
            WHERE id = ?
            """,
            (
                data.get("name"),
                data.get("specialization"),
                data.get("phone"),
                data.get("email"),
                data.get("gender"),
                data.get("available_days"),
                doctor_id
            )
        )

        connection.commit()

        return success_response("Doctor updated successfully")

    finally:
        connection.close()


@app.route("/api/doctors/<int:doctor_id>", methods=["DELETE"])
@token_required
def delete_doctor(doctor_id):

    connection = get_db_connection()

    try:
        existing = connection.execute(
            "SELECT id FROM doctors WHERE id = ?",
            (doctor_id,)
        ).fetchone()

        if existing is None:
            return error_response("Doctor not found", 404)

        connection.execute(
            "DELETE FROM doctors WHERE id = ?",
            (doctor_id,)
        )

        connection.commit()

        return success_response("Doctor deleted successfully")

    except sqlite3.IntegrityError:
        return error_response(
            "Cannot delete doctor because related records exist",
            409
        )

    finally:
        connection.close()


# --------------------------------------------------
# APPOINTMENT API
# --------------------------------------------------

@app.route("/api/appointments", methods=["GET"])
@token_required
def get_appointments():

    connection = get_db_connection()

    try:
        appointments = connection.execute(
            """
            SELECT
                appointments.*,
                patients.name AS patient_name,
                doctors.name AS doctor_name
            FROM appointments
            LEFT JOIN patients
                ON appointments.patient_id = patients.id
            LEFT JOIN doctors
                ON appointments.doctor_id = doctors.id
            ORDER BY appointments.id DESC
            """
        ).fetchall()

        return success_response(
            "Appointments retrieved successfully",
            [row_to_dict(row) for row in appointments]
        )

    finally:
        connection.close()


@app.route("/api/appointments/<int:appointment_id>", methods=["GET"])
@token_required
def get_appointment(appointment_id):

    connection = get_db_connection()

    try:
        appointment = connection.execute(
            """
            SELECT
                appointments.*,
                patients.name AS patient_name,
                doctors.name AS doctor_name
            FROM appointments
            LEFT JOIN patients
                ON appointments.patient_id = patients.id
            LEFT JOIN doctors
                ON appointments.doctor_id = doctors.id
            WHERE appointments.id = ?
            """,
            (appointment_id,)
        ).fetchone()

        if appointment is None:
            return error_response("Appointment not found", 404)

        return success_response(
            "Appointment retrieved successfully",
            row_to_dict(appointment)
        )

    finally:
        connection.close()


@app.route("/api/appointments", methods=["POST"])
@token_required
def add_appointment():

    data = get_json_data()

    if data is None:
        return error_response("JSON body is required")

    error = validate_required(
        data,
        [
            "patient_id",
            "doctor_id",
            "appointment_date",
            "appointment_time"
        ]
    )

    if error:
        return error_response(error)

    try:
        patient_id = int(data["patient_id"])
        doctor_id = int(data["doctor_id"])
    except (ValueError, TypeError):
        return error_response("Patient ID and Doctor ID must be numbers")

    connection = get_db_connection()

    try:
        if not validate_foreign_key(
            connection, "patients", patient_id
        ):
            return error_response("Patient not found", 404)

        if not validate_foreign_key(
            connection, "doctors", doctor_id
        ):
            return error_response("Doctor not found", 404)

        duplicate = connection.execute(
            """
            SELECT id FROM appointments
            WHERE doctor_id = ?
            AND appointment_date = ?
            AND appointment_time = ?
            AND status != 'Cancelled'
            """,
            (
                doctor_id,
                data["appointment_date"],
                data["appointment_time"]
            )
        ).fetchone()

        if duplicate:
            return error_response(
                "Doctor already has an appointment at this time",
                409
            )

        cursor = connection.execute(
            """
            INSERT INTO appointments
            (
                patient_id, doctor_id, appointment_date,
                appointment_time, reason, status
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                patient_id,
                doctor_id,
                data["appointment_date"],
                data["appointment_time"],
                data.get("reason"),
                data.get("status", "Scheduled")
            )
        )

        connection.commit()

        return success_response(
            "Appointment added successfully",
            {"appointment_id": cursor.lastrowid},
            201
        )

    finally:
        connection.close()


@app.route("/api/appointments/<int:appointment_id>", methods=["PUT"])
@token_required
def update_appointment(appointment_id):

    data = get_json_data()

    if data is None:
        return error_response("JSON body is required")

    required = [
        "patient_id",
        "doctor_id",
        "appointment_date",
        "appointment_time"
    ]

    error = validate_required(data, required)

    if error:
        return error_response(error)

    try:
        patient_id = int(data["patient_id"])
        doctor_id = int(data["doctor_id"])
    except (ValueError, TypeError):
        return error_response("Invalid patient or doctor ID")

    connection = get_db_connection()

    try:
        existing = connection.execute(
            "SELECT id FROM appointments WHERE id = ?",
            (appointment_id,)
        ).fetchone()

        if existing is None:
            return error_response("Appointment not found", 404)

        if not validate_foreign_key(
            connection, "patients", patient_id
        ):
            return error_response("Patient not found", 404)

        if not validate_foreign_key(
            connection, "doctors", doctor_id
        ):
            return error_response("Doctor not found", 404)

        duplicate = connection.execute(
            """
            SELECT id FROM appointments
            WHERE doctor_id = ?
            AND appointment_date = ?
            AND appointment_time = ?
            AND id != ?
            AND status != 'Cancelled'
            """,
            (
                doctor_id,
                data["appointment_date"],
                data["appointment_time"],
                appointment_id
            )
        ).fetchone()

        if duplicate:
            return error_response(
                "Doctor already has an appointment at this time",
                409
            )

        connection.execute(
            """
            UPDATE appointments
            SET patient_id = ?, doctor_id = ?,
                appointment_date = ?, appointment_time = ?,
                reason = ?, status = ?
            WHERE id = ?
            """,
            (
                patient_id,
                doctor_id,
                data["appointment_date"],
                data["appointment_time"],
                data.get("reason"),
                data.get("status", "Scheduled"),
                appointment_id
            )
        )

        connection.commit()

        return success_response("Appointment updated successfully")

    finally:
        connection.close()


@app.route("/api/appointments/<int:appointment_id>", methods=["DELETE"])
@token_required
def delete_appointment(appointment_id):

    connection = get_db_connection()

    try:
        existing = connection.execute(
            "SELECT id FROM appointments WHERE id = ?",
            (appointment_id,)
        ).fetchone()

        if existing is None:
            return error_response("Appointment not found", 404)

        connection.execute(
            "DELETE FROM appointments WHERE id = ?",
            (appointment_id,)
        )

        connection.commit()

        return success_response("Appointment deleted successfully")

    except sqlite3.IntegrityError:
        return error_response(
            "Cannot delete appointment because related records exist",
            409
        )

    finally:
        connection.close()


# --------------------------------------------------
# MEDICAL RECORDS API
# --------------------------------------------------

@app.route("/api/medical-records", methods=["GET"])
@token_required
def get_medical_records():

    connection = get_db_connection()

    try:
        records = connection.execute(
            """
            SELECT
                medical_records.*,
                patients.name AS patient_name,
                doctors.name AS doctor_name
            FROM medical_records
            LEFT JOIN patients
                ON medical_records.patient_id = patients.id
            LEFT JOIN doctors
                ON medical_records.doctor_id = doctors.id
            ORDER BY medical_records.id DESC
            """
        ).fetchall()

        return success_response(
            "Medical records retrieved successfully",
            [row_to_dict(row) for row in records]
        )

    finally:
        connection.close()


@app.route("/api/medical-records/<int:record_id>", methods=["GET"])
@token_required
def get_medical_record(record_id):

    connection = get_db_connection()

    try:
        record = connection.execute(
            "SELECT * FROM medical_records WHERE id = ?",
            (record_id,)
        ).fetchone()

        if record is None:
            return error_response("Medical record not found", 404)

        return success_response(
            "Medical record retrieved successfully",
            row_to_dict(record)
        )

    finally:
        connection.close()


@app.route("/api/medical-records", methods=["POST"])
@token_required
def add_medical_record():

    data = get_json_data()

    if data is None:
        return error_response("JSON body is required")

    error = validate_required(
        data,
        ["patient_id", "doctor_id", "visit_date", "diagnosis"]
    )

    if error:
        return error_response(error)

    try:
        patient_id = int(data["patient_id"])
        doctor_id = int(data["doctor_id"])
    except (ValueError, TypeError):
        return error_response("Invalid patient or doctor ID")

    connection = get_db_connection()

    try:
        if not validate_foreign_key(
            connection, "patients", patient_id
        ):
            return error_response("Patient not found", 404)

        if not validate_foreign_key(
            connection, "doctors", doctor_id
        ):
            return error_response("Doctor not found", 404)

        appointment_id = data.get("appointment_id")

        if appointment_id not in (None, ""):
            try:
                appointment_id = int(appointment_id)
            except (ValueError, TypeError):
                return error_response("Invalid appointment ID")

            if not validate_foreign_key(
                connection, "appointments", appointment_id
            ):
                return error_response("Appointment not found", 404)

        else:
            appointment_id = None

        cursor = connection.execute(
            """
            INSERT INTO medical_records
            (
                patient_id, doctor_id, appointment_id,
                visit_date, diagnosis, treatment,
                prescription, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                patient_id,
                doctor_id,
                appointment_id,
                data["visit_date"],
                data["diagnosis"],
                data.get("treatment"),
                data.get("prescription"),
                data.get("notes")
            )
        )

        connection.commit()

        return success_response(
            "Medical record added successfully",
            {"record_id": cursor.lastrowid},
            201
        )

    finally:
        connection.close()


@app.route("/api/medical-records/<int:record_id>", methods=["PUT"])
@token_required
def update_medical_record(record_id):

    data = get_json_data()

    if data is None:
        return error_response("JSON body is required")

    error = validate_required(
        data,
        ["patient_id", "doctor_id", "visit_date", "diagnosis"]
    )

    if error:
        return error_response(error)

    try:
        patient_id = int(data["patient_id"])
        doctor_id = int(data["doctor_id"])
    except (ValueError, TypeError):
        return error_response("Invalid patient or doctor ID")

    connection = get_db_connection()

    try:
        existing = connection.execute(
            "SELECT id FROM medical_records WHERE id = ?",
            (record_id,)
        ).fetchone()

        if existing is None:
            return error_response("Medical record not found", 404)

        if not validate_foreign_key(
            connection, "patients", patient_id
        ):
            return error_response("Patient not found", 404)

        if not validate_foreign_key(
            connection, "doctors", doctor_id
        ):
            return error_response("Doctor not found", 404)

        appointment_id = data.get("appointment_id")

        if appointment_id not in (None, ""):
            try:
                appointment_id = int(appointment_id)
            except (ValueError, TypeError):
                return error_response("Invalid appointment ID")

            if not validate_foreign_key(
                connection, "appointments", appointment_id
            ):
                return error_response("Appointment not found", 404)
        else:
            appointment_id = None

        connection.execute(
            """
            UPDATE medical_records
            SET patient_id = ?, doctor_id = ?, appointment_id = ?,
                visit_date = ?, diagnosis = ?, treatment = ?,
                prescription = ?, notes = ?
            WHERE id = ?
            """,
            (
                patient_id,
                doctor_id,
                appointment_id,
                data["visit_date"],
                data["diagnosis"],
                data.get("treatment"),
                data.get("prescription"),
                data.get("notes"),
                record_id
            )
        )

        connection.commit()

        return success_response(
            "Medical record updated successfully"
        )

    finally:
        connection.close()


@app.route("/api/medical-records/<int:record_id>", methods=["DELETE"])
@token_required
def delete_medical_record(record_id):

    connection = get_db_connection()

    try:
        existing = connection.execute(
            "SELECT id FROM medical_records WHERE id = ?",
            (record_id,)
        ).fetchone()

        if existing is None:
            return error_response("Medical record not found", 404)

        connection.execute(
            "DELETE FROM medical_records WHERE id = ?",
            (record_id,)
        )

        connection.commit()

        return success_response(
            "Medical record deleted successfully"
        )

    finally:
        connection.close()


# --------------------------------------------------
# BILLING API
# --------------------------------------------------

@app.route("/api/billing", methods=["GET"])
@token_required
def get_bills():

    connection = get_db_connection()

    try:
        bills = connection.execute(
            """
            SELECT
                billing.*,
                patients.name AS patient_name
            FROM billing
            LEFT JOIN patients
                ON billing.patient_id = patients.id
            ORDER BY billing.id DESC
            """
        ).fetchall()

        return success_response(
            "Billing records retrieved successfully",
            [row_to_dict(row) for row in bills]
        )

    finally:
        connection.close()


@app.route("/api/billing/<int:bill_id>", methods=["GET"])
@token_required
def get_bill(bill_id):

    connection = get_db_connection()

    try:
        bill = connection.execute(
            "SELECT * FROM billing WHERE id = ?",
            (bill_id,)
        ).fetchone()

        if bill is None:
            return error_response("Bill not found", 404)

        return success_response(
            "Bill retrieved successfully",
            row_to_dict(bill)
        )

    finally:
        connection.close()


@app.route("/api/billing", methods=["POST"])
@token_required
def add_bill():

    data = get_json_data()

    if data is None:
        return error_response("JSON body is required")

    error = validate_required(
    data,
    ["patient_id", "consultation_fee", "bill_date"]
)

    if error:
        return error_response(error)

    try:
        patient_id = int(data["patient_id"])
        consultation_fee = float(data["consultation_fee"])
        other_charges = float(data.get("other_charges") or 0)

        if consultation_fee < 0 or other_charges < 0:
            return error_response("Charges cannot be negative")

    except (ValueError, TypeError):
        return error_response("Invalid billing amounts or patient ID")

    total_amount = consultation_fee + other_charges

    connection = get_db_connection()

    try:
        if not validate_foreign_key(
            connection, "patients", patient_id
        ):
            return error_response("Patient not found", 404)

        appointment_id = data.get("appointment_id")

        if appointment_id not in (None, ""):
            try:
                appointment_id = int(appointment_id)
            except (ValueError, TypeError):
                return error_response("Invalid appointment ID")

            if not validate_foreign_key(
                connection, "appointments", appointment_id
            ):
                return error_response("Appointment not found", 404)
        else:
            appointment_id = None

        cursor = connection.execute(
            """
            INSERT INTO billing
            (
                patient_id, appointment_id,
                consultation_fee, other_charges,
                total_amount, payment_method,
                payment_status, bill_date, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                patient_id,
                appointment_id,
                consultation_fee,
                other_charges,
                total_amount,
                data.get("payment_method"),
                data.get("payment_status", "Pending"),
                data.get("bill_date"),
                data.get("notes")
            )
        )

        connection.commit()

        return success_response(
            "Bill created successfully",
            {
                "bill_id": cursor.lastrowid,
                "total_amount": total_amount
            },
            201
        )

    finally:
        connection.close()


@app.route("/api/billing/<int:bill_id>", methods=["PUT"])
@token_required
def update_bill(bill_id):

    data = get_json_data()

    if data is None:
        return error_response("JSON body is required")

    error = validate_required(
    data,
    ["patient_id", "consultation_fee", "bill_date"]
)

    if error:
        return error_response(error)

    try:
        patient_id = int(data["patient_id"])
        consultation_fee = float(data["consultation_fee"])
        other_charges = float(data.get("other_charges") or 0)

        if consultation_fee < 0 or other_charges < 0:
            return error_response("Charges cannot be negative")

    except (ValueError, TypeError):
        return error_response("Invalid billing values")

    total_amount = consultation_fee + other_charges

    connection = get_db_connection()

    try:
        existing = connection.execute(
            "SELECT id FROM billing WHERE id = ?",
            (bill_id,)
        ).fetchone()

        if existing is None:
            return error_response("Bill not found", 404)

        if not validate_foreign_key(
            connection, "patients", patient_id
        ):
            return error_response("Patient not found", 404)

        appointment_id = data.get("appointment_id")

        if appointment_id not in (None, ""):
            try:
                appointment_id = int(appointment_id)
            except (ValueError, TypeError):
                return error_response("Invalid appointment ID")

            if not validate_foreign_key(
                connection, "appointments", appointment_id
            ):
                return error_response("Appointment not found", 404)
        else:
            appointment_id = None

        connection.execute(
            """
            UPDATE billing
            SET patient_id = ?, appointment_id = ?,
                consultation_fee = ?, other_charges = ?,
                total_amount = ?, payment_method = ?,
                payment_status = ?, bill_date = ?, notes = ?
            WHERE id = ?
            """,
            (
                patient_id,
                appointment_id,
                consultation_fee,
                other_charges,
                total_amount,
                data.get("payment_method"),
                data.get("payment_status", "Pending"),
                data.get("bill_date"),
                data.get("notes"),
                bill_id
            )
        )

        connection.commit()

        return success_response("Bill updated successfully")

    finally:
        connection.close()


@app.route("/api/billing/<int:bill_id>", methods=["DELETE"])
@token_required
def delete_bill(bill_id):

    connection = get_db_connection()

    try:
        existing = connection.execute(
            "SELECT id FROM billing WHERE id = ?",
            (bill_id,)
        ).fetchone()

        if existing is None:
            return error_response("Bill not found", 404)

        connection.execute(
            "DELETE FROM billing WHERE id = ?",
            (bill_id,)
        )

        connection.commit()

        return success_response("Bill deleted successfully")

    finally:
        connection.close()


# --------------------------------------------------
# ERROR HANDLING
# --------------------------------------------------

@app.errorhandler(404)
def not_found(error):

    return error_response("API endpoint not found", 404)


@app.errorhandler(405)
def method_not_allowed(error):

    return error_response("HTTP method not allowed", 405)


@app.errorhandler(400)
def bad_request(error):

    return error_response("Bad request", 400)


@app.errorhandler(500)
def internal_server_error(error):

    return error_response(
        "Internal server error",
        500
    )


# --------------------------------------------------
# RUN SERVER
# --------------------------------------------------

if __name__ == "__main__":

    print("--------------------------------------")
    print("       MEDICORE REST API SERVER")
    print("--------------------------------------")
    print("Database:", DB_PATH)
    print("Server: http://127.0.0.1:5000")
    print("--------------------------------------")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
