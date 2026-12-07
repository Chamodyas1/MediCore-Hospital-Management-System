
import customtkinter as ctk
import sqlite3
import os
from tkinter import messagebox

from database import log_action


DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "hospital.db"
)

BG = "#0B1422"
SIDEBAR = "#111E30"
CARD = "#17263A"
BORDER = "#26374D"
TEAL = "#28C7B7"
WHITE = "#F4F7FB"
MUTED = "#9EADC1"
DARK_TEAL = "#153A43"
RED = "#D94B58"


class PatientsPage(ctk.CTkFrame):

    def __init__(self, app, role):
        super().__init__(app, fg_color=BG)

        self.app = app
        self.role = role
        self.selected_id = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.create_header()
        self.create_content()

    def get_actor(self):
        return (
            getattr(self.app, "current_username", None)
            or self.role
        )

    def create_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color=SIDEBAR,
            corner_radius=0,
            height=85
        )

        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(1, weight=1)
        header.grid_propagate(False)

        ctk.CTkButton(
            header,
            text="← Dashboard",
            width=125,
            height=38,
            fg_color=CARD,
            hover_color=BORDER,
            text_color=WHITE,
            font=("Arial", 12, "bold"),
            command=self.back_to_dashboard
        ).grid(row=0, column=0, padx=22, pady=20)

        title_frame = ctk.CTkFrame(
            header,
            fg_color="transparent"
        )

        title_frame.grid(
            row=0,
            column=1,
            sticky="w",
            padx=10
        )

        ctk.CTkLabel(
            title_frame,
            text="👥  Patient Management",
            font=("Arial", 24, "bold"),
            text_color=WHITE
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame,
            text="Manage and organize patient information",
            font=("Arial", 11),
            text_color=MUTED
        ).pack(anchor="w", pady=(3, 0))

        ctk.CTkLabel(
            header,
            text="MEDICORE",
            font=("Arial", 15, "bold"),
            text_color=TEAL
        ).grid(row=0, column=2, padx=25)

    def create_content(self):

        body = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        body.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=22,
            pady=18
        )

        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)

        self.create_registration_form(body)
        self.create_records_panel(body)

    def create_registration_form(self, body):

        form = ctk.CTkFrame(
            body,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )

        form.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 12)
        )

        form.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            form,
            text="➕  Register Patient",
            font=("Arial", 20, "bold"),
            text_color=WHITE
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(20, 4)
        )

        ctk.CTkLabel(
            form,
            text="Enter patient information below",
            font=("Arial", 11),
            text_color=MUTED
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=20,
            pady=(0, 15)
        )

        self.name_entry = self.add_entry(
            form, "👤  Full Name", 2
        )

        self.age_entry = self.add_entry(
            form, "🎂  Age", 4
        )

        ctk.CTkLabel(
            form,
            text="⚧  Gender",
            text_color=MUTED,
            font=("Arial", 11)
        ).grid(
            row=6,
            column=0,
            sticky="w",
            padx=20,
            pady=(8, 3)
        )

        self.gender_menu = ctk.CTkOptionMenu(
            form,
            values=["Male", "Female", "Other"],
            fg_color="#26374D",
            button_color=TEAL,
            button_hover_color="#20A99B",
            text_color=WHITE,
            height=36
        )

        self.gender_menu.grid(
            row=7,
            column=0,
            sticky="ew",
            padx=20
        )

        self.phone_entry = self.add_entry(
            form, "📞  Phone Number", 8
        )

        self.address_entry = self.add_entry(
            form, "📍  Address", 10
        )

        ctk.CTkLabel(
            form,
            text="🩸  Blood Group",
            text_color=MUTED,
            font=("Arial", 11)
        ).grid(
            row=12,
            column=0,
            sticky="w",
            padx=20,
            pady=(8, 3)
        )

        self.blood_menu = ctk.CTkOptionMenu(
            form,
            values=[
                "Unknown", "A+", "A-", "B+", "B-",
                "AB+", "AB-", "O+", "O-"
            ],
            fg_color="#26374D",
            button_color=TEAL,
            button_hover_color="#20A99B",
            text_color=WHITE,
            height=36
        )

        self.blood_menu.grid(
            row=13,
            column=0,
            sticky="ew",
            padx=20
        )

        self.disease_entry = self.add_entry(
            form, "📝  Disease / Notes", 14
        )

        self.save_button = ctk.CTkButton(
            form,
            text="➕  Add Patient",
            height=42,
            corner_radius=9,
            fg_color=TEAL,
            hover_color="#20A99B",
            text_color="#071A27",
            font=("Arial", 13, "bold"),
            command=self.save_patient
        )

        self.save_button.grid(
            row=16,
            column=0,
            sticky="ew",
            padx=20,
            pady=(18, 8)
        )

        ctk.CTkButton(
            form,
            text="↻  Clear Form",
            height=38,
            fg_color="#26374D",
            hover_color="#344A64",
            text_color=WHITE,
            font=("Arial", 12, "bold"),
            command=self.clear_form
        ).grid(
            row=17,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 20)
        )

    def add_entry(self, parent, placeholder, row):

        ctk.CTkLabel(
            parent,
            text=placeholder,
            text_color=MUTED,
            font=("Arial", 11)
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=20,
            pady=(5, 3)
        )

        entry = ctk.CTkEntry(
            parent,
            height=36,
            placeholder_text=placeholder,
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE,
            corner_radius=8
        )

        entry.grid(
            row=row + 1,
            column=0,
            sticky="ew",
            padx=20
        )

        return entry

    # ---------------- RECORDS PANEL ----------------

    def create_records_panel(self, body):

        records = ctk.CTkFrame(
            body,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )

        records.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(12, 0)
        )

        records.grid_columnconfigure(0, weight=1)
        records.grid_rowconfigure(4, weight=1)

        ctk.CTkLabel(
            records,
            text="📋  Patient Records",
            font=("Arial", 21, "bold"),
            text_color=WHITE
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(20, 4)
        )

        self.count_label = ctk.CTkLabel(
            records,
            text="Registered patients",
            font=("Arial", 12),
            text_color=MUTED
        )

        self.count_label.grid(
            row=1,
            column=0,
            sticky="w",
            padx=20,
            pady=(0, 10)
        )

        search_frame = ctk.CTkFrame(
            records,
            fg_color=BG,
            corner_radius=9,
            border_width=1,
            border_color=BORDER
        )

        search_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 10)
        )

        search_frame.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍  Search by name or phone...",
            height=40,
            fg_color="transparent",
            border_width=0,
            text_color=WHITE
        )

        self.search_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=8
        )

        self.search_entry.bind(
            "<KeyRelease>",
            self.search_patients
        )

        # Advanced filters

        filter_frame = ctk.CTkFrame(
            records,
            fg_color="transparent"
        )

        filter_frame.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 12)
        )

        filter_frame.grid_columnconfigure(
            (0, 1), weight=1
        )

        self.gender_filter = ctk.CTkOptionMenu(
            filter_frame,
            values=["All Genders", "Male", "Female", "Other"],
            fg_color="#26374D",
            button_color=TEAL,
            button_hover_color="#20A99B",
            text_color=WHITE,
            height=35,
            command=lambda value: self.apply_filters()
        )

        self.gender_filter.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 5)
        )

        self.blood_filter = ctk.CTkOptionMenu(
            filter_frame,
            values=[
                "All Blood Groups", "Unknown",
                "A+", "A-", "B+", "B-",
                "AB+", "AB-", "O+", "O-"
            ],
            fg_color="#26374D",
            button_color=TEAL,
            button_hover_color="#20A99B",
            text_color=WHITE,
            height=35,
            command=lambda value: self.apply_filters()
        )

        self.blood_filter.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(5, 0)
        )

        ctk.CTkButton(
            filter_frame,
            text="↻ Clear Filters",
            height=32,
            fg_color=CARD,
            hover_color=BORDER,
            text_color=WHITE,
            font=("Arial", 11, "bold"),
            command=self.clear_filters
        ).grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(8, 0)
        )

        self.records_list = ctk.CTkScrollableFrame(
            records,
            fg_color="transparent",
            scrollbar_button_color=BORDER,
            scrollbar_button_hover_color=TEAL
        )

        self.records_list.grid(
            row=4,
            column=0,
            sticky="nsew",
            padx=12,
            pady=(0, 12)
        )

        self.load_patients()

    # ---------------- SAVE PATIENT ----------------

    def save_patient(self):

        name = self.name_entry.get().strip()
        age_text = self.age_entry.get().strip()
        gender = self.gender_menu.get()
        phone = self.phone_entry.get().strip()
        address = self.address_entry.get().strip()
        blood_group = self.blood_menu.get()
        disease = self.disease_entry.get().strip()

        if not name or not age_text or not phone:
            messagebox.showwarning(
                "Missing Information",
                "Please enter the patient's name, age and phone number."
            )
            return

        try:
            age = int(age_text)

            if age < 0 or age > 130:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Invalid Age",
                "Please enter a valid age between 0 and 130."
            )
            return

        connection = None

        try:

            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            if self.selected_id is None:

                cursor.execute("""
                    INSERT INTO patients
                    (name, age, gender, phone, address, blood_group, disease)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    name, age, gender, phone,
                    address, blood_group, disease
                ))

                patient_id = cursor.lastrowid
                action = "Patient Added"
                details = "New patient record created"
                message = "Patient added successfully!"

            else:

                patient_id = self.selected_id

                cursor.execute("""
                    UPDATE patients
                    SET name=?, age=?, gender=?, phone=?,
                        address=?, blood_group=?, disease=?
                    WHERE id=?
                """, (
                    name, age, gender, phone,
                    address, blood_group, disease,
                    patient_id
                ))

                action = "Patient Updated"
                details = "Patient record updated"
                message = "Patient updated successfully!"

            connection.commit()

            # Audit Log
            log_action(
                self.get_actor(),
                self.role,
                action,
                "Patient",
                patient_id,
                details
            )

            self.clear_form()
            self.load_patients()

            messagebox.showinfo(
                "Success",
                message
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

        finally:

            if connection:
                connection.close()

    # ---------------- FILTERS ----------------

    def apply_filters(self):

        search_text = self.search_entry.get().strip()
        gender = self.gender_filter.get()
        blood = self.blood_filter.get()

        self.load_patients(
            search_text,
            gender,
            blood
        )

    def clear_filters(self):

        self.search_entry.delete(0, "end")
        self.gender_filter.set("All Genders")
        self.blood_filter.set("All Blood Groups")

        self.load_patients()

    # ---------------- LOAD PATIENTS ----------------

    def load_patients(
        self,
        search_text="",
        gender="All Genders",
        blood="All Blood Groups"
    ):

        for widget in self.records_list.winfo_children():
            widget.destroy()

        connection = None

        try:

            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            query = """
                SELECT id, name, age, gender, phone,
                       address, blood_group, disease
                FROM patients
                WHERE 1=1
            """

            params = []

            if search_text:
                query += " AND (name LIKE ? OR phone LIKE ?)"
                pattern = f"%{search_text}%"
                params.extend([pattern, pattern])

            if gender != "All Genders":
                query += " AND gender = ?"
                params.append(gender)

            if blood != "All Blood Groups":
                query += " AND blood_group = ?"
                params.append(blood)

            query += " ORDER BY id DESC"

            cursor.execute(query, params)

            patients = cursor.fetchall()

            self.count_label.configure(
                text=f"👥  {len(patients)} patient record(s) shown"
            )

            if not patients:

                ctk.CTkLabel(
                    self.records_list,
                    text="🔍  No patient records found.",
                    text_color=MUTED,
                    font=("Arial", 14)
                ).pack(pady=30)

                return

            for patient in patients:
                self.create_patient_card(patient)

        except sqlite3.Error as error:

            print("Load patients error:", error)

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:

            if connection:
                connection.close()

    # ---------------- PATIENT CARD ----------------

    def create_patient_card(self, patient):

        patient_id, name, age, gender, phone, address, blood, disease = patient

        card = ctk.CTkFrame(
            self.records_list,
            fg_color=BG,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )

        card.pack(
            fill="x",
            padx=4,
            pady=6
        )

        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=f"👤  {name}",
            font=("Arial", 15, "bold"),
            text_color=WHITE
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=14,
            pady=(12, 4)
        )

        ctk.CTkLabel(
            card,
            text=f"🆔 ID: {patient_id}   |   🎂 Age: {age}   |   ⚧ {gender}",
            font=("Arial", 11),
            text_color=TEAL
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=14,
            pady=3
        )

        ctk.CTkLabel(
            card,
            text=f"📞 {phone}   |   🩸 Blood: {blood or 'Unknown'}",
            font=("Arial", 11),
            text_color=MUTED
        ).grid(
            row=2,
            column=0,
            sticky="w",
            padx=14,
            pady=3
        )

        ctk.CTkLabel(
            card,
            text=f"📍 {address or 'Address not provided'}",
            font=("Arial", 11),
            text_color=MUTED
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=14,
            pady=3
        )

        ctk.CTkLabel(
            card,
            text=f"📝 {disease or 'No additional notes'}",
            font=("Arial", 11),
            text_color=MUTED,
            wraplength=350,
            justify="left"
        ).grid(
            row=4,
            column=0,
            sticky="w",
            padx=14,
            pady=(3, 12)
        )

        buttons = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        buttons.grid(
            row=0,
            column=1,
            rowspan=5,
            padx=10,
            pady=8
        )

        ctk.CTkButton(
            buttons,
            text="✏ Edit",
            width=75,
            height=32,
            fg_color=TEAL,
            hover_color="#20A99B",
            text_color="#071A27",
            font=("Arial", 11, "bold"),
            command=lambda p=patient: self.edit_patient(p)
        ).pack(pady=(0, 7))

        ctk.CTkButton(
            buttons,
            text="🗑 Delete",
            width=75,
            height=32,
            fg_color="#A9323A",
            hover_color="#84252D",
            text_color=WHITE,
            font=("Arial", 11, "bold"),
            command=lambda pid=patient_id: self.delete_patient(pid)
        ).pack()

    # ---------------- SEARCH ----------------

    def search_patients(self, event=None):

        self.apply_filters()

    # ---------------- EDIT ----------------

    def edit_patient(self, patient):

        self.selected_id = patient[0]

        entries = [
            (self.name_entry, patient[1]),
            (self.age_entry, patient[2]),
            (self.phone_entry, patient[4]),
            (self.address_entry, patient[5] or ""),
            (self.disease_entry, patient[7] or "")
        ]

        for entry, value in entries:

            entry.delete(0, "end")
            entry.insert(0, str(value))

        if patient[3] in ["Male", "Female", "Other"]:
            self.gender_menu.set(patient[3])
        else:
            self.gender_menu.set("Other")

        if patient[6] in [
            "Unknown", "A+", "A-", "B+", "B-",
            "AB+", "AB-", "O+", "O-"
        ]:
            self.blood_menu.set(patient[6])
        else:
            self.blood_menu.set("Unknown")

        self.save_button.configure(
            text="💾  Update Patient"
        )

    # ---------------- DELETE ----------------

    def delete_patient(self, patient_id):

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this patient record?"
        )

        if not confirm:
            return

        connection = None

        try:

            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM patients WHERE id = ?",
                (patient_id,)
            )

            if cursor.rowcount == 0:
                messagebox.showwarning(
                    "Not Found",
                    "Patient record was not found."
                )
                return

            connection.commit()

            # Audit Log
            log_action(
                self.get_actor(),
                self.role,
                "Patient Deleted",
                "Patient",
                patient_id,
                "Patient record deleted"
            )

            if self.selected_id == patient_id:
                self.clear_form()

            self.apply_filters()

            messagebox.showinfo(
                "Success",
                "Patient record deleted."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

        finally:

            if connection:
                connection.close()

    # ---------------- CLEAR FORM ----------------

    def clear_form(self):

        self.selected_id = None

        for entry in [
            self.name_entry,
            self.age_entry,
            self.phone_entry,
            self.address_entry,
            self.disease_entry
        ]:

            entry.delete(0, "end")

        self.gender_menu.set("Male")
        self.blood_menu.set("Unknown")

        self.save_button.configure(
            text="➕  Add Patient"
        )

    # ---------------- NAVIGATION ----------------

    def back_to_dashboard(self):

        self.app.show_dashboard(self.role)
