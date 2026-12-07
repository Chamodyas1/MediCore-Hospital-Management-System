
import customtkinter as ctk
import sqlite3
import os
import csv
from datetime import datetime
from tkinter import filedialog, messagebox

from database import log_action


DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "hospital.db"
)

BG = "#0B1422"
CARD = "#17263A"
BORDER = "#26374D"
TEAL = "#28C7B7"
WHITE = "#F4F7FB"
MUTED = "#9EADC1"


class BillingPage(ctk.CTkFrame):

    def __init__(self, app, role):
        super().__init__(app, fg_color=BG)

        self.app = app
        self.role = role
        self.patient_map = {}
        self.appointment_map = {}
        self.selected_bill_id = None
        self.bill_rows = []

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.create_header()
        self.create_content()

        self.load_patients()
        self.load_appointments()
        self.load_bills()

    # ==============================
    # AUDIT LOGGING
    # ==============================

    def get_actor(self):
        username = getattr(self.app, "current_username", None)
        return username or self.role

    def record_audit(self, action, bill_id, details):
        try:
            log_action(
                self.get_actor(),
                self.role,
                action,
                "Billing",
                bill_id,
                details
            )
        except Exception as error:
            print(f"Audit log error: {error}")

    # ==============================
    # HEADER
    # ==============================

    def create_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=25,
            pady=(20, 10)
        )

        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Billing & Payments",
            font=("Arial", 25, "bold"),
            text_color=WHITE
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header,
            text="HOSPITAL  /  BILLING",
            font=("Arial", 10, "bold"),
            text_color=MUTED
        ).grid(row=1, column=0, sticky="w", pady=(5, 0))

        ctk.CTkButton(
            header,
            text="Back to Dashboard",
            width=150,
            height=36,
            fg_color="#26374D",
            hover_color="#344B65",
            text_color=WHITE,
            command=lambda: self.app.show_dashboard(self.role)
        ).grid(row=0, column=1, rowspan=2)

    # ==============================
    # MAIN CONTENT
    # ==============================

    def create_content(self):

        self.content = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color="#344B65",
            scrollbar_button_hover_color=TEAL
        )
        self.content.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=25,
            pady=(0, 20)
        )

        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_columnconfigure(1, weight=1)

        self.create_summary_cards()
        self.create_form()
        self.create_bill_list()

    # ==============================
    # BILLING SUMMARY
    # ==============================

    def create_summary_cards(self):

        self.summary_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        self.summary_frame.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=8
        )

        for column in range(4):
            self.summary_frame.grid_columnconfigure(
                column,
                weight=1
            )

        self.summary_values = {}

        cards = [
            ("Total Revenue", "revenue", TEAL),
            ("Paid Amount", "paid", "#28C7B7"),
            ("Pending Amount", "pending", "#F0B45C"),
            ("Total Bills", "bills", WHITE)
        ]

        for index, (title, key, color) in enumerate(cards):

            card = ctk.CTkFrame(
                self.summary_frame,
                fg_color=CARD,
                corner_radius=12,
                border_width=1,
                border_color=BORDER
            )

            card.grid(
                row=0,
                column=index,
                sticky="ew",
                padx=5,
                pady=5
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 12, "bold"),
                text_color=MUTED
            ).pack(
                anchor="w",
                padx=15,
                pady=(15, 5)
            )

            value_label = ctk.CTkLabel(
                card,
                text="0",
                font=("Arial", 21, "bold"),
                text_color=color
            )

            value_label.pack(
                anchor="w",
                padx=15,
                pady=(0, 15)
            )

            self.summary_values[key] = value_label

        self.update_summary()

    def update_summary(self):

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    COALESCE(SUM(total_amount), 0),
                    COALESCE(SUM(
                        CASE
                            WHEN payment_status = 'Paid'
                            THEN total_amount
                            ELSE 0
                        END
                    ), 0),
                    COALESCE(SUM(
                        CASE
                            WHEN payment_status = 'Pending'
                            THEN total_amount
                            ELSE 0
                        END
                    ), 0),
                    COUNT(*)
                FROM billing
            """)

            revenue, paid, pending, total_bills = cursor.fetchone()

            self.summary_values["revenue"].configure(
                text=f"LKR {revenue:,.2f}"
            )

            self.summary_values["paid"].configure(
                text=f"LKR {paid:,.2f}"
            )

            self.summary_values["pending"].configure(
                text=f"LKR {pending:,.2f}"
            )

            self.summary_values["bills"].configure(
                text=str(total_bills)
            )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            if connection:
                connection.close()

    # ==============================
    # BILL FORM
    # ==============================

    def create_form(self):

        self.form_card = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )
        self.form_card.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=(0, 8),
            pady=8
        )

        self.form_card.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            self.form_card,
            text="Create Patient Bill",
            font=("Arial", 19, "bold"),
            text_color=WHITE
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=18,
            pady=(18, 15)
        )

        self.add_label("Patient", 1, 0)

        self.patient_select = ctk.CTkComboBox(
            self.form_card,
            values=["Select Patient"],
            height=38,
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE,
            command=self.on_patient_selected
        )
        self.patient_select.grid(
            row=2, column=0, columnspan=2,
            sticky="ew", padx=18, pady=(4, 10)
        )

        self.add_label("Appointment", 3, 0)

        self.appointment_select = ctk.CTkComboBox(
            self.form_card,
            values=["Select Appointment"],
            height=38,
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE,
            command=self.on_appointment_selected
        )
        self.appointment_select.grid(
            row=4, column=0, columnspan=2,
            sticky="ew", padx=18, pady=(4, 10)
        )

        self.add_label("Consultation Fee", 5, 0)

        self.fee_entry = ctk.CTkEntry(
            self.form_card,
            height=38,
            placeholder_text="Enter consultation fee",
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE
        )
        self.fee_entry.grid(
            row=6, column=0,
            sticky="ew", padx=(18, 5), pady=(4, 10)
        )
        self.fee_entry.bind("<KeyRelease>", self.calculate_total)

        self.add_label("Other Charges", 5, 1)

        self.other_entry = ctk.CTkEntry(
            self.form_card,
            height=38,
            placeholder_text="Enter other charges",
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE
        )
        self.other_entry.grid(
            row=6, column=1,
            sticky="ew", padx=(5, 18), pady=(4, 10)
        )
        self.other_entry.bind("<KeyRelease>", self.calculate_total)

        self.add_label("Payment Method", 7, 0)

        self.payment_method = ctk.CTkComboBox(
            self.form_card,
            values=["Cash", "Card", "Bank Transfer"],
            height=38,
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE
        )
        self.payment_method.grid(
            row=8, column=0,
            sticky="ew", padx=(18, 5), pady=(4, 10)
        )
        self.payment_method.set("Cash")

        self.add_label("Payment Status", 7, 1)

        self.payment_status = ctk.CTkComboBox(
            self.form_card,
            values=["Pending", "Paid"],
            height=38,
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE
        )
        self.payment_status.grid(
            row=8, column=1,
            sticky="ew", padx=(5, 18), pady=(4, 10)
        )
        self.payment_status.set("Pending")

        self.add_label("Notes", 9, 0)

        self.notes_entry = ctk.CTkEntry(
            self.form_card,
            height=38,
            placeholder_text="Optional notes",
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE
        )
        self.notes_entry.grid(
            row=10, column=0, columnspan=2,
            sticky="ew", padx=18, pady=(4, 10)
        )

        self.total_label = ctk.CTkLabel(
            self.form_card,
            text="Total Amount: LKR 0.00",
            font=("Arial", 20, "bold"),
            text_color=TEAL
        )
        self.total_label.grid(
            row=11, column=0, columnspan=2,
            sticky="w", padx=18, pady=(10, 15)
        )

        button_frame = ctk.CTkFrame(
            self.form_card,
            fg_color="transparent"
        )
        button_frame.grid(
            row=12, column=0, columnspan=2,
            sticky="ew", padx=13, pady=(0, 18)
        )

        ctk.CTkButton(
            button_frame,
            text="Save Bill",
            height=38,
            fg_color=TEAL,
            hover_color="#20A99C",
            text_color="#071923",
            font=("Arial", 11, "bold"),
            command=self.save_bill
        ).pack(side="left", padx=5, expand=True, fill="x")

        ctk.CTkButton(
            button_frame,
            text="Clear",
            height=38,
            fg_color="#26374D",
            hover_color="#344B65",
            text_color=WHITE,
            command=self.clear_form
        ).pack(side="left", padx=5, expand=True, fill="x")

    def add_label(self, text, row, column):

        ctk.CTkLabel(
            self.form_card,
            text=text,
            font=("Arial", 11, "bold"),
            text_color=MUTED
        ).grid(
            row=row,
            column=column,
            sticky="w",
            padx=18 if column == 0 else 5,
            pady=(4, 0)
        )

    # ==============================
    # BILL LIST
    # ==============================

    def create_bill_list(self):

        self.list_card = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )
        self.list_card.grid(
            row=1,
            column=1,
            sticky="nsew",
            padx=(8, 0),
            pady=8
        )

        self.list_card.grid_columnconfigure(0, weight=1)
        self.list_card.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            self.list_card,
            text="Billing Records",
            font=("Arial", 19, "bold"),
            text_color=WHITE
        ).grid(
            row=0, column=0,
            sticky="w", padx=17, pady=(18, 12)
        )

        self.search_entry = ctk.CTkEntry(
            self.list_card,
            height=38,
            placeholder_text="Search by bill ID or patient name...",
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE
        )
        self.search_entry.grid(
            row=1, column=0,
            sticky="ew", padx=15, pady=(0, 8)
        )
        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.load_bills()
        )

        self.bill_list = ctk.CTkScrollableFrame(
            self.list_card,
            fg_color=BG,
            scrollbar_button_color="#344B65",
            scrollbar_button_hover_color=TEAL
        )
        self.bill_list.grid(
            row=2, column=0,
            sticky="nsew", padx=12, pady=8
        )

    # ==============================
    # LOAD PATIENTS
    # ==============================

    def load_patients(self):

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute(
                "SELECT id, name FROM patients ORDER BY name"
            )

            rows = cursor.fetchall()

            self.patient_map = {
                f"{row[1]} (ID: {row[0]})": row[0]
                for row in rows
            }

            values = list(self.patient_map.keys())

            self.patient_select.configure(
                values=values if values else ["No Patients Available"]
            )

            self.patient_select.set(
                values[0] if values else "No Patients Available"
            )

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

        finally:
            if connection:
                connection.close()

    # ==============================
    # LOAD APPOINTMENTS
    # ==============================

    def load_appointments(self):

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    a.id,
                    p.name,
                    a.appointment_date,
                    a.appointment_time,
                    a.status
                FROM appointments a
                JOIN patients p ON a.patient_id = p.id
                ORDER BY a.appointment_date DESC
            """)

            rows = cursor.fetchall()

            self.appointment_map = {
                f"#{row[0]} - {row[1]} - {row[2]} {row[3]} ({row[4]})": row[0]
                for row in rows
            }

            values = list(self.appointment_map.keys())

            self.appointment_select.configure(
                values=values if values else ["No Appointments Available"]
            )

            self.appointment_select.set(
                values[0] if values else "No Appointments Available"
            )

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

        finally:
            if connection:
                connection.close()

    def on_patient_selected(self, selected):

        if selected not in self.patient_map:
            return

        patient_id = self.patient_map[selected]

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    a.id,
                    p.name,
                    a.appointment_date,
                    a.appointment_time,
                    a.status
                FROM appointments a
                JOIN patients p ON a.patient_id = p.id
                WHERE a.patient_id = ?
                ORDER BY a.appointment_date DESC
            """, (patient_id,))

            rows = cursor.fetchall()

            self.appointment_map = {
                f"#{row[0]} - {row[1]} - {row[2]} {row[3]} ({row[4]})": row[0]
                for row in rows
            }

            values = list(self.appointment_map.keys())

            self.appointment_select.configure(
                values=values if values else ["No Appointments Available"]
            )

            self.appointment_select.set(
                values[0] if values else "No Appointments Available"
            )

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

        finally:
            if connection:
                connection.close()

    def on_appointment_selected(self, selected):
        pass

    # ==============================
    # TOTAL CALCULATION
    # ==============================

    def calculate_total(self, event=None):

        try:
            fee = float(self.fee_entry.get() or 0)
            other = float(self.other_entry.get() or 0)

            if fee < 0 or other < 0:
                raise ValueError

            total = fee + other

            self.total_label.configure(
                text=f"Total Amount: LKR {total:,.2f}"
            )

        except ValueError:
            self.total_label.configure(
                text="Total Amount: Invalid amount"
            )

    # ==============================
    # SAVE BILL
    # ==============================

    def save_bill(self):

        patient_text = self.patient_select.get()
        appointment_text = self.appointment_select.get()

        if patient_text not in self.patient_map:
            messagebox.showwarning(
                "Missing Patient",
                "Please select a valid patient."
            )
            return

        try:
            fee = float(self.fee_entry.get() or 0)
            other = float(self.other_entry.get() or 0)

            if fee < 0 or other < 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Invalid Amount",
                "Please enter valid non-negative amounts."
            )
            return

        patient_id = self.patient_map[patient_text]
        appointment_id = self.appointment_map.get(appointment_text)

        total = fee + other
        payment_method = self.payment_method.get()
        payment_status = self.payment_status.get()
        notes = self.notes_entry.get().strip()
        bill_date = datetime.now().strftime("%Y-%m-%d")

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            connection.execute("PRAGMA foreign_keys = ON")
            cursor = connection.cursor()

            if appointment_id is not None:
                cursor.execute("""
                    SELECT patient_id
                    FROM appointments
                    WHERE id = ?
                """, (appointment_id,))

                appointment = cursor.fetchone()

                if not appointment or appointment[0] != patient_id:
                    messagebox.showerror(
                        "Invalid Appointment",
                        "Selected appointment does not belong to this patient."
                    )
                    return

            cursor.execute("""
                INSERT INTO billing (
                    patient_id,
                    appointment_id,
                    consultation_fee,
                    other_charges,
                    total_amount,
                    payment_method,
                    payment_status,
                    bill_date,
                    notes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                patient_id,
                appointment_id,
                fee,
                other,
                total,
                payment_method,
                payment_status,
                bill_date,
                notes
            ))

            bill_id = cursor.lastrowid
            connection.commit()

            self.record_audit(
                "Bill Created",
                bill_id,
                "A new patient bill was created"
            )

            messagebox.showinfo(
                "Success",
                "Bill created successfully!"
            )

            self.clear_form()
            self.load_bills()

        except sqlite3.Error as error:
            if connection:
                connection.rollback()

            messagebox.showerror(
                "Database Error",
                f"Could not save bill:\n{error}"
            )

        finally:
            if connection:
                connection.close()

    # ==============================
    # LOAD BILL RECORDS
    # ==============================

    def load_bills(self):

        search_text = self.search_entry.get().strip()

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            query = """
                SELECT
                    b.id,
                    p.name,
                    b.total_amount,
                    b.payment_method,
                    b.payment_status,
                    b.bill_date
                FROM billing b
                JOIN patients p ON b.patient_id = p.id
            """

            parameters = []

            if search_text:
                if search_text.isdigit():
                    query += " WHERE b.id = ? OR p.name LIKE ?"
                    parameters.extend([
                        int(search_text),
                        f"%{search_text}%"
                    ])
                else:
                    query += " WHERE p.name LIKE ?"
                    parameters.append(f"%{search_text}%")

            query += " ORDER BY b.id DESC"

            cursor.execute(query, parameters)
            self.bill_rows = cursor.fetchall()
            self.display_bills()
            self.update_summary()

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

        finally:
            if connection:
                connection.close()

    def display_bills(self):

        for widget in self.bill_list.winfo_children():
            widget.destroy()

        if not self.bill_rows:
            ctk.CTkLabel(
                self.bill_list,
                text="No billing records found.",
                font=("Arial", 12),
                text_color=MUTED
            ).pack(pady=25)
            return

        for bill in self.bill_rows:

            bill_id, patient, amount, method, status, date = bill

            card = ctk.CTkFrame(
                self.bill_list,
                fg_color=CARD,
                corner_radius=9,
                border_width=1,
                border_color=BORDER
            )
            card.pack(fill="x", padx=3, pady=5)

            top = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )
            top.pack(fill="x", padx=12, pady=(10, 3))

            ctk.CTkLabel(
                top,
                text=f"Bill #{bill_id}",
                font=("Arial", 13, "bold"),
                text_color=WHITE
            ).pack(side="left")

            status_color = (
                TEAL if status == "Paid" else "#F0B45C"
            )

            ctk.CTkLabel(
                top,
                text=status.upper(),
                font=("Arial", 10, "bold"),
                text_color=status_color
            ).pack(side="right")

            ctk.CTkLabel(
                card,
                text=patient,
                font=("Arial", 12, "bold"),
                text_color=TEAL
            ).pack(anchor="w", padx=12, pady=2)

            ctk.CTkLabel(
                card,
                text=f"LKR {amount:,.2f}  |  {method}  |  {date}",
                font=("Arial", 10),
                text_color=MUTED
            ).pack(anchor="w", padx=12, pady=(2, 8))

            actions = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )
            actions.pack(fill="x", padx=8, pady=(0, 8))

            ctk.CTkButton(
                actions,
                text="View / Export",
                height=30,
                fg_color="#205B50",
                hover_color="#287968",
                text_color=WHITE,
                command=lambda bid=bill_id: self.export_invoice(bid)
            ).pack(side="left", padx=4)

            ctk.CTkButton(
                actions,
                text="Mark Paid",
                height=30,
                fg_color="#26374D",
                hover_color="#344B65",
                text_color=WHITE,
                command=lambda bid=bill_id: self.mark_paid(bid)
            ).pack(side="left", padx=4)

    # ==============================
    # MARK PAID
    # ==============================

    def mark_paid(self, bill_id):

        if not messagebox.askyesno(
            "Confirm Payment",
            f"Mark Bill #{bill_id} as Paid?"
        ):
            return

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute("""
                SELECT payment_status
                FROM billing
                WHERE id = ?
            """, (bill_id,))

            bill = cursor.fetchone()

            if not bill:
                messagebox.showwarning(
                    "Not Found",
                    "Bill not found."
                )
                return

            if bill[0] == "Paid":
                messagebox.showinfo(
                    "Already Paid",
                    "This bill is already marked as Paid."
                )
                return

            cursor.execute("""
                UPDATE billing
                SET payment_status = 'Paid'
                WHERE id = ?
            """, (bill_id,))

            if cursor.rowcount == 0:
                messagebox.showwarning(
                    "Not Found",
                    "Bill could not be updated."
                )
                return

            connection.commit()

            self.record_audit(
                "Payment Marked Paid",
                bill_id,
                "Bill payment status changed to Paid"
            )

            messagebox.showinfo(
                "Success",
                "Payment status updated successfully!"
            )

            self.load_bills()

        except sqlite3.Error as error:
            if connection:
                connection.rollback()

            messagebox.showerror("Database Error", str(error))

        finally:
            if connection:
                connection.close()

    # ==============================
    # EXPORT INVOICE
    # ==============================

    def export_invoice(self, bill_id):

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    b.id,
                    p.name,
                    p.phone,
                    b.appointment_id,
                    b.consultation_fee,
                    b.other_charges,
                    b.total_amount,
                    b.payment_method,
                    b.payment_status,
                    b.bill_date,
                    b.notes
                FROM billing b
                JOIN patients p ON b.patient_id = p.id
                WHERE b.id = ?
            """, (bill_id,))

            invoice = cursor.fetchone()

            if not invoice:
                messagebox.showwarning(
                    "Not Found",
                    "Invoice not found."
                )
                return

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))
            return

        finally:
            if connection:
                connection.close()

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile=f"MediCore_Invoice_{bill_id}.csv"
        )

        if not file_path:
            return

        try:
            with open(
                file_path,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                writer = csv.writer(file)

                writer.writerow(["MEDICORE HOSPITAL"])
                writer.writerow(["PATIENT INVOICE"])
                writer.writerow([])
                writer.writerow(["Bill ID", invoice[0]])
                writer.writerow(["Patient Name", invoice[1]])
                writer.writerow(["Patient Phone", invoice[2]])
                writer.writerow(["Appointment ID", invoice[3] or "N/A"])
                writer.writerow(["Bill Date", invoice[9]])
                writer.writerow([])
                writer.writerow(["Description", "Amount (LKR)"])
                writer.writerow(["Consultation Fee", invoice[4]])
                writer.writerow(["Other Charges", invoice[5]])
                writer.writerow(["Total Amount", invoice[6]])
                writer.writerow([])
                writer.writerow(["Payment Method", invoice[7]])
                writer.writerow(["Payment Status", invoice[8]])
                writer.writerow(["Notes", invoice[10] or "N/A"])
                writer.writerow([])
                writer.writerow(["Thank you for choosing MediCore."])

            self.record_audit(
                "Invoice Exported",
                bill_id,
                "Patient invoice exported to CSV"
            )

            messagebox.showinfo(
                "Export Successful",
                "Invoice exported successfully!"
            )

        except OSError as error:
            messagebox.showerror(
                "Export Error",
                str(error)
            )

    # ==============================
    # CLEAR FORM
    # ==============================

    def clear_form(self):

        self.selected_bill_id = None

        self.fee_entry.delete(0, "end")
        self.other_entry.delete(0, "end")
        self.notes_entry.delete(0, "end")

        self.payment_method.set("Cash")
        self.payment_status.set("Pending")

        self.total_label.configure(
            text="Total Amount: LKR 0.00"
        )

        if self.patient_map:
            first_patient = list(self.patient_map.keys())[0]
            self.patient_select.set(first_patient)
            self.on_patient_selected(first_patient)
        else:
            self.patient_select.set("No Patients Available")
            self.appointment_select.set("No Appointments Available")
