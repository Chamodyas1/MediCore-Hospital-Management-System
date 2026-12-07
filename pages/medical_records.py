
import customtkinter as ctk
import sqlite3
import os
from datetime import datetime
from tkinter import messagebox

from database import log_action


DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "hospital.db"
)

BG = "#0D1726"
SIDEBAR = "#111E30"
CARD = "#17263A"
BORDER = "#26374D"
TEAL = "#28C7B7"
WHITE = "#F4F7FB"
MUTED = "#9EADC1"


class MedicalRecordsPage(ctk.CTkFrame):

    def __init__(self, app, role):
        super().__init__(app, fg_color=BG)

        self.app = app
        self.role = role

        self.patient_map = {}
        self.doctor_map = {}
        self.appointment_map = {}

        self.editing_record_id = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # HEADER

        header = ctk.CTkFrame(
            self,
            fg_color=SIDEBAR,
            corner_radius=0
        )

        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            header,
            text="< Dashboard",
            width=125,
            height=38,
            fg_color=CARD,
            hover_color=BORDER,
            text_color=WHITE,
            command=self.back_to_dashboard
        ).grid(row=0, column=0, padx=22, pady=20)

        ctk.CTkLabel(
            header,
            text="Medical Records",
            font=("Arial", 25, "bold"),
            text_color=WHITE
        ).grid(
            row=0, column=1,
            sticky="w", padx=10, pady=20
        )

        ctk.CTkLabel(
            header,
            text="MEDICORE",
            font=("Arial", 14, "bold"),
            text_color=TEAL
        ).grid(row=0, column=2, padx=25)

        # MAIN BODY

        body = ctk.CTkFrame(self, fg_color=BG)

        body.grid(
            row=1, column=0, sticky="nsew",
            padx=20, pady=15
        )

        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)

        # FORM

        form = ctk.CTkScrollableFrame(
            body,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )

        form.grid(
            row=0, column=0, sticky="nsew",
            padx=(0, 10)
        )

        form.grid_columnconfigure(0, weight=1)

        self.form_title = ctk.CTkLabel(
            form,
            text="Create Medical Record",
            font=("Arial", 20, "bold"),
            text_color=WHITE
        )

        self.form_title.grid(
            row=0, column=0,
            sticky="w", padx=18, pady=(18, 5)
        )

        ctk.CTkLabel(
            form,
            text="Enter patient visit details",
            font=("Arial", 12),
            text_color=MUTED
        ).grid(
            row=1, column=0,
            sticky="w", padx=18, pady=(0, 15)
        )

        # PATIENT

        self.add_label(form, "Patient", 2)

        self.patient_menu = self.create_option_menu(
            form, ["Select Patient"], 3
        )

        # DOCTOR

        self.add_label(form, "Doctor", 4)

        self.doctor_menu = self.create_option_menu(
            form, ["Select Doctor"], 5
        )

        # APPOINTMENT

        self.add_label(form, "Appointment (Optional)", 6)

        self.appointment_menu = self.create_option_menu(
            form, ["None"], 7
        )

        # VISIT DATE

        self.add_label(form, "Visit Date (YYYY-MM-DD)", 8)

        self.date_entry = self.create_entry(
            form, "YYYY-MM-DD", 9
        )

        self.date_entry.insert(
            0, datetime.now().strftime("%Y-%m-%d")
        )

        # DIAGNOSIS

        self.add_label(form, "Diagnosis", 10)

        self.diagnosis_entry = self.create_entry(
            form, "Enter diagnosis", 11
        )

        # TREATMENT

        self.add_label(form, "Treatment", 12)

        self.treatment_entry = self.create_entry(
            form, "Enter treatment details", 13
        )

        # PRESCRIPTION

        self.add_label(form, "Prescription", 14)

        self.prescription_entry = self.create_entry(
            form, "Enter prescription details", 15
        )

        # NOTES

        self.add_label(form, "Additional Notes", 16)

        self.notes_text = ctk.CTkTextbox(
            form,
            height=80,
            fg_color=BG,
            border_color=BORDER,
            border_width=1,
            text_color=WHITE,
            corner_radius=8
        )

        self.notes_text.grid(
            row=17, column=0, sticky="ew",
            padx=18, pady=(3, 10)
        )

        # SAVE / UPDATE BUTTON

        self.save_button = ctk.CTkButton(
            form,
            text="Save Medical Record",
            height=42,
            fg_color=TEAL,
            hover_color="#20A99B",
            text_color="#071A27",
            font=("Arial", 14, "bold"),
            command=self.save_record
        )

        self.save_button.grid(
            row=18, column=0, sticky="ew",
            padx=18, pady=(10, 8)
        )

        # CLEAR BUTTON

        ctk.CTkButton(
            form,
            text="Clear Form",
            height=38,
            fg_color="#26374D",
            hover_color="#344A64",
            text_color=WHITE,
            command=self.clear_form
        ).grid(
            row=19, column=0, sticky="ew",
            padx=18, pady=(0, 20)
        )

        # RECORDS PANEL

        records = ctk.CTkFrame(
            body,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )

        records.grid(
            row=0, column=1, sticky="nsew",
            padx=(10, 0)
        )

        records.grid_columnconfigure(0, weight=1)
        records.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            records,
            text="Medical History",
            font=("Arial", 21, "bold"),
            text_color=WHITE
        ).grid(
            row=0, column=0,
            sticky="w", padx=20, pady=(20, 5)
        )

        self.count_label = ctk.CTkLabel(
            records,
            text="Medical records",
            font=("Arial", 12),
            text_color=MUTED
        )

        self.count_label.grid(
            row=1, column=0,
            sticky="w", padx=20, pady=(0, 12)
        )

        self.search_entry = ctk.CTkEntry(
            records,
            placeholder_text="Search by patient or diagnosis...",
            height=40,
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE
        )

        self.search_entry.grid(
            row=2, column=0, sticky="ew",
            padx=20, pady=(0, 12)
        )

        self.search_entry.bind(
            "<KeyRelease>", self.search_records
        )

        self.records_list = ctk.CTkScrollableFrame(
            records,
            fg_color="transparent",
            scrollbar_button_color=BORDER,
            scrollbar_button_hover_color=TEAL
        )

        self.records_list.grid(
            row=3, column=0, sticky="nsew",
            padx=12, pady=(0, 12)
        )

        self.load_dropdown_data()
        self.load_records()

    # ---------------- AUDIT LOGGING ----------------

    def record_audit(self, action, record_id, details):

        username = (
            getattr(self.app, "current_username", None)
            or self.role
        )

        user_role = (
            getattr(self.app, "current_role", None)
            or self.role
        )

        try:
            log_action(
                username,
                user_role,
                action,
                "Medical Record",
                record_id,
                details
            )

        except Exception as error:
            print(f"Audit log error: {error}")

    # ---------------- UI HELPERS ----------------

    def add_label(self, parent, text, row):

        ctk.CTkLabel(
            parent,
            text=text,
            text_color=MUTED,
            font=("Arial", 12)
        ).grid(
            row=row, column=0, sticky="w",
            padx=18, pady=(7, 3)
        )

    def create_entry(self, parent, placeholder, row):

        entry = ctk.CTkEntry(
            parent,
            height=36,
            placeholder_text=placeholder,
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE
        )

        entry.grid(
            row=row, column=0, sticky="ew",
            padx=18
        )

        return entry

    def create_option_menu(self, parent, values, row):

        menu = ctk.CTkOptionMenu(
            parent,
            values=values,
            fg_color=BG,
            button_color=TEAL,
            button_hover_color="#20A99B",
            text_color=WHITE,
            height=36,
            dynamic_resizing=False
        )

        menu.grid(
            row=row, column=0, sticky="ew",
            padx=18
        )

        return menu

    # ---------------- LOAD DROPDOWN DATA ----------------

    def load_dropdown_data(self):

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute(
                "SELECT id, name FROM patients ORDER BY name"
            )

            patients = cursor.fetchall()

            self.patient_map = {
                f"{name} (ID: {pid})": pid
                for pid, name in patients
            }

            self.patient_menu.configure(
                values=list(self.patient_map.keys())
                or ["Select Patient"]
            )

            self.patient_menu.set(
                list(self.patient_map.keys())[0]
                if self.patient_map else "Select Patient"
            )

            cursor.execute(
                "SELECT id, name FROM doctors ORDER BY name"
            )

            doctors = cursor.fetchall()

            self.doctor_map = {
                f"{name} (ID: {did})": did
                for did, name in doctors
            }

            self.doctor_menu.configure(
                values=list(self.doctor_map.keys())
                or ["Select Doctor"]
            )

            self.doctor_menu.set(
                list(self.doctor_map.keys())[0]
                if self.doctor_map else "Select Doctor"
            )

            cursor.execute("""
                SELECT a.id, p.name, d.name,
                       a.appointment_date, a.appointment_time,
                       a.patient_id, a.doctor_id
                FROM appointments a
                JOIN patients p ON a.patient_id = p.id
                JOIN doctors d ON a.doctor_id = d.id
                WHERE a.status != 'Cancelled'
                ORDER BY a.appointment_date DESC
            """)

            appointments = cursor.fetchall()

            self.appointment_map = {
                (
                    f"Appointment {row[0]} | {row[1]} | "
                    f"{row[2]} | {row[3]} {row[4]}"
                ): {
                    "id": row[0],
                    "patient_id": row[5],
                    "doctor_id": row[6]
                }
                for row in appointments
            }

            appointment_values = (
                ["None"] + list(self.appointment_map.keys())
            )

            self.appointment_menu.configure(
                values=appointment_values
            )

            self.appointment_menu.set("None")

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if connection:
                connection.close()

    # ---------------- SAVE OR UPDATE RECORD ----------------

    def save_record(self):

        patient_text = self.patient_menu.get()
        doctor_text = self.doctor_menu.get()
        appointment_text = self.appointment_menu.get()

        patient_id = self.patient_map.get(patient_text)
        doctor_id = self.doctor_map.get(doctor_text)

        visit_date = self.date_entry.get().strip()
        diagnosis = self.diagnosis_entry.get().strip()
        treatment = self.treatment_entry.get().strip()
        prescription = self.prescription_entry.get().strip()
        notes = self.notes_text.get("1.0", "end").strip()

        if not patient_id or not doctor_id:

            messagebox.showwarning(
                "Missing Information",
                "Please select a patient and doctor."
            )

            return

        if not diagnosis:

            messagebox.showwarning(
                "Missing Diagnosis",
                "Please enter the diagnosis."
            )

            return

        try:
            datetime.strptime(visit_date, "%Y-%m-%d")

        except ValueError:

            messagebox.showwarning(
                "Invalid Date",
                "Please enter the date in YYYY-MM-DD format."
            )

            return

        appointment_id = None

        if appointment_text != "None":

            appointment = self.appointment_map.get(
                appointment_text
            )

            if not appointment:

                messagebox.showwarning(
                    "Invalid Appointment",
                    "Please select a valid appointment."
                )

                return

            if (
                appointment["patient_id"] != patient_id
                or appointment["doctor_id"] != doctor_id
            ):

                messagebox.showwarning(
                    "Appointment Mismatch",
                    "Selected appointment does not match "
                    "the patient and doctor."
                )

                return

            appointment_id = appointment["id"]

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            if self.editing_record_id is not None:

                record_id = self.editing_record_id

                cursor.execute("""
                    UPDATE medical_records
                    SET patient_id = ?,
                        doctor_id = ?,
                        appointment_id = ?,
                        visit_date = ?,
                        diagnosis = ?,
                        treatment = ?,
                        prescription = ?,
                        notes = ?
                    WHERE id = ?
                """, (
                    patient_id,
                    doctor_id,
                    appointment_id,
                    visit_date,
                    diagnosis,
                    treatment,
                    prescription,
                    notes,
                    record_id
                ))

                if cursor.rowcount == 0:

                    messagebox.showwarning(
                        "Not Found",
                        "Medical record no longer exists."
                    )

                    return

                connection.commit()

                self.record_audit(
                    "Medical Record Updated",
                    record_id,
                    "Medical record updated successfully"
                )

                messagebox.showinfo(
                    "Success",
                    "Medical record updated successfully!"
                )

            else:

                cursor.execute("""
                    INSERT INTO medical_records (
                        patient_id,
                        doctor_id,
                        appointment_id,
                        visit_date,
                        diagnosis,
                        treatment,
                        prescription,
                        notes
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    patient_id,
                    doctor_id,
                    appointment_id,
                    visit_date,
                    diagnosis,
                    treatment,
                    prescription,
                    notes
                ))

                record_id = cursor.lastrowid

                connection.commit()

                self.record_audit(
                    "Medical Record Created",
                    record_id,
                    "New medical record created successfully"
                )

                messagebox.showinfo(
                    "Success",
                    "Medical record saved successfully!"
                )

            self.clear_form()

            self.load_records(
                self.search_entry.get().strip()
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if connection:
                connection.close()

    # ---------------- LOAD MEDICAL RECORDS ----------------

    def load_records(self, search_text=""):

        for widget in self.records_list.winfo_children():
            widget.destroy()

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            query = """
                SELECT
                    mr.id,
                    p.name,
                    d.name,
                    mr.visit_date,
                    mr.diagnosis,
                    mr.treatment,
                    mr.prescription,
                    mr.notes,
                    mr.appointment_id
                FROM medical_records mr
                JOIN patients p ON mr.patient_id = p.id
                JOIN doctors d ON mr.doctor_id = d.id
            """

            parameters = []

            if search_text:

                pattern = f"%{search_text}%"

                query += """
                    WHERE p.name LIKE ?
                    OR mr.diagnosis LIKE ?
                    OR d.name LIKE ?
                """

                parameters = [
                    pattern, pattern, pattern
                ]

            query += " ORDER BY mr.id DESC"

            cursor.execute(query, parameters)

            records = cursor.fetchall()

            self.count_label.configure(
                text=f"{len(records)} medical record(s) found"
            )

            if not records:

                ctk.CTkLabel(
                    self.records_list,
                    text="No medical records found.",
                    text_color=MUTED,
                    font=("Arial", 14)
                ).pack(pady=30)

                return

            for record in records:
                self.create_record_card(record)

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if connection:
                connection.close()

    # ---------------- CREATE MEDICAL RECORD CARD ----------------

    def create_record_card(self, record):

        (
            record_id,
            patient_name,
            doctor_name,
            visit_date,
            diagnosis,
            treatment,
            prescription,
            notes,
            appointment_id
        ) = record

        card = ctk.CTkFrame(
            self.records_list,
            fg_color=BG,
            corner_radius=10,
            border_width=1,
            border_color=BORDER
        )

        card.pack(
            fill="x", padx=4, pady=6
        )

        ctk.CTkLabel(
            card,
            text=f"Medical Record #{record_id}",
            font=("Arial", 15, "bold"),
            text_color=TEAL
        ).pack(
            anchor="w", padx=14, pady=(12, 5)
        )

        details = (
            f"Patient: {patient_name}\n"
            f"Doctor: {doctor_name}\n"
            f"Visit Date: {visit_date}\n"
            f"Diagnosis: {diagnosis}\n"
            f"Treatment: {treatment or 'Not specified'}\n"
            f"Prescription: {prescription or 'Not specified'}\n"
            f"Notes: {notes or 'None'}\n"
            f"Appointment ID: {appointment_id or 'None'}"
        )

        ctk.CTkLabel(
            card,
            text=details,
            font=("Arial", 12),
            text_color=WHITE,
            justify="left",
            anchor="w",
            wraplength=520
        ).pack(
            fill="x", padx=14, pady=(0, 12)
        )

        # BUTTON FRAME

        button_frame = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        button_frame.pack(
            fill="x", padx=14, pady=(0, 12)
        )

        # EDIT BUTTON

        ctk.CTkButton(
            button_frame,
            text="Edit",
            width=100,
            height=32,
            fg_color=TEAL,
            hover_color="#20A99B",
            text_color="#071A27",
            command=lambda rid=record_id:
                self.edit_record(rid)
        ).pack(side="left", padx=(0, 8))

        # DELETE BUTTON

        ctk.CTkButton(
            button_frame,
            text="Delete",
            width=100,
            height=32,
            fg_color="#B83A4B",
            hover_color="#922B3A",
            text_color=WHITE,
            command=lambda rid=record_id:
                self.delete_record(rid)
        ).pack(side="left")

    # ---------------- SEARCH RECORDS ----------------

    def search_records(self, event=None):

        search_text = self.search_entry.get().strip()

        self.load_records(search_text)

    # ---------------- EDIT MEDICAL RECORD ----------------

    def edit_record(self, record_id):

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    patient_id,
                    doctor_id,
                    appointment_id,
                    visit_date,
                    diagnosis,
                    treatment,
                    prescription,
                    notes
                FROM medical_records
                WHERE id = ?
            """, (record_id,))

            record = cursor.fetchone()

            if not record:

                messagebox.showwarning(
                    "Not Found",
                    "Medical record not found."
                )

                return

            (
                patient_id,
                doctor_id,
                appointment_id,
                visit_date,
                diagnosis,
                treatment,
                prescription,
                notes
            ) = record

            # SELECT PATIENT

            patient_found = False

            for patient_text, pid in self.patient_map.items():

                if pid == patient_id:

                    self.patient_menu.set(patient_text)
                    patient_found = True
                    break

            if not patient_found:

                messagebox.showwarning(
                    "Patient Not Found",
                    "The patient linked to this record "
                    "could not be found."
                )

                return

            # SELECT DOCTOR

            doctor_found = False

            for doctor_text, did in self.doctor_map.items():

                if did == doctor_id:

                    self.doctor_menu.set(doctor_text)
                    doctor_found = True
                    break

            if not doctor_found:

                messagebox.showwarning(
                    "Doctor Not Found",
                    "The doctor linked to this record "
                    "could not be found."
                )

                return

            # SELECT APPOINTMENT

            appointment_found = False

            if appointment_id is not None:

                for appointment_text, appointment in (
                    self.appointment_map.items()
                ):

                    if appointment["id"] == appointment_id:

                        self.appointment_menu.set(
                            appointment_text
                        )

                        appointment_found = True
                        break

            if not appointment_found:
                self.appointment_menu.set("None")

            # FILL FORM

            self.date_entry.delete(0, "end")
            self.date_entry.insert(0, visit_date or "")

            self.diagnosis_entry.delete(0, "end")
            self.diagnosis_entry.insert(0, diagnosis or "")

            self.treatment_entry.delete(0, "end")
            self.treatment_entry.insert(0, treatment or "")

            self.prescription_entry.delete(0, "end")
            self.prescription_entry.insert(
                0, prescription or ""
            )

            self.notes_text.delete("1.0", "end")
            self.notes_text.insert("1.0", notes or "")

            # ENABLE EDIT MODE

            self.editing_record_id = record_id

            self.form_title.configure(
                text=f"Edit Medical Record #{record_id}"
            )

            self.save_button.configure(
                text="Update Medical Record"
            )

            messagebox.showinfo(
                "Edit Record",
                f"Medical Record #{record_id} loaded. "
                "Make your changes and click Update."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if connection:
                connection.close()

    # ---------------- DELETE MEDICAL RECORD ----------------

    def delete_record(self, record_id):

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete "
            f"Medical Record #{record_id}?"
        )

        if not confirm:
            return

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM medical_records WHERE id = ?",
                (record_id,)
            )

            if cursor.rowcount == 0:

                messagebox.showwarning(
                    "Not Found",
                    "Medical record no longer exists."
                )

                return

            connection.commit()

            self.record_audit(
                "Medical Record Deleted",
                record_id,
                "Medical record deleted successfully"
            )

            if self.editing_record_id == record_id:
                self.clear_form()

            self.load_records(
                self.search_entry.get().strip()
            )

            messagebox.showinfo(
                "Deleted",
                "Medical record deleted successfully!"
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if connection:
                connection.close()

    # ---------------- CLEAR FORM ----------------

    def clear_form(self):

        if self.patient_map:

            self.patient_menu.set(
                list(self.patient_map.keys())[0]
            )

        else:
            self.patient_menu.set("Select Patient")

        if self.doctor_map:

            self.doctor_menu.set(
                list(self.doctor_map.keys())[0]
            )

        else:
            self.doctor_menu.set("Select Doctor")

        self.appointment_menu.set("None")

        self.date_entry.delete(0, "end")

        self.date_entry.insert(
            0, datetime.now().strftime("%Y-%m-%d")
        )

        self.diagnosis_entry.delete(0, "end")
        self.treatment_entry.delete(0, "end")
        self.prescription_entry.delete(0, "end")

        self.notes_text.delete("1.0", "end")

        # RESET EDIT MODE

        self.editing_record_id = None

        self.form_title.configure(
            text="Create Medical Record"
        )

        self.save_button.configure(
            text="Save Medical Record"
        )

    # ---------------- NAVIGATION ----------------

    def back_to_dashboard(self):

        self.app.show_dashboard(self.role)
