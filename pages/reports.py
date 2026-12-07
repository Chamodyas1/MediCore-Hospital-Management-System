
import customtkinter as ctk
import sqlite3
import os
import csv
from datetime import datetime
from tkinter import filedialog, messagebox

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


class ReportsPage(ctk.CTkFrame):

    def __init__(self, app, role):
        super().__init__(app, fg_color=BG)

        self.app = app
        self.role = role
        self.report_rows = []

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.create_header()
        self.create_report_content()
        self.load_report()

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
            pady=(22, 12)
        )

        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Reports & Analytics",
            font=("Arial", 25, "bold"),
            text_color=WHITE
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header,
            text="HOSPITAL  /  REPORTS",
            font=("Arial", 10, "bold"),
            text_color=MUTED
        ).grid(row=1, column=0, sticky="w", pady=(5, 0))

        ctk.CTkButton(
            header,
            text="Back to Dashboard",
            width=145,
            height=36,
            fg_color="#26374D",
            hover_color="#344B65",
            text_color=WHITE,
            command=lambda: self.app.show_dashboard(self.role)
        ).grid(row=0, column=1, rowspan=2, padx=(10, 0))

    def create_report_content(self):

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

        self.content.grid_columnconfigure((0, 1, 2), weight=1)

        self.create_summary_cards()
        self.create_filter_section()
        self.create_table_section()

    def create_summary_cards(self):

        ctk.CTkLabel(
            self.content,
            text="Appointment Overview",
            font=("Arial", 19, "bold"),
            text_color=WHITE
        ).grid(
            row=0,
            column=0,
            columnspan=3,
            sticky="w",
            pady=(5, 12)
        )

        self.total_value = self.create_summary_card(
            1, 0, "TOTAL APPOINTMENTS", "0"
        )

        self.scheduled_value = self.create_summary_card(
            1, 1, "SCHEDULED", "0"
        )

        self.cancelled_value = self.create_summary_card(
            1, 2, "CANCELLED", "0"
        )

    def create_summary_card(self, row, column, title, value):

        card = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )
        card.grid(
            row=row,
            column=column,
            sticky="ew",
            padx=6,
            pady=6
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 10, "bold"),
            text_color=MUTED
        ).pack(anchor="w", padx=15, pady=(14, 5))

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=("Arial", 27, "bold"),
            text_color=TEAL
        )
        value_label.pack(anchor="w", padx=15, pady=(0, 14))

        return value_label

    def create_filter_section(self):

        filter_card = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )
        filter_card.grid(
            row=2,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=6,
            pady=(18, 12)
        )

        filter_card.grid_columnconfigure(0, weight=1)
        filter_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            filter_card,
            text="Filter Reports",
            font=("Arial", 17, "bold"),
            text_color=WHITE
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=17,
            pady=(15, 12)
        )

        ctk.CTkLabel(
            filter_card,
            text="From Date (YYYY-MM-DD)",
            font=("Arial", 11),
            text_color=MUTED
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=17
        )

        ctk.CTkLabel(
            filter_card,
            text="To Date (YYYY-MM-DD)",
            font=("Arial", 11),
            text_color=MUTED
        ).grid(
            row=1,
            column=1,
            sticky="w",
            padx=17
        )

        self.from_entry = ctk.CTkEntry(
            filter_card,
            height=38,
            placeholder_text="2026-12-01",
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE
        )
        self.from_entry.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=17,
            pady=(5, 12)
        )

        self.to_entry = ctk.CTkEntry(
            filter_card,
            height=38,
            placeholder_text="2026-12-31",
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE
        )
        self.to_entry.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=17,
            pady=(5, 12)
        )

        button_frame = ctk.CTkFrame(
            filter_card,
            fg_color="transparent"
        )
        button_frame.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=17,
            pady=(0, 15)
        )

        ctk.CTkButton(
            button_frame,
            text="Generate Report",
            height=38,
            fg_color=TEAL,
            hover_color="#20A99C",
            text_color="#071923",
            font=("Arial", 11, "bold"),
            command=self.load_report
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            button_frame,
            text="Clear Filters",
            height=38,
            fg_color="#26374D",
            hover_color="#344B65",
            text_color=WHITE,
            command=self.clear_filters
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            button_frame,
            text="Export CSV",
            height=38,
            fg_color="#205B50",
            hover_color="#287968",
            text_color=WHITE,
            command=self.export_csv
        ).pack(side="right")

    def create_table_section(self):

        table_card = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )
        table_card.grid(
            row=3,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=6,
            pady=(5, 15)
        )

        table_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            table_card,
            text="Appointment Report Details",
            font=("Arial", 17, "bold"),
            text_color=WHITE
        ).pack(anchor="w", padx=17, pady=(15, 12))

        self.table_frame = ctk.CTkScrollableFrame(
            table_card,
            height=300,
            fg_color=BG,
            scrollbar_button_color="#344B65",
            scrollbar_button_hover_color=TEAL
        )
        self.table_frame.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 12)
        )

        self.table_frame.grid_columnconfigure(0, weight=1)

    def load_report(self):

        from_date = self.from_entry.get().strip()
        to_date = self.to_entry.get().strip()

        for value in (from_date, to_date):
            if value:
                try:
                    datetime.strptime(value, "%Y-%m-%d")
                except ValueError:
                    messagebox.showwarning(
                        "Invalid Date",
                        "Please enter dates in YYYY-MM-DD format."
                    )
                    return

        if from_date and to_date and from_date > to_date:
            messagebox.showwarning(
                "Invalid Date Range",
                "From Date cannot be after To Date."
            )
            return

        query = """
            SELECT
                a.id,
                p.name,
                d.name,
                a.appointment_date,
                a.appointment_time,
                COALESCE(a.reason, ''),
                a.status
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
            WHERE 1 = 1
        """

        parameters = []

        if from_date:
            query += " AND a.appointment_date >= ?"
            parameters.append(from_date)

        if to_date:
            query += " AND a.appointment_date <= ?"
            parameters.append(to_date)

        query += " ORDER BY a.appointment_date DESC, a.appointment_time DESC"

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()
            cursor.execute(query, parameters)
            self.report_rows = cursor.fetchall()

            total = len(self.report_rows)
            scheduled = sum(
                1 for row in self.report_rows
                if row[6] == "Scheduled"
            )
            cancelled = sum(
                1 for row in self.report_rows
                if row[6] == "Cancelled"
            )

            self.total_value.configure(text=str(total))
            self.scheduled_value.configure(text=str(scheduled))
            self.cancelled_value.configure(text=str(cancelled))

            self.display_report_rows()

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not generate report:\n{error}"
            )

        finally:
            if connection:
                connection.close()

    def display_report_rows(self):

        for widget in self.table_frame.winfo_children():
            widget.destroy()

        headers = [
            "ID",
            "Patient",
            "Doctor",
            "Date",
            "Time",
            "Reason",
            "Status"
        ]

        header_frame = ctk.CTkFrame(
            self.table_frame,
            fg_color="#20364B",
            corner_radius=6
        )
        header_frame.pack(fill="x", pady=(0, 6))

        widths = [35, 115, 115, 85, 65, 110, 85]

        for index, heading in enumerate(headers):
            ctk.CTkLabel(
                header_frame,
                text=heading,
                width=widths[index],
                font=("Arial", 10, "bold"),
                text_color=TEAL
            ).pack(side="left", padx=2, pady=10)

        if not self.report_rows:
            ctk.CTkLabel(
                self.table_frame,
                text="No appointment records found.",
                font=("Arial", 12),
                text_color=MUTED
            ).pack(pady=25)
            return

        for row in self.report_rows:

            row_frame = ctk.CTkFrame(
                self.table_frame,
                fg_color=CARD,
                corner_radius=6
            )
            row_frame.pack(fill="x", pady=3)

            for index, value in enumerate(row):

                display_value = str(value)

                if index == 5 and len(display_value) > 16:
                    display_value = display_value[:13] + "..."

                text_color = (
                    TEAL if index == 6 and value == "Scheduled"
                    else "#F2A6A6" if index == 6 and value == "Cancelled"
                    else WHITE
                )

                ctk.CTkLabel(
                    row_frame,
                    text=display_value,
                    width=widths[index],
                    font=("Arial", 10),
                    text_color=text_color
                ).pack(side="left", padx=2, pady=9)

    def clear_filters(self):

        self.from_entry.delete(0, "end")
        self.to_entry.delete(0, "end")
        self.load_report()

    def export_csv(self):

        if not self.report_rows:
            messagebox.showwarning(
                "No Data",
                "There are no report records to export."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="MediCore_Appointment_Report.csv"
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

                writer.writerow([
                    "Appointment ID",
                    "Patient",
                    "Doctor",
                    "Date",
                    "Time",
                    "Reason",
                    "Status"
                ])

                writer.writerows(self.report_rows)

            messagebox.showinfo(
                "Export Successful",
                "Report exported successfully!"
            )

        except OSError as error:
            messagebox.showerror(
                "Export Error",
                f"Could not export report:\n{error}"
            )
