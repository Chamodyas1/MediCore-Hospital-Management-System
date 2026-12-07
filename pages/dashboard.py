
import customtkinter as ctk
import sqlite3
import os
from datetime import datetime, timedelta
from PIL import Image

from permissions import can_access_page, normalize_role


DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "hospital.db"
)

ASSETS_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "assets"
)


BG = "#0B1422"
SIDEBAR = "#111E30"
CARD = "#17263A"
CARD_BORDER = "#26374D"
TEAL = "#28C7B7"
WHITE = "#F4F7FB"
MUTED = "#9EADC1"
DARK_TEAL = "#153A43"
RED = "#E85D75"
BLUE = "#65A8FF"


class DashboardPage(ctk.CTkFrame):

    def __init__(self, app, role):
        super().__init__(app, fg_color=BG)

        self.app = app
        self.role = normalize_role(role)

        self.welcome_bg = None
        self.stat_values = {}
        self.status_values = {}
        self.notification_count = 0

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_main_content()

    # ---------------- PERMISSIONS ----------------

    def has_access(self, page):
        return can_access_page(self.role, page)

    # ---------------- SIDEBAR ----------------

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=235,
            corner_radius=0,
            fg_color=SIDEBAR
        )

        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_columnconfigure(0, weight=1)

        # LOGO - FIXED AT TOP
        logo_frame = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        logo_frame.pack(fill="x", padx=22, pady=(30, 25))

        ctk.CTkLabel(
            logo_frame,
            text="MEDICORE",
            font=("Arial", 27, "bold"),
            text_color=WHITE
        ).pack(anchor="w")

        ctk.CTkLabel(
            logo_frame,
            text="HOSPITAL MANAGEMENT",
            font=("Arial", 10, "bold"),
            text_color=TEAL
        ).pack(anchor="w", pady=(3, 0))

        # SIGNED IN AS - FIXED AT BOTTOM
        bottom_frame = ctk.CTkFrame(
            self.sidebar,
            fg_color=CARD,
            corner_radius=12
        )

        bottom_frame.pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            bottom_frame,
            text="SIGNED IN AS",
            font=("Arial", 9, "bold"),
            text_color=MUTED
        ).pack(anchor="w", padx=13, pady=(12, 3))

        ctk.CTkLabel(
            bottom_frame,
            text=self.role.replace("_", " ").upper(),
            font=("Arial", 13, "bold"),
            text_color=TEAL
        ).pack(anchor="w", padx=13, pady=(0, 12))

        # LOGOUT - FIXED ABOVE SIGNED IN AS
        ctk.CTkButton(
            self.sidebar,
            text="🚪   Logout",
            height=40,
            corner_radius=9,
            fg_color="#26374D",
            hover_color="#344B65",
            text_color=WHITE,
            font=("Arial", 12, "bold"),
            command=self.logout
        ).pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=(0, 10)
        )

        # SCROLLABLE MENU AREA
        self.sidebar_menu = ctk.CTkScrollableFrame(
            self.sidebar,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color="#344B65",
            scrollbar_button_hover_color=TEAL
        )

        self.sidebar_menu.pack(
            fill="both",
            expand=True,
            padx=7,
            pady=(0, 5)
        )

        ctk.CTkLabel(
            self.sidebar_menu,
            text="MAIN MENU",
            font=("Arial", 10, "bold"),
            text_color=MUTED
        ).pack(anchor="w", padx=17, pady=(5, 12))

        self.create_nav_button(
            "🏠   Dashboard",
            self.show_dashboard_message,
            True,
            self.sidebar_menu
        )

        main_pages = [
            ("patients", "🧑‍🤝‍🧑   Patients", self.open_patients),
            ("doctors", "🩺   Doctors", self.open_doctors),
            ("appointments", "📅   Appointments", self.open_appointments),
            ("medical_records", "📋   Medical Records", self.open_medical_records)
        ]

        for page, label, command in main_pages:
            if self.has_access(page):
                self.create_nav_button(
                    label,
                    command,
                    parent=self.sidebar_menu
                )

        management_pages = [
            ("billing", "💳   Billing", self.open_billing),
            ("reports", "📊   Reports", self.open_reports),
            ("users", "👤   User Management", self.open_users),
            ("audit_logs", "📝   Audit Logs", self.open_audit_logs)
        ]

        allowed_management = [
            item for item in management_pages
            if self.has_access(item[0])
        ]

        if allowed_management:

            ctk.CTkLabel(
                self.sidebar_menu,
                text="MANAGEMENT",
                font=("Arial", 10, "bold"),
                text_color=MUTED
            ).pack(anchor="w", padx=17, pady=(25, 12))

            for page, label, command in allowed_management:
                self.create_nav_button(
                    label,
                    command,
                    parent=self.sidebar_menu
                )

    def create_nav_button(
        self,
        text,
        command,
        active=False,
        parent=None
    ):

        if parent is None:
            parent = self.sidebar

        button = ctk.CTkButton(
            parent,
            text=text,
            height=43,
            corner_radius=9,
            anchor="w",
            fg_color=DARK_TEAL if active else "transparent",
            hover_color="#20364B",
            text_color=TEAL if active else MUTED,
            font=("Arial", 12, "bold"),
            command=command
        )

        button.pack(fill="x", padx=7, pady=3)

    # ---------------- MAIN CONTENT ----------------

    def create_main_content(self):

        self.main = ctk.CTkScrollableFrame(
            self,
            fg_color=BG,
            corner_radius=0,
            scrollbar_button_color="#344B65",
            scrollbar_button_hover_color=TEAL
        )

        self.main.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=0,
            pady=0
        )

        self.main.grid_columnconfigure((0, 1, 2), weight=1)

        self.create_header()
        self.create_welcome_section()
        self.create_statistics()
        self.create_today_status()
        self.create_today_appointments()
        self.create_quick_access()

        self.update_notification_count()

    # ---------------- HEADER ----------------

    def create_header(self):

        header = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=30,
            pady=(25, 18)
        )

        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Dashboard",
            font=("Arial", 25, "bold"),
            text_color=WHITE
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header,
            text="HOSPITAL  /  DASHBOARD",
            font=("Arial", 10, "bold"),
            text_color=MUTED
        ).grid(row=1, column=0, sticky="w", pady=(5, 0))

        today = datetime.now().strftime("%d %B %Y")

        ctk.CTkLabel(
            header,
            text="📅  " + today,
            font=("Arial", 11, "bold"),
            text_color=TEAL
        ).grid(
            row=0,
            column=1,
            rowspan=2,
            padx=(10, 10)
        )

        self.notification_button = ctk.CTkButton(
            header,
            text="🔔  0",
            width=95,
            height=35,
            corner_radius=9,
            fg_color="#203C50",
            hover_color="#28576A",
            text_color=TEAL,
            font=("Arial", 11, "bold"),
            command=self.open_notifications
        )

        self.notification_button.grid(
            row=0,
            column=2,
            rowspan=2,
            padx=(5, 8)
        )

        ctk.CTkButton(
            header,
            text="↻ Refresh",
            width=95,
            height=35,
            fg_color="#26374D",
            hover_color="#344B65",
            text_color=WHITE,
            command=self.refresh_dashboard
        ).grid(
            row=0,
            column=3,
            rowspan=2
        )

    # ---------------- NOTIFICATIONS ----------------

    def get_notifications(self):

        notifications = []
        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            today = datetime.now().strftime("%Y-%m-%d")

            next_week = (
                datetime.now() + timedelta(days=7)
            ).strftime("%Y-%m-%d")

            cursor.execute("""
                SELECT p.name, a.appointment_time
                FROM appointments a
                JOIN patients p ON a.patient_id = p.id
                WHERE a.appointment_date = ?
                AND a.status = 'Scheduled'
                ORDER BY a.appointment_time ASC
            """, (today,))

            for patient, appointment_time in cursor.fetchall():

                notifications.append({
                    "title": "Today's Appointment",
                    "message": f"{patient} - Appointment at {appointment_time}",
                    "type": "appointment",
                    "color": TEAL
                })

            cursor.execute("""
                SELECT p.name, a.appointment_date,
                       a.appointment_time
                FROM appointments a
                JOIN patients p ON a.patient_id = p.id
                WHERE a.appointment_date > ?
                AND a.appointment_date <= ?
                AND a.status = 'Scheduled'
                ORDER BY a.appointment_date ASC,
                         a.appointment_time ASC
            """, (today, next_week))

            for patient, appointment_date, appointment_time in cursor.fetchall():

                notifications.append({
                    "title": "Upcoming Appointment",
                    "message": f"{patient} - {appointment_date} at {appointment_time}",
                    "type": "upcoming",
                    "color": BLUE
                })

            if self.has_access("billing"):

                cursor.execute("""
                    SELECT p.name, b.total_amount
                    FROM billing b
                    JOIN patients p ON b.patient_id = p.id
                    WHERE b.payment_status = 'Pending'
                    ORDER BY b.bill_date DESC
                """)

                for patient, total_amount in cursor.fetchall():

                    notifications.append({
                        "title": "Pending Bill",
                        "message": (
                            f"{patient} - Amount: "
                            f"LKR {float(total_amount or 0):,.2f}"
                        ),
                        "type": "billing",
                        "color": "#E8B65D"
                    })

        except sqlite3.Error as error:
            print("Notification database error:", error)

        finally:
            if connection:
                connection.close()

        return notifications

    def update_notification_count(self):

        notifications = self.get_notifications()

        self.notification_count = len(notifications)

        display_count = (
            "99+" if self.notification_count > 99
            else str(self.notification_count)
        )

        self.notification_button.configure(
            text=f"🔔  {display_count}"
        )

    def open_notifications(self):

        notifications = self.get_notifications()

        self.notification_count = len(notifications)

        popup = ctk.CTkToplevel(self)
        popup.title("MediCore Notifications")
        popup.geometry("550x560")
        popup.configure(fg_color=BG)
        popup.resizable(False, True)

        popup.transient(self.winfo_toplevel())
        popup.grab_set()

        heading = ctk.CTkFrame(
            popup,
            fg_color="transparent"
        )

        heading.pack(fill="x", padx=22, pady=(22, 12))

        ctk.CTkLabel(
            heading,
            text="Notifications",
            font=("Arial", 23, "bold"),
            text_color=WHITE
        ).pack(side="left")

        ctk.CTkLabel(
            heading,
            text=f"{len(notifications)} alerts",
            font=("Arial", 11, "bold"),
            text_color=TEAL
        ).pack(side="right")

        notification_list = ctk.CTkScrollableFrame(
            popup,
            fg_color=CARD,
            corner_radius=12
        )

        notification_list.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(5, 15)
        )

        if not notifications:

            ctk.CTkLabel(
                notification_list,
                text="You are all caught up!",
                font=("Arial", 17, "bold"),
                text_color=TEAL
            ).pack(pady=(80, 8))

            ctk.CTkLabel(
                notification_list,
                text="No notifications available.",
                font=("Arial", 12),
                text_color=MUTED
            ).pack(pady=5)

        else:

            for notification in notifications:

                item = ctk.CTkFrame(
                    notification_list,
                    fg_color=SIDEBAR,
                    corner_radius=10,
                    border_width=1,
                    border_color=CARD_BORDER
                )

                item.pack(fill="x", padx=7, pady=6)

                ctk.CTkLabel(
                    item,
                    text=notification["title"],
                    font=("Arial", 13, "bold"),
                    text_color=notification["color"]
                ).pack(anchor="w", padx=14, pady=(12, 4))

                ctk.CTkLabel(
                    item,
                    text=notification["message"],
                    font=("Arial", 11),
                    text_color=WHITE,
                    wraplength=460,
                    justify="left"
                ).pack(anchor="w", padx=14, pady=(0, 12))

        ctk.CTkButton(
            popup,
            text="Close",
            height=38,
            width=110,
            fg_color="#26374D",
            hover_color="#344B65",
            text_color=WHITE,
            command=popup.destroy
        ).pack(pady=(0, 18))

    # ---------------- WELCOME SECTION ----------------

    def create_welcome_section(self):

        welcome = ctk.CTkFrame(
            self.main,
            fg_color="#153448",
            corner_radius=16,
            height=240,
            border_width=1,
            border_color="#24566A"
        )

        welcome.grid(
            row=1,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=30,
            pady=(0, 25)
        )

        welcome.grid_propagate(False)

        image_path = os.path.join(
            ASSETS_PATH,
            "dashboard_bg.png"
        )

        try:
            bg_image = Image.open(image_path)

            self.welcome_bg = ctk.CTkImage(
                light_image=bg_image,
                dark_image=bg_image,
                size=(1100, 240)
            )

            bg_label = ctk.CTkLabel(
                welcome,
                text="",
                image=self.welcome_bg
            )

            bg_label.place(
                x=0,
                y=0,
                relwidth=1,
                relheight=1
            )

        except Exception as error:
            print("Background image error:", error)

        ctk.CTkLabel(
            welcome,
            text="Welcome back!",
            font=("Arial", 25, "bold"),
            text_color=WHITE,
            fg_color="transparent"
        ).place(relx=0.05, rely=0.40, anchor="w")

        ctk.CTkLabel(
            welcome,
            text="Manage hospital operations efficiently from one place.",
            font=("Arial", 12),
            text_color="#D5E5EF",
            fg_color="transparent"
        ).place(relx=0.05, rely=0.56, anchor="w")

        ctk.CTkLabel(
            welcome,
            text="MEDICORE",
            font=("Arial", 19, "bold"),
            text_color=TEAL,
            fg_color="transparent"
        ).place(relx=0.85, rely=0.50, anchor="center")

    # ---------------- STATISTICS ----------------

    def create_statistics(self):

        ctk.CTkLabel(
            self.main,
            text="Hospital Statistics",
            font=("Arial", 19, "bold"),
            text_color=WHITE
        ).grid(
            row=2,
            column=0,
            columnspan=3,
            sticky="w",
            padx=30,
            pady=(0, 15)
        )

        self.stat_card(
            3, 0, "TOTAL PATIENTS",
            self.get_count("patients"),
            "Registered patients", "👥", TEAL
        )

        self.stat_card(
            3, 1, "TOTAL DOCTORS",
            self.get_count("doctors"),
            "Doctor records", "🩺", BLUE
        )

        self.stat_card(
            3, 2, "TOTAL APPOINTMENTS",
            self.get_count("appointments"),
            "All appointments", "📅", TEAL
        )

        self.stat_card(
            4, 0, "MEDICAL RECORDS",
            self.get_count("medical_records"),
            "Patient medical records", "📋", BLUE
        )

        self.stat_card(
            4, 1, "TODAY'S APPOINTMENTS",
            self.get_today_count(),
            "All appointments today", "⏰", TEAL
        )

        self.stat_card(
            4, 2, "PENDING TODAY",
            self.get_today_status_count("Scheduled"),
            "Waiting / scheduled", "⌛", "#E8B65D"
        )

    def stat_card(
        self,
        row,
        column,
        title,
        count,
        subtitle,
        symbol,
        color
    ):

        card = ctk.CTkFrame(
            self.main,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=CARD_BORDER
        )

        card.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=8,
            pady=8,
            ipady=8
        )

        card.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        top.pack(fill="x", padx=16, pady=(15, 5))

        ctk.CTkLabel(
            top,
            text=title,
            font=("Arial", 10, "bold"),
            text_color=MUTED
        ).pack(side="left")

        ctk.CTkLabel(
            top,
            text=symbol,
            width=34,
            height=30,
            corner_radius=8,
            fg_color=DARK_TEAL,
            text_color=color,
            font=("Arial", 16, "bold")
        ).pack(side="right")

        value_label = ctk.CTkLabel(
            card,
            text=str(count),
            font=("Arial", 29, "bold"),
            text_color=WHITE
        )

        value_label.pack(anchor="w", padx=16, pady=(5, 0))

        self.stat_values[title] = value_label

        ctk.CTkLabel(
            card,
            text=subtitle,
            font=("Arial", 10),
            text_color=MUTED
        ).pack(anchor="w", padx=16, pady=(2, 15))

    # ---------------- TODAY STATUS ----------------

    def create_today_status(self):

        section = ctk.CTkFrame(
            self.main,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=CARD_BORDER
        )

        section.grid(
            row=5,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=30,
            pady=(20, 12)
        )

        section.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(
            section,
            text="Today's Appointment Status",
            font=("Arial", 18, "bold"),
            text_color=WHITE
        ).grid(
            row=0,
            column=0,
            columnspan=3,
            sticky="w",
            padx=18,
            pady=(17, 12)
        )

        self.status_values = {}

        statuses = [
            ("Scheduled", TEAL),
            ("Completed", BLUE),
            ("Cancelled", RED)
        ]

        for column, (status, color) in enumerate(statuses):

            item = ctk.CTkFrame(
                section,
                fg_color=SIDEBAR,
                corner_radius=10
            )

            item.grid(
                row=1,
                column=column,
                sticky="ew",
                padx=10,
                pady=(0, 16)
            )

            ctk.CTkLabel(
                item,
                text=status.upper(),
                font=("Arial", 10, "bold"),
                text_color=MUTED
            ).pack(pady=(12, 3))

            value = ctk.CTkLabel(
                item,
                text=str(self.get_today_status_count(status)),
                font=("Arial", 25, "bold"),
                text_color=color
            )

            value.pack(pady=(0, 12))

            self.status_values[status] = value

    # ---------------- TODAY APPOINTMENTS ----------------

    def create_today_appointments(self):

        panel = ctk.CTkFrame(
            self.main,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=CARD_BORDER
        )

        panel.grid(
            row=6,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=30,
            pady=12
        )

        panel.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        header.pack(fill="x", padx=18, pady=(12, 5))

        ctk.CTkLabel(
            header,
            text="Today's Appointments",
            font=("Arial", 18, "bold"),
            text_color=WHITE
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text=datetime.now().strftime("%Y-%m-%d"),
            font=("Arial", 11, "bold"),
            text_color=TEAL
        ).pack(side="right")

        self.today_list = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        self.today_list.pack(
            fill="x",
            padx=12,
            pady=(0, 8)
        )

        self.load_today_appointments()

    def load_today_appointments(self):

        for widget in self.today_list.winfo_children():
            widget.destroy()

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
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
                ORDER BY a.appointment_time ASC
            """, (today,))

            rows = cursor.fetchall()

            if not rows:

                ctk.CTkLabel(
                    self.today_list,
                    text="No appointments scheduled for today.",
                    font=("Arial", 13),
                    text_color=MUTED
                ).pack(pady=8)

                return

            for appointment in rows:

                (
                    appointment_id,
                    patient_name,
                    doctor_name,
                    appointment_time,
                    status
                ) = appointment

                self.create_today_appointment_card(
                    appointment_id,
                    patient_name,
                    doctor_name,
                    appointment_time,
                    status
                )

        except sqlite3.Error as error:

            ctk.CTkLabel(
                self.today_list,
                text=f"Could not load appointments: {error}",
                text_color=RED
            ).pack(pady=20)

            print("Today's appointments error:", error)

        finally:

            if connection:
                connection.close()

    def create_today_appointment_card(
        self,
        appointment_id,
        patient_name,
        doctor_name,
        appointment_time,
        status
    ):

        card = ctk.CTkFrame(
            self.today_list,
            fg_color=SIDEBAR,
            corner_radius=10
        )

        card.pack(
            fill="x",
            padx=4,
            pady=5
        )

        card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            card,
            text=appointment_time,
            font=("Arial", 14, "bold"),
            text_color=TEAL
        ).grid(
            row=0,
            column=0,
            rowspan=2,
            padx=15,
            pady=12
        )

        details = f"{patient_name}\nDr. {doctor_name}"

        ctk.CTkLabel(
            card,
            text=details,
            font=("Arial", 11),
            text_color=WHITE,
            justify="left",
            anchor="w"
        ).grid(
            row=0,
            column=1,
            sticky="w",
            pady=10
        )

        status_color = {
            "Scheduled": TEAL,
            "Completed": BLUE,
            "Cancelled": RED
        }.get(status, MUTED)

        ctk.CTkLabel(
            card,
            text=status,
            font=("Arial", 11, "bold"),
            text_color=status_color
        ).grid(
            row=0,
            column=2,
            padx=15,
            pady=12
        )

    # ---------------- QUICK ACCESS ----------------

    def create_quick_access(self):

        quick = ctk.CTkFrame(
            self.main,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=CARD_BORDER
        )

        quick.grid(
            row=7,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=30,
            pady=(12, 25)
        )

        ctk.CTkLabel(
            quick,
            text="Quick Access",
            font=("Arial", 19, "bold"),
            text_color=WHITE
        ).pack(anchor="w", padx=20, pady=(18, 12))

        buttons = ctk.CTkFrame(
            quick,
            fg_color="transparent"
        )

        buttons.pack(fill="x", padx=15, pady=(0, 18))

        available_buttons = [
            ("patients", "👥  Manage Patients", self.open_patients),
            ("doctors", "🩺  Manage Doctors", self.open_doctors),
            ("appointments", "📅  Manage Appointments", self.open_appointments),
            ("medical_records", "📋  Medical Records", self.open_medical_records),
            ("billing", "💳  Billing", self.open_billing),
            ("reports", "📊  Reports", self.open_reports),
            ("users", "👤  User Management", self.open_users),
            ("audit_logs", "📝  Audit Logs", self.open_audit_logs)
        ]

        allowed_buttons = [
            item for item in available_buttons
            if self.has_access(item[0])
        ]

        for column, (page, label, command) in enumerate(allowed_buttons):

            buttons.grid_columnconfigure(column, weight=1)

            self.quick_button(
                buttons,
                label,
                command,
                column
            )

    def quick_button(self, parent, text, command, column):

        button = ctk.CTkButton(
            parent,
            text=text,
            height=42,
            corner_radius=9,
            fg_color="#203C50",
            hover_color="#28576A",
            text_color=WHITE,
            font=("Arial", 11, "bold"),
            command=command
        )

        button.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=5,
            pady=5
        )

    # ---------------- DATABASE FUNCTIONS ----------------

    def get_count(self, table):

        allowed_tables = [
            "patients",
            "doctors",
            "appointments",
            "medical_records"
        ]

        if table not in allowed_tables:
            return 0

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute(f"SELECT COUNT(*) FROM {table}")

            result = cursor.fetchone()

            return result[0] if result else 0

        except sqlite3.Error as error:

            print("Dashboard database error:", error)
            return 0

        finally:

            if connection:
                connection.close()

    def get_today_count(self):

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            today = datetime.now().strftime("%Y-%m-%d")

            cursor.execute("""
                SELECT COUNT(*)
                FROM appointments
                WHERE appointment_date = ?
            """, (today,))

            result = cursor.fetchone()

            return result[0] if result else 0

        except sqlite3.Error as error:

            print("Today's appointment error:", error)
            return 0

        finally:

            if connection:
                connection.close()

    def get_today_status_count(self, status):

        connection = None

        try:
            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            today = datetime.now().strftime("%Y-%m-%d")

            cursor.execute("""
                SELECT COUNT(*)
                FROM appointments
                WHERE appointment_date = ?
                AND status = ?
            """, (today, status))

            result = cursor.fetchone()

            return result[0] if result else 0

        except sqlite3.Error as error:

            print("Appointment status error:", error)
            return 0

        finally:

            if connection:
                connection.close()

    # ---------------- REFRESH DASHBOARD ----------------

    def refresh_dashboard(self):

        self.stat_values["TOTAL PATIENTS"].configure(
            text=str(self.get_count("patients"))
        )

        self.stat_values["TOTAL DOCTORS"].configure(
            text=str(self.get_count("doctors"))
        )

        self.stat_values["TOTAL APPOINTMENTS"].configure(
            text=str(self.get_count("appointments"))
        )

        self.stat_values["MEDICAL RECORDS"].configure(
            text=str(self.get_count("medical_records"))
        )

        self.stat_values["TODAY'S APPOINTMENTS"].configure(
            text=str(self.get_today_count())
        )

        self.stat_values["PENDING TODAY"].configure(
            text=str(self.get_today_status_count("Scheduled"))
        )

        for status, value in self.status_values.items():

            value.configure(
                text=str(self.get_today_status_count(status))
            )

        self.load_today_appointments()
        self.update_notification_count()

        print("Dashboard refreshed successfully!")

    # ---------------- NAVIGATION ----------------

    def show_dashboard_message(self):
        print("Already on Dashboard")

    def open_patients(self):
        if self.has_access("patients"):
            self.app.show_patients(self.role)

    def open_doctors(self):
        if self.has_access("doctors"):
            self.app.show_doctors(self.role)

    def open_appointments(self):
        if self.has_access("appointments"):
            self.app.show_appointments(self.role)

    def open_medical_records(self):
        if self.has_access("medical_records"):
            self.app.show_medical_records(self.role)

    def open_reports(self):
        if self.has_access("reports"):
            self.app.show_reports(self.role)

    def open_billing(self):
        if self.has_access("billing"):
            self.app.show_billing(self.role)

    def open_users(self):
        if self.has_access("users"):
            self.app.show_users(self.role)

    def open_audit_logs(self):
        if self.has_access("audit_logs"):
            self.app.show_audit_logs(self.role)

    def logout(self):
        self.app.show_login()
