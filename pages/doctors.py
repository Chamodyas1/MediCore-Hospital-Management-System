
import customtkinter as ctk
import sqlite3
import os
import re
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


class DoctorsPage(ctk.CTkFrame):

    def __init__(self, app, role):
        super().__init__(app, fg_color=BG)

        self.app = app
        self.role = role
        self.selected_doctor_id = None
        self.doctor_cards = []

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.create_header()
        self.create_content()
        self.load_doctors()

    # ---------------- AUDIT LOG ----------------

    def get_actor(self):
        return (
            getattr(self.app, "current_username", None)
            or self.role
        )

    # ---------------- HEADER ----------------

    def create_header(self):
        header = ctk.CTkFrame(
            self, fg_color=SIDEBAR, corner_radius=15
        )
        header.grid(
            row=0, column=0, sticky="ew",
            padx=25, pady=(25, 15)
        )
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Doctor Management",
            font=("Arial", 27, "bold"),
            text_color=WHITE
        ).grid(row=0, column=0, sticky="w", padx=22, pady=20)

        ctk.CTkButton(
            header,
            text="Back to Dashboard",
            command=self.go_dashboard,
            fg_color=CARD,
            hover_color=BORDER,
            text_color=WHITE,
            height=38,
            corner_radius=9
        ).grid(row=0, column=1, padx=22, pady=15)

    # ---------------- CONTENT ----------------

    def create_content(self):
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(
            row=1, column=0, sticky="nsew",
            padx=25, pady=(0, 25)
        )
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(1, weight=1)

        form = ctk.CTkFrame(
            content,
            fg_color=CARD,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )
        form.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        form.grid_columnconfigure((0, 1, 2), weight=1)

        self.form_title = ctk.CTkLabel(
            form,
            text="Register New Doctor",
            font=("Arial", 20, "bold"),
            text_color=TEAL
        )
        self.form_title.grid(
            row=0, column=0, columnspan=3,
            sticky="w", padx=20, pady=(18, 10)
        )

        entry_style = {
            "height": 40,
            "corner_radius": 8,
            "fg_color": SIDEBAR,
            "border_color": BORDER,
            "text_color": WHITE,
            "placeholder_text_color": MUTED
        }

        self.name_entry = ctk.CTkEntry(
            form, placeholder_text="Doctor Name", **entry_style
        )
        self.name_entry.grid(
            row=1, column=0, padx=10, pady=9, sticky="ew"
        )

        self.specialization_entry = ctk.CTkEntry(
            form, placeholder_text="Specialization", **entry_style
        )
        self.specialization_entry.grid(
            row=1, column=1, padx=10, pady=9, sticky="ew"
        )

        self.phone_entry = ctk.CTkEntry(
            form, placeholder_text="Phone Number", **entry_style
        )
        self.phone_entry.grid(
            row=1, column=2, padx=10, pady=9, sticky="ew"
        )

        self.email_entry = ctk.CTkEntry(
            form, placeholder_text="Email Address", **entry_style
        )
        self.email_entry.grid(
            row=2, column=0, padx=10, pady=9, sticky="ew"
        )

        self.gender_entry = ctk.CTkComboBox(
            form,
            values=["Male", "Female", "Other"],
            height=40,
            corner_radius=8,
            fg_color=SIDEBAR,
            border_color=BORDER,
            button_color=TEAL,
            button_hover_color="#20A99D",
            text_color=WHITE,
            dropdown_fg_color=SIDEBAR,
            dropdown_text_color=WHITE
        )
        self.gender_entry.set("Male")
        self.gender_entry.grid(
            row=2, column=1, padx=10, pady=9, sticky="ew"
        )

        self.days_entry = ctk.CTkEntry(
            form, placeholder_text="Available Days", **entry_style
        )
        self.days_entry.grid(
            row=2, column=2, padx=10, pady=9, sticky="ew"
        )

        self.message_label = ctk.CTkLabel(
            form, text="", text_color=RED,
            font=("Arial", 12)
        )
        self.message_label.grid(
            row=3, column=0, columnspan=3, pady=(5, 0)
        )

        buttons = ctk.CTkFrame(form, fg_color="transparent")
        buttons.grid(
            row=4, column=0, columnspan=3,
            sticky="ew", padx=10, pady=(8, 18)
        )
        buttons.grid_columnconfigure((0, 1, 2), weight=1)

        self.save_button = ctk.CTkButton(
            buttons,
            text="Add Doctor",
            command=self.save_doctor,
            fg_color=TEAL,
            hover_color="#20A99D",
            text_color="#0D1726",
            font=("Arial", 13, "bold"),
            height=40,
            corner_radius=9
        )
        self.save_button.grid(
            row=0, column=0, padx=5, sticky="ew"
        )

        ctk.CTkButton(
            buttons,
            text="Clear Form",
            command=self.clear_form,
            fg_color="#35465D",
            hover_color=BORDER,
            text_color=WHITE,
            height=40,
            corner_radius=9
        ).grid(row=0, column=1, padx=5, sticky="ew")

        ctk.CTkButton(
            buttons,
            text="Delete Selected",
            command=self.delete_doctor,
            fg_color=RED,
            hover_color="#C74760",
            text_color=WHITE,
            height=40,
            corner_radius=9
        ).grid(row=0, column=2, padx=5, sticky="ew")

        # ---------------- DOCTOR RECORDS ----------------

        records = ctk.CTkFrame(
            content,
            fg_color=CARD,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )
        records.grid(row=1, column=0, sticky="nsew")
        records.grid_columnconfigure(0, weight=1)
        records.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            records,
            text="Registered Doctors",
            font=("Arial", 20, "bold"),
            text_color=WHITE
        ).grid(
            row=0, column=0, sticky="w",
            padx=20, pady=(18, 10)
        )

        search_row = ctk.CTkFrame(
            records, fg_color="transparent"
        )
        search_row.grid(
            row=1, column=0, sticky="ew",
            padx=20, pady=(0, 10)
        )
        search_row.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            search_row,
            placeholder_text="Search by name, specialization, phone or email...",
            height=40,
            fg_color=SIDEBAR,
            border_color=BORDER,
            text_color=WHITE,
            placeholder_text_color=MUTED,
            corner_radius=9
        )
        self.search_entry.grid(
            row=0, column=0, sticky="ew", padx=(0, 8)
        )
        self.search_entry.bind(
            "<KeyRelease>", self.search_doctors
        )

        ctk.CTkButton(
            search_row,
            text="Refresh",
            command=lambda: self.load_doctors(clear_search=True),
            width=100,
            height=40,
            fg_color=TEAL,
            hover_color="#20A99D",
            text_color="#0D1726"
        ).grid(row=0, column=1)

        # ---------------- ADVANCED FILTERS ----------------

        filter_row = ctk.CTkFrame(
            records, fg_color="transparent"
        )
        filter_row.grid(
            row=2, column=0, sticky="ew",
            padx=20, pady=(0, 10)
        )

        filter_row.grid_columnconfigure(
            (0, 1, 2), weight=1
        )

        self.gender_filter = ctk.CTkOptionMenu(
            filter_row,
            values=["All Genders", "Male", "Female", "Other"],
            fg_color=SIDEBAR,
            button_color=TEAL,
            button_hover_color="#20A99D",
            text_color=WHITE,
            height=35,
            command=lambda value: self.apply_filters()
        )
        self.gender_filter.set("All Genders")
        self.gender_filter.grid(
            row=0, column=0, padx=(0, 5), sticky="ew"
        )

        self.specialization_filter = ctk.CTkOptionMenu(
            filter_row,
            values=["All Specializations"],
            fg_color=SIDEBAR,
            button_color=TEAL,
            button_hover_color="#20A99D",
            text_color=WHITE,
            height=35,
            command=lambda value: self.apply_filters()
        )
        self.specialization_filter.set("All Specializations")
        self.specialization_filter.grid(
            row=0, column=1, padx=5, sticky="ew"
        )

        self.day_filter = ctk.CTkOptionMenu(
            filter_row,
            values=[
                "All Days", "Monday", "Tuesday",
                "Wednesday", "Thursday", "Friday",
                "Saturday", "Sunday"
            ],
            fg_color=SIDEBAR,
            button_color=TEAL,
            button_hover_color="#20A99D",
            text_color=WHITE,
            height=35,
            command=lambda value: self.apply_filters()
        )
        self.day_filter.set("All Days")
        self.day_filter.grid(
            row=0, column=2, padx=(5, 0), sticky="ew"
        )

        ctk.CTkButton(
            filter_row,
            text="↻ Clear Filters",
            command=self.clear_filters,
            height=32,
            fg_color="#35465D",
            hover_color=BORDER,
            text_color=WHITE
        ).grid(
            row=1, column=0, columnspan=3,
            sticky="ew", pady=(8, 0)
        )

        self.doctor_count_label = ctk.CTkLabel(
            records,
            text="Total Doctors: 0",
            text_color=MUTED,
            font=("Arial", 12)
        )
        self.doctor_count_label.grid(
            row=3, column=0, sticky="nw",
            padx=20, pady=(0, 5)
        )

        self.doctor_list = ctk.CTkScrollableFrame(
            records,
            fg_color="transparent",
            scrollbar_button_color=BORDER,
            scrollbar_button_hover_color=TEAL
        )
        self.doctor_list.grid(
            row=4, column=0, sticky="nsew",
            padx=15, pady=(0, 15)
        )
        records.grid_rowconfigure(4, weight=1)

    # ---------------- DATABASE ----------------

    def get_doctors(self):
        connection = sqlite3.connect(DB_PATH)
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id, name, specialization, phone,
                       email, gender, available_days
                FROM doctors
                ORDER BY id DESC
            """)
            return cursor.fetchall()
        finally:
            connection.close()

    # ---------------- SAVE DOCTOR ----------------

    def save_doctor(self):
        name = self.name_entry.get().strip()
        specialization = self.specialization_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        gender = self.gender_entry.get().strip()
        available_days = self.days_entry.get().strip()

        if not name or not specialization or not phone:
            self.show_message(
                "Name, specialization and phone are required.", RED
            )
            return

        phone_digits = re.sub(r"\D", "", phone)

        if (
            not re.fullmatch(r"[0-9+()\-\s]+", phone)
            or not 7 <= len(phone_digits) <= 15
        ):
            self.show_message(
                "Enter a valid phone number (7-15 digits).", RED
            )
            return

        if email and not re.fullmatch(
            r"[^\s@]+@[^\s@]+\.[^\s@]+", email
        ):
            self.show_message("Enter a valid email address.", RED)
            return

        if gender not in ["Male", "Female", "Other"]:
            self.show_message("Please select a valid gender.", RED)
            return

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            if self.selected_doctor_id is None:
                cursor.execute("""
                    INSERT INTO doctors
                    (name, specialization, phone, email, gender, available_days)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    name, specialization, phone, email, gender,
                    available_days
                ))

                doctor_id = cursor.lastrowid
                action = "Doctor Added"
                details = "New doctor record created"
                message = "Doctor added successfully!"

            else:
                doctor_id = self.selected_doctor_id

                cursor.execute("""
                    UPDATE doctors
                    SET name = ?, specialization = ?, phone = ?,
                        email = ?, gender = ?, available_days = ?
                    WHERE id = ?
                """, (
                    name, specialization, phone, email, gender,
                    available_days, doctor_id
                ))

                action = "Doctor Updated"
                details = "Doctor record updated"
                message = "Doctor updated successfully!"

            connection.commit()

            # Audit Log
            log_action(
                self.get_actor(),
                self.role,
                action,
                "Doctor",
                doctor_id,
                details
            )

            self.clear_form()
            self.load_doctors()
            self.show_message(message, TEAL)

        except sqlite3.Error as error:
            self.show_message(
                "Database error. Check the database file.", RED
            )
            print("Save doctor error:", error)

        except Exception as error:
            self.show_message(
                "An error occurred while saving the doctor.", RED
            )
            print("Doctor audit/save error:", error)

        finally:
            if connection is not None:
                connection.close()

    # ---------------- FILTERING ----------------

    def update_specialization_options(self, doctors):
        specializations = sorted({
            doctor[2].strip()
            for doctor in doctors
            if doctor[2] and doctor[2].strip()
        })

        current = self.specialization_filter.get()

        options = ["All Specializations"] + specializations

        self.specialization_filter.configure(values=options)

        if current in options:
            self.specialization_filter.set(current)
        else:
            self.specialization_filter.set("All Specializations")

    def apply_filters(self):
        query = self.search_entry.get().strip().lower()
        gender = self.gender_filter.get()
        specialization = self.specialization_filter.get()
        day = self.day_filter.get()

        try:
            doctors = self.get_doctors()
            self.update_specialization_options(doctors)

            filtered = []

            for doctor in doctors:
                (
                    doctor_id, name, spec, phone,
                    email, doctor_gender, days
                ) = doctor

                searchable = " ".join(
                    str(value or "") for value in doctor
                ).lower()

                if query and query not in searchable:
                    continue

                if (
                    gender != "All Genders"
                    and (doctor_gender or "") != gender
                ):
                    continue

                if (
                    specialization != "All Specializations"
                    and (spec or "").strip() != specialization
                ):
                    continue

                if day != "All Days":
                    available_days = (days or "").lower()

                    if day.lower() not in available_days:
                        continue

                filtered.append(doctor)

            self.display_doctors(filtered)

            self.doctor_count_label.configure(
                text=f"Showing: {len(filtered)} of {len(doctors)} doctors"
            )

        except sqlite3.Error as error:
            self.show_message("Filter failed. Check database.", RED)
            print("Filter doctors error:", error)

    def clear_filters(self):
        self.search_entry.delete(0, "end")
        self.gender_filter.set("All Genders")
        self.specialization_filter.set("All Specializations")
        self.day_filter.set("All Days")
        self.load_doctors()

    # ---------------- LOAD DOCTORS ----------------

    def load_doctors(self, clear_search=False):
        try:
            if clear_search:
                self.search_entry.delete(0, "end")
                self.gender_filter.set("All Genders")
                self.specialization_filter.set("All Specializations")
                self.day_filter.set("All Days")

            doctors = self.get_doctors()

            self.update_specialization_options(doctors)

            self.display_doctors(doctors)

            self.doctor_count_label.configure(
                text=f"Total Doctors: {len(doctors)}"
            )

        except sqlite3.Error as error:
            self.show_message(
                "Unable to load doctors. Check database.", RED
            )
            print("Load doctors error:", error)

    # ---------------- DISPLAY DOCTORS ----------------

    def display_doctors(self, doctors):
        for widget in self.doctor_list.winfo_children():
            widget.destroy()

        self.doctor_cards = []

        if not doctors:
            ctk.CTkLabel(
                self.doctor_list,
                text="No doctors found.",
                text_color=MUTED,
                font=("Arial", 14)
            ).pack(pady=30)
            return

        for doctor in doctors:
            (
                doctor_id, name, specialization,
                phone, email, gender, days
            ) = doctor

            card = ctk.CTkFrame(
                self.doctor_list,
                fg_color=SIDEBAR,
                corner_radius=12,
                border_width=1,
                border_color=BORDER
            )
            card.pack(fill="x", padx=5, pady=6)
            card.grid_columnconfigure(0, weight=1)

            details = (
                f"ID: {doctor_id}   |   {specialization}\n"
                f"Phone: {phone or 'Not provided'}   |   "
                f"Gender: {gender or 'Not provided'}\n"
                f"Email: {email or 'Not provided'}   |   "
                f"Available: {days or 'Not specified'}"
            )

            ctk.CTkLabel(
                card,
                text=name,
                font=("Arial", 16, "bold"),
                text_color=TEAL,
                anchor="w"
            ).grid(
                row=0, column=0, sticky="ew",
                padx=15, pady=(12, 2)
            )

            ctk.CTkLabel(
                card,
                text=details,
                font=("Arial", 12),
                text_color=WHITE,
                justify="left",
                anchor="w"
            ).grid(
                row=1, column=0, sticky="ew",
                padx=15, pady=(2, 12)
            )

            ctk.CTkButton(
                card,
                text="Edit",
                width=75,
                height=32,
                fg_color=TEAL,
                hover_color="#20A99D",
                text_color="#0D1726",
                command=lambda item=doctor: self.select_doctor(item)
            ).grid(
                row=0, column=1, padx=(5, 12), pady=10
            )

            ctk.CTkButton(
                card,
                text="Select",
                width=75,
                height=32,
                fg_color="#35465D",
                hover_color=BORDER,
                text_color=WHITE,
                command=lambda item=doctor: self.select_doctor(item)
            ).grid(
                row=1, column=1, padx=(5, 12), pady=10
            )

            self.doctor_cards.append(card)

    # ---------------- SEARCH ----------------

    def search_doctors(self, event=None):
        self.apply_filters()

    # ---------------- SELECT DOCTOR ----------------

    def select_doctor(self, doctor):
        (
            doctor_id, name, specialization, phone,
            email, gender, days
        ) = doctor

        self.selected_doctor_id = doctor_id

        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, name or "")

        self.specialization_entry.delete(0, "end")
        self.specialization_entry.insert(0, specialization or "")

        self.phone_entry.delete(0, "end")
        self.phone_entry.insert(0, phone or "")

        self.email_entry.delete(0, "end")
        self.email_entry.insert(0, email or "")

        self.gender_entry.set(
            gender if gender in ["Male", "Female", "Other"] else "Male"
        )

        self.days_entry.delete(0, "end")
        self.days_entry.insert(0, days or "")

        self.form_title.configure(text=f"Edit Doctor #{doctor_id}")
        self.save_button.configure(text="Update Doctor")

        self.show_message(
            "Doctor selected. Edit details and click Update Doctor.",
            TEAL
        )

    # ---------------- DELETE DOCTOR ----------------

    def delete_doctor(self):
        if self.selected_doctor_id is None:
            self.show_message(
                "Select a doctor using Edit or Select first.", RED
            )
            return

        doctor_id = self.selected_doctor_id

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute(
                "SELECT COUNT(*) FROM appointments WHERE doctor_id = ?",
                (doctor_id,)
            )
            appointment_count = cursor.fetchone()[0]

            if appointment_count > 0:
                self.show_message(
                    "This doctor has appointments. Cancel or reassign those appointments before deleting.",
                    RED
                )

                messagebox.showwarning(
                    "Cannot Delete Doctor",
                    "This doctor has appointment records.\n\n"
                    "To protect appointment history, this doctor cannot be deleted."
                )
                return

            if not messagebox.askyesno(
                "Confirm Delete",
                "Are you sure you want to delete this doctor?"
            ):
                return

            cursor.execute(
                "DELETE FROM doctors WHERE id = ?",
                (doctor_id,)
            )

            if cursor.rowcount == 0:
                self.show_message("Doctor record not found.", RED)
                return

            connection.commit()

            # Audit Log
            log_action(
                self.get_actor(),
                self.role,
                "Doctor Deleted",
                "Doctor",
                doctor_id,
                "Doctor record deleted"
            )

            self.clear_form()
            self.load_doctors()
            self.show_message("Doctor deleted successfully.", TEAL)

        except sqlite3.Error as error:
            self.show_message(
                "Could not delete doctor. Check related records.", RED
            )
            print("Delete doctor error:", error)

        except Exception as error:
            self.show_message(
                "An error occurred while deleting the doctor.", RED
            )
            print("Doctor audit/delete error:", error)

        finally:
            if connection is not None:
                connection.close()

    # ---------------- CLEAR FORM ----------------

    def clear_form(self):
        self.selected_doctor_id = None

        self.name_entry.delete(0, "end")
        self.specialization_entry.delete(0, "end")
        self.phone_entry.delete(0, "end")
        self.email_entry.delete(0, "end")
        self.gender_entry.set("Male")
        self.days_entry.delete(0, "end")

        self.form_title.configure(text="Register New Doctor")
        self.save_button.configure(text="Add Doctor")
        self.show_message("", MUTED)

    # ---------------- MESSAGE ----------------

    def show_message(self, message, color):
        self.message_label.configure(
            text=message,
            text_color=color
        )

    # ---------------- NAVIGATION ----------------

    def go_dashboard(self):
        self.app.show_dashboard(self.role)
