
import customtkinter as ctk
from tkinter import messagebox

from database import get_audit_logs


BG = "#0B1422"
SIDEBAR = "#111E30"
CARD = "#17263A"
BORDER = "#26374D"
TEAL = "#28C7B7"
WHITE = "#F4F7FB"
MUTED = "#9EADC1"
RED = "#E85D75"


class AuditLogsPage(ctk.CTkFrame):

    def __init__(self, parent, role="admin"):
        super().__init__(parent, fg_color=BG)

        self.app = parent
        self.role = str(role).strip().lower()

        if self.role != "admin":
            messagebox.showerror(
                "Access Denied",
                "Only Admin can view Audit Logs."
            )
            return

        self.create_ui()
        self.load_logs()

    # ---------------- UI ----------------

    def create_ui(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        header.pack(fill="x", padx=30, pady=(25, 15))

        header.grid_columnconfigure(0, weight=1)

        title_frame = ctk.CTkFrame(
            header,
            fg_color="transparent"
        )
        title_frame.grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            title_frame,
            text="Audit Logs",
            font=("Arial", 28, "bold"),
            text_color=WHITE
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame,
            text="Monitor system activities and user actions",
            font=("Arial", 13),
            text_color=MUTED
        ).pack(anchor="w", pady=(5, 0))

        ctk.CTkButton(
            header,
            text="← Back to Dashboard",
            width=170,
            height=40,
            corner_radius=9,
            fg_color="#263B50",
            hover_color="#30445B",
            text_color=WHITE,
            command=self.back_to_dashboard
        ).grid(row=0, column=1, sticky="e")

        # Search section

        search_frame = ctk.CTkFrame(
            self,
            fg_color=CARD,
            corner_radius=12
        )
        search_frame.pack(fill="x", padx=30, pady=10)

        self.search_entry = ctk.CTkEntry(
            search_frame,
            height=40,
            placeholder_text="Search username, action, role or details...",
            fg_color=BG,
            border_color=BORDER,
            text_color=WHITE
        )
        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=15,
            pady=15
        )

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.load_logs()
        )

        ctk.CTkButton(
            search_frame,
            text="Refresh",
            width=100,
            height=40,
            fg_color=TEAL,
            hover_color="#1FA99C",
            text_color="#071A20",
            command=self.load_logs
        ).pack(side="right", padx=(0, 15), pady=15)

        # Log count

        self.count_label = ctk.CTkLabel(
            self,
            text="Total Records: 0",
            font=("Arial", 13, "bold"),
            text_color=TEAL
        )
        self.count_label.pack(anchor="w", padx=35, pady=(10, 5))

        # Logs area

        self.logs_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=CARD,
            corner_radius=14
        )
        self.logs_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(5, 25)
        )

    # ---------------- NAVIGATION ----------------

    def back_to_dashboard(self):
        self.app.show_dashboard(self.role)

    # ---------------- LOAD LOGS ----------------

    def load_logs(self):

        for widget in self.logs_frame.winfo_children():
            widget.destroy()

        try:
            logs = get_audit_logs(limit=500)

            search_text = self.search_entry.get().strip().lower()

            if search_text:
                logs = [
                    log for log in logs
                    if search_text in " ".join(
                        str(value or "") for value in log
                    ).lower()
                ]

            self.count_label.configure(
                text=f"Total Records: {len(logs)}"
            )

            if not logs:
                ctk.CTkLabel(
                    self.logs_frame,
                    text="No audit records found.",
                    font=("Arial", 15),
                    text_color=MUTED
                ).pack(pady=40)
                return

            self.create_table_header()

            for log in logs:
                self.create_log_row(log)

        except Exception as error:

            messagebox.showerror(
                "Audit Logs Error",
                str(error)
            )

    # ---------------- TABLE HEADER ----------------

    def create_table_header(self):

        header = ctk.CTkFrame(
            self.logs_frame,
            fg_color=SIDEBAR,
            corner_radius=8
        )
        header.pack(fill="x", padx=5, pady=(5, 8))

        columns = [
            ("ID", 45),
            ("Username", 110),
            ("Role", 90),
            ("Action", 145),
            ("Entity", 100),
            ("Details", 230),
            ("Date / Time", 145)
        ]

        for column, (label, width) in enumerate(columns):

            header.grid_columnconfigure(column, weight=1)

            ctk.CTkLabel(
                header,
                text=label,
                width=width,
                font=("Arial", 11, "bold"),
                text_color=TEAL
            ).grid(
                row=0,
                column=column,
                sticky="w",
                padx=7,
                pady=13
            )

    # ---------------- LOG ROW ----------------

    def create_log_row(self, log):

        (
            log_id,
            username,
            role,
            action,
            entity_type,
            entity_id,
            details,
            created_at
        ) = log

        row = ctk.CTkFrame(
            self.logs_frame,
            fg_color=BG,
            corner_radius=8
        )
        row.pack(fill="x", padx=5, pady=4)

        entity = entity_type or "-"

        if entity_id is not None:
            entity = f"{entity} #{entity_id}"

        values = [
            log_id,
            username,
            role,
            action,
            entity,
            details or "-",
            created_at or "-"
        ]

        widths = [45, 110, 90, 145, 100, 230, 145]

        for column, value in enumerate(values):

            color = WHITE

            if action == "Failed Login":
                color = RED
            elif action in ("Login", "User Created", "Account Activated"):
                color = TEAL

            label = ctk.CTkLabel(
                row,
                text=str(value),
                width=widths[column],
                font=("Arial", 10),
                text_color=color,
                anchor="w",
                justify="left",
                wraplength=220
            )

            label.grid(
                row=0,
                column=column,
                sticky="w",
                padx=7,
                pady=12
            )
