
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
RED = "#E85D75"
BLUE = "#65A8FF"
ORANGE = "#E8B65D"
INPUT_BG = "#101C2D"


class AppointmentsPage(ctk.CTkFrame):

    def __init__(self, master, role="admin"):
        super().__init__(master, fg_color=BG)

        self.master_app = master
        self.role = role

        self.selected_appointment_id = None
        self.patient_options = {}
        self.doctor_options = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.build_ui()
        self.load_patients()
        self.load_doctors()
        self.load_appointments()
        self.load_queue()

    # ---------------- DATABASE ----------------

    def get_connection(self):
        return sqlite3.connect(DB_PATH)

    # ---------------- AUDIT LOGGING ----------------

    def record_audit(self, action, appointment_id, details):

        username = (
            getattr(self.master_app, "current_username", None)
            or self.role
        )

        user_role = (
            getattr(self.master_app, "current_role", None)
            or self.role
        )

        try:
            log_action(
                username,
                user_role,
                action,
                "Appointment",
                appointment_id,
                details
            )

        except Exception as error:
            print(f"Audit log error: {error}")

    # ---------------- MAIN UI ----------------

    def build_ui(self):

        header = ctk.CTkFrame(
            self,
            fg_color=SIDEBAR,
            corner_radius=0
        )

        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Appointment & Queue Management",
            font=("Segoe UI", 25, "bold"),
            text_color=WHITE
        ).grid(
            row=0, column=0,
            padx=25, pady=(18, 4),
            sticky="w"
        )

        ctk.CTkLabel(
            header,
            text="Book appointments and manage the patient queue",
            font=("Segoe UI", 12),
            text_color=MUTED
        ).grid(
            row=1, column=0,
            padx=27, pady=(0, 16),
            sticky="w"
        )

        ctk.CTkButton(
            header,
            text="← Dashboard",
            width=125,
            height=38,
            fg_color=CARD,
            hover_color=BORDER,
            text_color=WHITE,
            command=self.go_back
        ).grid(
            row=0, column=1,
            rowspan=2,
            padx=25, pady=15
        )

        self.build_statistics()
        self.build_content()

    # ---------------- STATISTICS ----------------

    def build_statistics(self):

        stats = ctk.CTkFrame(self, fg_color=BG)

        stats.grid(
            row=1, column=0,
            sticky="ew",
            padx=18, pady=(12, 5)
        )

        stats.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.total_value = self.create_stat_card(
            stats, 0, "TOTAL APPOINTMENTS", TEAL
        )

        self.scheduled_value = self.create_stat_card(
            stats, 1, "SCHEDULED", BLUE
        )

        self.progress_value = self.create_stat_card(
            stats, 2, "IN PROGRESS", ORANGE
        )

        self.completed_value = self.create_stat_card(
            stats, 3, "COMPLETED", TEAL
        )

    def create_stat_card(self, parent, column, title, color):

        card = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=13,
            border_width=1,
            border_color=BORDER
        )

        card.grid(
            row=0, column=column,
            sticky="ew",
            padx=5, pady=5
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 10, "bold"),
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=13, pady=(12, 3)
        )

        value = ctk.CTkLabel(
            card,
            text="0",
            font=("Segoe UI", 25, "bold"),
            text_color=color
        )

        value.pack(
            anchor="w",
            padx=13, pady=(0, 12)
        )

        return value

    # ---------------- CONTENT ----------------

    def build_content(self):

        content = ctk.CTkFrame(self, fg_color=BG)

        content.grid(
            row=2, column=0,
            sticky="nsew",
            padx=18, pady=12
        )

        content.grid_columnconfigure(0, weight=2)
        content.grid_columnconfigure(1, weight=3)
        content.grid_rowconfigure(0, weight=1)

        self.build_form(content)
        self.build_right_panel(content)

    # ---------------- APPOINTMENT FORM ----------------

    def build_form(self, parent):

        form = ctk.CTkScrollableFrame(
            parent,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )

        form.grid(
            row=0, column=0,
            sticky="nsew",
            padx=(0, 8), pady=4
        )

        ctk.CTkLabel(
            form,
            text="Appointment Details",
            font=("Segoe UI", 19, "bold"),
            text_color=WHITE
        ).pack(
            anchor="w",
            padx=18, pady=(18, 5)
        )

        ctk.CTkLabel(
            form,
            text="Enter patient and appointment information.",
            font=("Segoe UI", 11),
            text_color=MUTED,
            wraplength=320
        ).pack(
            anchor="w",
            padx=18, pady=(0, 12)
        )

        self.patient_combo = self.create_combo(form, "Patient")
        self.doctor_combo = self.create_combo(form, "Doctor")

        self.date_entry = self.create_entry(
            form, "Appointment Date (YYYY-MM-DD)"
        )

        self.time_entry = self.create_entry(
            form, "Appointment Time (HH:MM)"
        )

        self.reason_entry = self.create_entry(
            form, "Reason for Appointment"
        )

        self.status_combo = self.create_combo(
            form, "Appointment Status"
        )

        self.status_combo.configure(
            values=[
                "Scheduled",
                "In Progress",
                "Completed",
                "Cancelled"
            ]
        )

        self.status_combo.set("Scheduled")

        buttons = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        buttons.pack(
            fill="x",
            padx=12, pady=(15, 8)
        )

        buttons.grid_columnconfigure((0, 1), weight=1)

        button_data = [
            ("Book Appointment", TEAL, "#20A99C",
             self.add_appointment, 0, 0, "#071821"),

            ("Update Selected", "#315D86", "#25496C",
             self.update_appointment, 0, 1, WHITE),

            ("Cancel Appointment", "#542B3B", "#713347",
             self.cancel_appointment, 1, 0, "#FFDDE4"),

            ("Clear Form", "#26374D", "#344861",
             self.clear_form, 1, 1, WHITE)
        ]

        for text, fg, hover, command, row, col, text_color in button_data:

            ctk.CTkButton(
                buttons,
                text=text,
                height=39,
                fg_color=fg,
                hover_color=hover,
                text_color=text_color,
                font=("Segoe UI", 11, "bold"),
                command=command
            ).grid(
                row=row, column=col,
                sticky="ew",
                padx=4, pady=4
            )

        ctk.CTkLabel(
            form,
            text="Select an appointment to edit its details.",
            font=("Segoe UI", 10),
            text_color=MUTED,
            wraplength=300
        ).pack(
            anchor="w",
            padx=18, pady=(8, 18)
        )

    def create_entry(self, parent, label):

        wrapper = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        wrapper.pack(
            fill="x",
            padx=18, pady=5
        )

        ctk.CTkLabel(
            wrapper,
            text=label,
            font=("Segoe UI", 11, "bold"),
            text_color=MUTED
        ).pack(anchor="w", pady=(0, 4))

        entry = ctk.CTkEntry(
            wrapper,
            height=36,
            fg_color=INPUT_BG,
            border_color=BORDER,
            text_color=WHITE,
            placeholder_text=label
        )

        entry.pack(fill="x")

        return entry

    def create_combo(self, parent, label):

        wrapper = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        wrapper.pack(
            fill="x",
            padx=18, pady=5
        )

        ctk.CTkLabel(
            wrapper,
            text=label,
            font=("Segoe UI", 11, "bold"),
            text_color=MUTED
        ).pack(anchor="w", pady=(0, 4))

        combo = ctk.CTkComboBox(
            wrapper,
            height=36,
            values=["Loading..."],
            fg_color=INPUT_BG,
            border_color=BORDER,
            button_color="#26374D",
            button_hover_color="#344861",
            text_color=WHITE,
            dropdown_fg_color=CARD,
            dropdown_text_color=WHITE,
            state="readonly"
        )

        combo.pack(fill="x")

        return combo

    # ---------------- RIGHT PANEL ----------------

    def build_right_panel(self, parent):

        right = ctk.CTkFrame(
            parent,
            fg_color=BG
        )

        right.grid(
            row=0, column=1,
            sticky="nsew",
            padx=(8, 0), pady=4
        )

        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)
        right.grid_rowconfigure(3, weight=2)

        self.build_queue_section(right)
        self.build_appointments_section(right)

    # ---------------- TODAY QUEUE ----------------

    def build_queue_section(self, parent):

        panel = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )

        panel.grid(
            row=0, column=0,
            sticky="ew",
            pady=(0, 10)
        )

        panel.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=15, pady=(13, 5)
        )

        ctk.CTkLabel(
            header,
            text="Today's Patient Queue",
            font=("Segoe UI", 17, "bold"),
            text_color=WHITE
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="↻",
            width=35,
            height=30,
            fg_color="#26374D",
            hover_color="#344861",
            command=self.refresh_all
        ).pack(side="right")

        ctk.CTkLabel(
            panel,
            text=datetime.now().strftime("%A, %d %B %Y"),
            font=("Segoe UI", 10),
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=17, pady=(0, 7)
        )

        self.queue_frame = ctk.CTkScrollableFrame(
            panel,
            fg_color="transparent",
            height=190
        )

        self.queue_frame.pack(
            fill="x",
            padx=10, pady=(0, 10)
        )

    def load_queue(self):

        for widget in self.queue_frame.winfo_children():
            widget.destroy()

        connection = None

        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            today = datetime.now().strftime("%Y-%m-%d")

            cursor.execute("""
                SELECT
                    a.id,
                    p.name,
                    d.name,
                    a.appointment_time,
                    a.status
                FROM appointments a
                JOIN patients p ON a.patient_id = p.id
                JOIN doctors d ON a.doctor_id = d.id
                WHERE a.appointment_date = ?
                ORDER BY
                    CASE a.status
                        WHEN 'In Progress' THEN 1
                        WHEN 'Scheduled' THEN 2
                        WHEN 'Completed' THEN 3
                        WHEN 'Cancelled' THEN 4
                        ELSE 5
                    END,
                    a.appointment_time ASC
            """, (today,))

            rows = cursor.fetchall()

            if not rows:
                ctk.CTkLabel(
                    self.queue_frame,
                    text="No appointments scheduled for today.",
                    font=("Segoe UI", 12),
                    text_color=MUTED
                ).pack(pady=20)

                return

            for row in rows:
                self.create_queue_card(row)

        except sqlite3.Error as error:

            ctk.CTkLabel(
                self.queue_frame,
                text=f"Queue loading error: {error}",
                text_color=RED,
                wraplength=350
            ).pack(pady=15)

        finally:
            if connection:
                connection.close()

    def create_queue_card(self, row):

        appointment_id, patient, doctor, time, status = row

        card = ctk.CTkFrame(
            self.queue_frame,
            fg_color=SIDEBAR,
            corner_radius=10,
            border_width=1,
            border_color=BORDER
        )

        card.pack(fill="x", padx=3, pady=4)
        card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            card,
            text=time,
            font=("Segoe UI", 13, "bold"),
            text_color=TEAL
        ).grid(
            row=0, column=0,
            rowspan=2,
            padx=10, pady=9
        )

        ctk.CTkLabel(
            card,
            text=f"{patient}\nDr. {doctor}",
            font=("Segoe UI", 10),
            text_color=WHITE,
            justify="left",
            anchor="w"
        ).grid(
            row=0, column=1,
            sticky="w", pady=7
        )

        ctk.CTkLabel(
            card,
            text=status,
            font=("Segoe UI", 10, "bold"),
            text_color=self.get_status_color(status)
        ).grid(row=0, column=2, padx=9)

        if status == "Scheduled":

            ctk.CTkButton(
                card,
                text="Start",
                width=65,
                height=27,
                fg_color="#8A6429",
                hover_color="#A77A32",
                text_color=WHITE,
                command=lambda aid=appointment_id:
                    self.change_queue_status(aid, "In Progress")
            ).grid(
                row=1, column=2,
                padx=8, pady=(0, 8)
            )

        elif status == "In Progress":

            ctk.CTkButton(
                card,
                text="Complete",
                width=75,
                height=27,
                fg_color="#176D62",
                hover_color="#218879",
                text_color=WHITE,
                command=lambda aid=appointment_id:
                    self.change_queue_status(aid, "Completed")
            ).grid(
                row=1, column=2,
                padx=8, pady=(0, 8)
            )

    def get_status_color(self, status):

        return {
            "Scheduled": BLUE,
            "In Progress": ORANGE,
            "Completed": TEAL,
            "Cancelled": RED
        }.get(status, MUTED)

    # ---------------- QUEUE STATUS UPDATE ----------------

    def change_queue_status(self, appointment_id, new_status):

        if new_status not in ["In Progress", "Completed"]:
            return

        confirm = messagebox.askyesno(
            "Update Queue",
            f"Change appointment #{appointment_id} to {new_status}?"
        )

        if not confirm:
            return

        connection = None

        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT status
                FROM appointments
                WHERE id = ?
            """, (appointment_id,))

            result = cursor.fetchone()

            if result is None:
                messagebox.showwarning(
                    "Not Found",
                    "This appointment no longer exists."
                )
                return

            current_status = result[0]

            if current_status == "Cancelled":
                messagebox.showwarning(
                    "Cancelled Appointment",
                    "A cancelled appointment cannot enter the queue."
                )
                return

            if new_status == "In Progress" and current_status != "Scheduled":
                messagebox.showwarning(
                    "Invalid Status",
                    "Only scheduled appointments can be started."
                )
                return

            if new_status == "Completed" and current_status != "In Progress":
                messagebox.showwarning(
                    "Invalid Status",
                    "Start the appointment before completing it."
                )
                return

            cursor.execute("""
                UPDATE appointments
                SET status = ?
                WHERE id = ?
            """, (new_status, appointment_id))

            if cursor.rowcount == 0:
                messagebox.showwarning(
                    "Not Found",
                    "This appointment no longer exists."
                )
                return

            connection.commit()

            self.record_audit(
                "Appointment Status Changed",
                appointment_id,
                f"Status changed from {current_status} to {new_status}"
            )

            messagebox.showinfo(
                "Queue Updated",
                f"Appointment #{appointment_id} is now {new_status}."
            )

            self.refresh_all()

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                f"Could not update queue:\n{error}"
            )

        finally:
            if connection:
                connection.close()

    # ---------------- ALL APPOINTMENTS ----------------

    def build_appointments_section(self, parent):

        panel = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )

        panel.grid(
            row=3, column=0,
            sticky="nsew",
            pady=(5, 0)
        )

        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            panel,
            text="All Appointments",
            font=("Segoe UI", 18, "bold"),
            text_color=WHITE
        ).grid(
            row=0, column=0,
            sticky="w",
            padx=16, pady=(15, 8)
        )

        search_row = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        search_row.grid(
            row=1, column=0,
            sticky="ew",
            padx=12, pady=(0, 7)
        )

        search_row.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            search_row,
            height=36,
            placeholder_text="Search patient, doctor, date or status...",
            fg_color=INPUT_BG,
            border_color=BORDER,
            text_color=WHITE
        )

        self.search_entry.grid(
            row=0, column=0,
            sticky="ew",
            padx=(0, 7)
        )

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.load_appointments()
        )

        ctk.CTkButton(
            search_row,
            text="Refresh",
            width=75,
            height=36,
            fg_color="#26374D",
            hover_color="#344861",
            command=self.refresh_all
        ).grid(row=0, column=1)

        filter_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        filter_frame.grid(
            row=2, column=0,
            sticky="ew",
            padx=12, pady=(0, 7)
        )

        filter_frame.grid_columnconfigure(
            (0, 1, 2, 3), weight=1
        )

        self.filter_date = ctk.CTkEntry(
            filter_frame,
            height=33,
            placeholder_text="Date YYYY-MM-DD",
            fg_color=INPUT_BG,
            border_color=BORDER,
            text_color=WHITE
        )

        self.filter_date.grid(
            row=0, column=0,
            sticky="ew",
            padx=3, pady=3
        )

        self.filter_date.bind(
            "<KeyRelease>",
            lambda event: self.load_appointments()
        )

        self.filter_patient = ctk.CTkComboBox(
            filter_frame,
            height=33,
            values=["All Patients"],
            fg_color=INPUT_BG,
            border_color=BORDER,
            button_color="#26374D",
            button_hover_color="#344861",
            text_color=WHITE,
            dropdown_fg_color=CARD,
            dropdown_text_color=WHITE,
            state="readonly",
            command=lambda value: self.load_appointments()
        )

        self.filter_patient.grid(
            row=0, column=1,
            sticky="ew",
            padx=3, pady=3
        )

        self.filter_doctor = ctk.CTkComboBox(
            filter_frame,
            height=33,
            values=["All Doctors"],
            fg_color=INPUT_BG,
            border_color=BORDER,
            button_color="#26374D",
            button_hover_color="#344861",
            text_color=WHITE,
            dropdown_fg_color=CARD,
            dropdown_text_color=WHITE,
            state="readonly",
            command=lambda value: self.load_appointments()
        )

        self.filter_doctor.grid(
            row=0, column=2,
            sticky="ew",
            padx=3, pady=3
        )

        self.filter_status = ctk.CTkComboBox(
            filter_frame,
            height=33,
            values=[
                "All Statuses",
                "Scheduled",
                "In Progress",
                "Completed",
                "Cancelled"
            ],
            fg_color=INPUT_BG,
            border_color=BORDER,
            button_color="#26374D",
            button_hover_color="#344861",
            text_color=WHITE,
            dropdown_fg_color=CARD,
            dropdown_text_color=WHITE,
            state="readonly",
            command=lambda value: self.load_appointments()
        )

        self.filter_status.grid(
            row=0, column=3,
            sticky="ew",
            padx=3, pady=3
        )

        self.filter_patient.set("All Patients")
        self.filter_doctor.set("All Doctors")
        self.filter_status.set("All Statuses")

        filter_actions = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        filter_actions.grid(
            row=2, column=0,
            sticky="e",
            padx=12, pady=(38, 4)
        )

        self.results_label = ctk.CTkLabel(
            panel,
            text="Showing 0 appointments",
            font=("Segoe UI", 10, "bold"),
            text_color=TEAL
        )

        self.results_label.grid(
            row=2, column=0,
            sticky="w",
            padx=16, pady=(38, 4)
        )

        ctk.CTkButton(
            filter_actions,
            text="Clear Filters",
            width=105,
            height=29,
            fg_color="#542B3B",
            hover_color="#713347",
            text_color=WHITE,
            command=self.clear_filters
        ).pack(side="right")

        self.appointments_frame = ctk.CTkScrollableFrame(
            panel,
            fg_color="transparent",
            scrollbar_button_color="#344861",
            scrollbar_button_hover_color=TEAL
        )

        self.appointments_frame.grid(
            row=3, column=0,
            sticky="nsew",
            padx=10, pady=(0, 10)
        )

    # ---------------- LOAD PATIENTS ----------------

    def load_patients(self):

        connection = None

        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT id, name
                FROM patients
                ORDER BY name
            """)

            rows = cursor.fetchall()

            self.patient_options = {
                f"{name} (ID: {patient_id})": patient_id
                for patient_id, name in rows
            }

            values = list(self.patient_options.keys())

            if not values:
                values = ["No patients found"]

            self.patient_combo.configure(values=values)
            self.patient_combo.set(values[0])

            if hasattr(self, "filter_patient"):
                filter_values = ["All Patients"] + [
                    name for name in sorted(
                        set(row[1] for row in rows)
                    )
                ]

                current = self.filter_patient.get()

                self.filter_patient.configure(values=filter_values)

                if current in filter_values:
                    self.filter_patient.set(current)
                else:
                    self.filter_patient.set("All Patients")

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                f"Could not load patients:\n{error}"
            )

        finally:
            if connection:
                connection.close()

    # ---------------- LOAD DOCTORS ----------------

    def load_doctors(self):

        connection = None

        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT id, name, specialization
                FROM doctors
                ORDER BY name
            """)

            rows = cursor.fetchall()

            self.doctor_options = {
                f"{name} - {specialization} (ID: {doctor_id})": doctor_id
                for doctor_id, name, specialization in rows
            }

            values = list(self.doctor_options.keys())

            if not values:
                values = ["No doctors found"]

            self.doctor_combo.configure(values=values)
            self.doctor_combo.set(values[0])

            if hasattr(self, "filter_doctor"):
                filter_values = ["All Doctors"] + [
                    name for name in sorted(
                        set(row[1] for row in rows)
                    )
                ]

                current = self.filter_doctor.get()

                self.filter_doctor.configure(values=filter_values)

                if current in filter_values:
                    self.filter_doctor.set(current)
                else:
                    self.filter_doctor.set("All Doctors")

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                f"Could not load doctors:\n{error}"
            )

        finally:
            if connection:
                connection.close()

    # ---------------- FORM VALIDATION ----------------

    def get_form_data(self):

        patient_label = self.patient_combo.get()
        doctor_label = self.doctor_combo.get()

        if patient_label not in self.patient_options:
            messagebox.showwarning(
                "Missing Patient",
                "Please register and select a patient first."
            )
            return None

        if doctor_label not in self.doctor_options:
            messagebox.showwarning(
                "Missing Doctor",
                "Please register and select a doctor first."
            )
            return None

        appointment_date = self.date_entry.get().strip()
        appointment_time = self.time_entry.get().strip()
        reason = self.reason_entry.get().strip()
        status = self.status_combo.get().strip()

        try:
            datetime.strptime(appointment_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Enter date as YYYY-MM-DD. Example: 2026-12-05."
            )
            return None

        try:
            datetime.strptime(appointment_time, "%H:%M")
        except ValueError:
            messagebox.showwarning(
                "Invalid Time",
                "Enter time as HH:MM. Example: 14:30."
            )
            return None

        allowed_statuses = [
            "Scheduled",
            "In Progress",
            "Completed",
            "Cancelled"
        ]

        if status not in allowed_statuses:
            messagebox.showwarning(
                "Invalid Status",
                "Please select a valid appointment status."
            )
            return None

        return (
            self.patient_options[patient_label],
            self.doctor_options[doctor_label],
            appointment_date,
            appointment_time,
            reason,
            status
        )

    # ---------------- CONFLICT CHECK ----------------

    def has_appointment_conflict(self, data, exclude_id=None):

        patient_id, doctor_id, appointment_date, appointment_time, reason, status = data

        if status == "Cancelled":
            return False

        connection = None

        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            query = """
                SELECT id
                FROM appointments
                WHERE doctor_id = ?
                AND appointment_date = ?
                AND appointment_time = ?
                AND status != 'Cancelled'
            """

            parameters = [
                doctor_id,
                appointment_date,
                appointment_time
            ]

            if exclude_id is not None:
                query += " AND id != ?"
                parameters.append(exclude_id)

            cursor.execute(query, parameters)

            return cursor.fetchone() is not None

        finally:
            if connection:
                connection.close()

    # ---------------- ADD APPOINTMENT ----------------

    def add_appointment(self):

        data = self.get_form_data()

        if data is None:
            return

        if self.has_appointment_conflict(data):
            messagebox.showwarning(
                "Appointment Conflict",
                "This doctor already has an appointment at this date and time."
            )
            return

        connection = None

        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO appointments (
                    patient_id,
                    doctor_id,
                    appointment_date,
                    appointment_time,
                    reason,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, data)

            appointment_id = cursor.lastrowid

            connection.commit()

            self.record_audit(
                "Appointment Booked",
                appointment_id,
                "New appointment booked successfully"
            )

            messagebox.showinfo(
                "Success",
                "Appointment booked successfully!"
            )

            self.clear_form()
            self.refresh_all()

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not book appointment:\n{error}"
            )

        finally:
            if connection:
                connection.close()

    # ---------------- UPDATE APPOINTMENT ----------------

    def update_appointment(self):

        if self.selected_appointment_id is None:
            messagebox.showwarning(
                "Select Appointment",
                "Please select an appointment from the list first."
            )
            return

        data = self.get_form_data()

        if data is None:
            return

        if self.has_appointment_conflict(
            data,
            exclude_id=self.selected_appointment_id
        ):
            messagebox.showwarning(
                "Appointment Conflict",
                "This doctor already has another appointment at this date and time."
            )
            return

        connection = None

        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE appointments
                SET patient_id = ?,
                    doctor_id = ?,
                    appointment_date = ?,
                    appointment_time = ?,
                    reason = ?,
                    status = ?
                WHERE id = ?
            """, data + (self.selected_appointment_id,))

            if cursor.rowcount == 0:
                messagebox.showwarning(
                    "Not Found",
                    "This appointment no longer exists."
                )
                return

            connection.commit()

            self.record_audit(
                "Appointment Updated",
                self.selected_appointment_id,
                "Appointment details updated successfully"
            )

            messagebox.showinfo(
                "Success",
                "Appointment updated successfully!"
            )

            self.clear_form()
            self.refresh_all()

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not update appointment:\n{error}"
            )

        finally:
            if connection:
                connection.close()

    # ---------------- CANCEL APPOINTMENT ----------------

    def cancel_appointment(self):

        if self.selected_appointment_id is None:
            messagebox.showwarning(
                "Select Appointment",
                "Please select an appointment from the list first."
            )
            return

        confirm = messagebox.askyesno(
            "Cancel Appointment",
            "Are you sure you want to cancel this appointment?"
        )

        if not confirm:
            return

        connection = None

        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE appointments
                SET status = 'Cancelled'
                WHERE id = ?
                AND status != 'Cancelled'
            """, (self.selected_appointment_id,))

            if cursor.rowcount == 0:
                messagebox.showwarning(
                    "Not Found",
                    "This appointment does not exist or is already cancelled."
                )
                return

            connection.commit()

            self.record_audit(
                "Appointment Cancelled",
                self.selected_appointment_id,
                "Appointment cancelled successfully"
            )

            messagebox.showinfo(
                "Cancelled",
                "Appointment cancelled successfully."
            )

            self.clear_form()
            self.refresh_all()

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not cancel appointment:\n{error}"
            )

        finally:
            if connection:
                connection.close()

    # ---------------- CLEAR FILTERS ----------------

    def clear_filters(self):

        self.search_entry.delete(0, "end")
        self.filter_date.delete(0, "end")

        self.filter_patient.set("All Patients")
        self.filter_doctor.set("All Doctors")
        self.filter_status.set("All Statuses")

        self.load_appointments()

    # ---------------- LOAD ALL APPOINTMENTS ----------------

    def load_appointments(self):

        if not hasattr(self, "appointments_frame"):
            return

        for widget in self.appointments_frame.winfo_children():
            widget.destroy()

        search_text = self.search_entry.get().strip().lower()
        date_filter = self.filter_date.get().strip()

        patient_filter = self.filter_patient.get()
        doctor_filter = self.filter_doctor.get()
        status_filter = self.filter_status.get()

        connection = None

        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    a.id,
                    p.name,
                    d.name,
                    d.specialization,
                    a.appointment_date,
                    a.appointment_time,
                    COALESCE(a.reason, ''),
                    a.status
                FROM appointments a
                JOIN patients p ON a.patient_id = p.id
                JOIN doctors d ON a.doctor_id = d.id
                ORDER BY
                    a.appointment_date DESC,
                    a.appointment_time DESC
            """)

            rows = cursor.fetchall()

            self.update_statistics(rows)

            filtered_rows = []

            for row in rows:

                (
                    appointment_id,
                    patient_name,
                    doctor_name,
                    specialization,
                    appointment_date,
                    appointment_time,
                    reason,
                    status
                ) = row

                if search_text:
                    searchable = " ".join(
                        str(value).lower() for value in row
                    )

                    if search_text not in searchable:
                        continue

                if date_filter and date_filter not in appointment_date:
                    continue

                if (
                    patient_filter != "All Patients"
                    and patient_name != patient_filter
                ):
                    continue

                if (
                    doctor_filter != "All Doctors"
                    and doctor_name != doctor_filter
                ):
                    continue

                if (
                    status_filter != "All Statuses"
                    and status != status_filter
                ):
                    continue

                filtered_rows.append(row)

            self.results_label.configure(
                text=f"Showing {len(filtered_rows)} of {len(rows)} appointments"
            )

            if not filtered_rows:

                ctk.CTkLabel(
                    self.appointments_frame,
                    text="No appointments found. Try changing the filters.",
                    font=("Segoe UI", 12),
                    text_color=MUTED
                ).pack(pady=25)

                return

            for row in filtered_rows:
                self.create_appointment_card(row)

        except sqlite3.Error as error:

            ctk.CTkLabel(
                self.appointments_frame,
                text=f"Could not load appointments: {error}",
                text_color=RED,
                wraplength=350
            ).pack(pady=20)

        finally:
            if connection:
                connection.close()

    # ---------------- STATISTICS UPDATE ----------------

    def update_statistics(self, rows):

        self.total_value.configure(text=str(len(rows)))

        self.scheduled_value.configure(
            text=str(sum(1 for row in rows if row[7] == "Scheduled"))
        )

        self.progress_value.configure(
            text=str(sum(1 for row in rows if row[7] == "In Progress"))
        )

        self.completed_value.configure(
            text=str(sum(1 for row in rows if row[7] == "Completed"))
        )

    # ---------------- APPOINTMENT CARD ----------------

    def create_appointment_card(self, row):

        (
            appointment_id,
            patient_name,
            doctor_name,
            specialization,
            appointment_date,
            appointment_time,
            reason,
            status
        ) = row

        card = ctk.CTkFrame(
            self.appointments_frame,
            fg_color=SIDEBAR,
            corner_radius=11,
            border_width=1,
            border_color=BORDER
        )

        card.pack(fill="x", padx=4, pady=5)

        top = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        top.pack(
            fill="x",
            padx=12, pady=(10, 4)
        )

        top.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top,
            text=f"Appointment #{appointment_id}",
            font=("Segoe UI", 13, "bold"),
            text_color=WHITE
        ).grid(
            row=0, column=0,
            sticky="w"
        )

        ctk.CTkLabel(
            top,
            text=status,
            font=("Segoe UI", 10, "bold"),
            text_color=self.get_status_color(status)
        ).grid(
            row=0, column=1,
            sticky="e"
        )

        details = (
            f"Patient: {patient_name}\n"
            f"Doctor: {doctor_name} ({specialization})\n"
            f"Date: {appointment_date}    Time: {appointment_time}\n"
            f"Reason: {reason or 'Not specified'}"
        )

        ctk.CTkLabel(
            card,
            text=details,
            font=("Segoe UI", 10),
            text_color=MUTED,
            justify="left",
            anchor="w",
            wraplength=430
        ).pack(
            fill="x",
            padx=12, pady=(0, 8)
        )

        ctk.CTkButton(
            card,
            text="Select to Edit",
            height=29,
            width=115,
            fg_color="#26374D",
            hover_color="#344861",
            text_color=WHITE,
            command=lambda appointment=row:
                self.select_appointment(appointment)
        ).pack(
            anchor="e",
            padx=12, pady=(0, 10)
        )

    # ---------------- SELECT APPOINTMENT ----------------

    def select_appointment(self, row):

        (
            appointment_id,
            patient_name,
            doctor_name,
            specialization,
            appointment_date,
            appointment_time,
            reason,
            status
        ) = row

        connection = None

        try:
            connection = self.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT patient_id, doctor_id
                FROM appointments
                WHERE id = ?
            """, (appointment_id,))

            ids = cursor.fetchone()

            if ids is None:
                messagebox.showwarning(
                    "Not Found",
                    "This appointment no longer exists."
                )
                self.refresh_all()
                return

            patient_id, doctor_id = ids

            self.selected_appointment_id = appointment_id

            for label, item_id in self.patient_options.items():
                if item_id == patient_id:
                    self.patient_combo.set(label)
                    break

            for label, item_id in self.doctor_options.items():
                if item_id == doctor_id:
                    self.doctor_combo.set(label)
                    break

            self.date_entry.delete(0, "end")
            self.date_entry.insert(0, appointment_date)

            self.time_entry.delete(0, "end")
            self.time_entry.insert(0, appointment_time)

            self.reason_entry.delete(0, "end")
            self.reason_entry.insert(0, reason)

            self.status_combo.set(status)

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not select appointment:\n{error}"
            )

        finally:
            if connection:
                connection.close()

    # ---------------- CLEAR FORM ----------------

    def clear_form(self):

        self.selected_appointment_id = None

        self.date_entry.delete(0, "end")
        self.time_entry.delete(0, "end")
        self.reason_entry.delete(0, "end")

        self.status_combo.set("Scheduled")

        if self.patient_options:
            self.patient_combo.set(next(iter(self.patient_options)))
        else:
            self.patient_combo.set("No patients found")

        if self.doctor_options:
            self.doctor_combo.set(next(iter(self.doctor_options)))
        else:
            self.doctor_combo.set("No doctors found")

    # ---------------- REFRESH ----------------

    def refresh_all(self):

        self.load_patients()
        self.load_doctors()
        self.load_appointments()
        self.load_queue()

        print("Appointment and queue data refreshed.")

    # ---------------- NAVIGATION ----------------

    def go_back(self):

        if hasattr(self.master_app, "show_dashboard"):
            self.master_app.show_dashboard(self.role)
