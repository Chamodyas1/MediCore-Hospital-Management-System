
import customtkinter as ctk
import sqlite3
from tkinter import messagebox

from database import hash_password, DB_PATH, log_action


BG = "#0B1422"
CARD = "#17263A"
TEAL = "#28C7B7"
WHITE = "#F4F7FB"
MUTED = "#9EADC1"
GREEN = "#35C98A"
RED = "#E85D5D"


class UsersPage(ctk.CTkFrame):

    def __init__(self, parent, role="admin"):
        super().__init__(parent, fg_color=BG)

        self.app = parent
        self.role = str(role).strip().lower()

        if self.role != "admin":
            messagebox.showerror(
                "Access Denied",
                "Only Admin can manage user accounts."
            )
            return

        self.create_ui()
        self.load_users()

    def get_actor(self):
        return (
            getattr(self.app, "current_username", None)
            or self.role
        )

    # ---------------- CREATE UI ----------------

    def create_ui(self):

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 10))
        header.grid_columnconfigure(0, weight=1)

        title_frame = ctk.CTkFrame(
            header,
            fg_color="transparent"
        )
        title_frame.grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            title_frame,
            text="User Management",
            font=("Arial", 28, "bold"),
            text_color=WHITE
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame,
            text="Create and manage Doctor and Receptionist accounts",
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
            font=("Arial", 12, "bold"),
            command=self.back_to_dashboard
        ).grid(row=0, column=1, sticky="e")

        # Create account form

        form = ctk.CTkFrame(
            self,
            fg_color=CARD,
            corner_radius=15
        )
        form.pack(fill="x", padx=30, pady=15)

        ctk.CTkLabel(
            form,
            text="Create New Account",
            font=("Arial", 19, "bold"),
            text_color=WHITE
        ).pack(anchor="w", padx=25, pady=(20, 15))

        self.username_entry = ctk.CTkEntry(
            form,
            height=42,
            placeholder_text="Enter username",
            fg_color=BG,
            border_color="#30445B",
            text_color=WHITE
        )
        self.username_entry.pack(fill="x", padx=25, pady=7)

        self.password_entry = ctk.CTkEntry(
            form,
            height=42,
            placeholder_text="Enter password",
            show="*",
            fg_color=BG,
            border_color="#30445B",
            text_color=WHITE
        )
        self.password_entry.pack(fill="x", padx=25, pady=7)

        self.role_menu = ctk.CTkOptionMenu(
            form,
            values=["doctor", "receptionist"],
            height=40,
            fg_color="#263B50",
            button_color=TEAL,
            button_hover_color="#1FA99C",
            text_color=WHITE
        )
        self.role_menu.pack(fill="x", padx=25, pady=7)

        ctk.CTkButton(
            form,
            text="CREATE ACCOUNT",
            height=43,
            fg_color=TEAL,
            hover_color="#1FA99C",
            text_color="#071A20",
            font=("Arial", 13, "bold"),
            command=self.create_account
        ).pack(fill="x", padx=25, pady=(12, 22))

        # Registered accounts

        list_header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        list_header.pack(fill="x", padx=30, pady=(15, 5))

        ctk.CTkLabel(
            list_header,
            text="Registered Accounts",
            font=("Arial", 20, "bold"),
            text_color=WHITE
        ).pack(side="left")

        ctk.CTkButton(
            list_header,
            text="Refresh",
            width=100,
            fg_color="#263B50",
            hover_color="#30445B",
            command=self.load_users
        ).pack(side="right")

        self.users_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=CARD,
            corner_radius=15
        )
        self.users_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(5, 25)
        )

    # ---------------- NAVIGATION ----------------

    def back_to_dashboard(self):
        self.app.show_dashboard(self.role)

    # ---------------- CREATE ACCOUNT ----------------

    def create_account(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        role = self.role_menu.get().strip().lower()

        if not username or not password:
            messagebox.showwarning(
                "Missing Details",
                "Please enter username and password."
            )
            return

        if len(password) < 8:
            messagebox.showwarning(
                "Weak Password",
                "Password must contain at least 8 characters."
            )
            return

        if role not in ("doctor", "receptionist"):
            messagebox.showerror(
                "Invalid Role",
                "Select a valid account role."
            )
            return

        try:

            with sqlite3.connect(DB_PATH) as connection:

                cursor = connection.cursor()

                cursor.execute(
                    """
                    INSERT INTO users (username, password, role)
                    VALUES (?, ?, ?)
                    """,
                    (username, hash_password(password), role)
                )

                new_user_id = cursor.lastrowid

            log_action(
                self.get_actor(),
                self.role,
                "User Created",
                "User",
                new_user_id,
                f"Created {role} account: {username}"
            )

            messagebox.showinfo(
                "Success",
                f"{role.title()} account created successfully."
            )

            self.username_entry.delete(0, "end")
            self.password_entry.delete(0, "end")

            self.load_users()

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Duplicate Username",
                "This username already exists."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ---------------- LOAD USERS ----------------

    def load_users(self):

        for widget in self.users_frame.winfo_children():
            widget.destroy()

        try:

            with sqlite3.connect(DB_PATH) as connection:

                cursor = connection.cursor()

                cursor.execute("""
                    SELECT id, username, role, is_active
                    FROM users
                    WHERE role IN ('doctor', 'receptionist')
                    ORDER BY id DESC
                """)

                users = cursor.fetchall()

            if not users:

                ctk.CTkLabel(
                    self.users_frame,
                    text="No Doctor or Receptionist accounts found.",
                    text_color=MUTED,
                    font=("Arial", 14)
                ).pack(pady=25)

                return

            for user_id, username, role, is_active in users:

                self.create_user_row(
                    user_id,
                    username,
                    role,
                    bool(is_active)
                )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ---------------- USER ROW ----------------

    def create_user_row(
        self,
        user_id,
        username,
        role,
        is_active
    ):

        row = ctk.CTkFrame(
            self.users_frame,
            fg_color=BG,
            corner_radius=10
        )
        row.pack(fill="x", padx=10, pady=6)

        details = ctk.CTkFrame(
            row,
            fg_color="transparent"
        )
        details.pack(
            side="left",
            fill="x",
            expand=True,
            padx=15,
            pady=12
        )

        ctk.CTkLabel(
            details,
            text=username,
            font=("Arial", 15, "bold"),
            text_color=WHITE
        ).pack(anchor="w")

        ctk.CTkLabel(
            details,
            text=f"Role: {role.title()}  |  ID: {user_id}",
            font=("Arial", 12),
            text_color=MUTED
        ).pack(anchor="w", pady=(3, 0))

        status_text = "● Active" if is_active else "● Inactive"
        status_color = GREEN if is_active else RED

        ctk.CTkLabel(
            details,
            text=status_text,
            font=("Arial", 12, "bold"),
            text_color=status_color
        ).pack(anchor="w", pady=(4, 0))

        ctk.CTkButton(
            row,
            text="Reset Password",
            width=125,
            height=34,
            fg_color="#263B50",
            hover_color="#30445B",
            command=lambda uid=user_id, name=username:
                self.reset_password(uid, name)
        ).pack(side="right", padx=(5, 12))

        if is_active:

            ctk.CTkButton(
                row,
                text="Deactivate",
                width=105,
                height=34,
                fg_color=RED,
                hover_color="#C94444",
                text_color=WHITE,
                command=lambda uid=user_id, name=username:
                    self.deactivate_account(uid, name)
            ).pack(side="right", padx=5)

        else:

            ctk.CTkButton(
                row,
                text="Activate",
                width=105,
                height=34,
                fg_color=GREEN,
                hover_color="#259B68",
                text_color=WHITE,
                command=lambda uid=user_id, name=username:
                    self.activate_account(uid, name)
            ).pack(side="right", padx=5)

    # ---------------- DEACTIVATE ----------------

    def deactivate_account(self, user_id, username):

        confirm = messagebox.askyesno(
            "Confirm Deactivation",
            f"Are you sure you want to deactivate '{username}'?"
        )

        if not confirm:
            return

        try:

            with sqlite3.connect(DB_PATH) as connection:

                cursor = connection.cursor()

                cursor.execute(
                    """
                    UPDATE users
                    SET is_active = 0
                    WHERE id = ?
                    AND role IN ('doctor', 'receptionist')
                    """,
                    (user_id,)
                )

                if cursor.rowcount == 0:
                    messagebox.showerror(
                        "Error",
                        "Account could not be deactivated."
                    )
                    return

            log_action(
                self.get_actor(),
                self.role,
                "Account Deactivated",
                "User",
                user_id,
                f"Deactivated account: {username}"
            )

            messagebox.showinfo(
                "Account Deactivated",
                f"{username}'s account has been deactivated."
            )

            self.load_users()

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ---------------- ACTIVATE ----------------

    def activate_account(self, user_id, username):

        confirm = messagebox.askyesno(
            "Confirm Activation",
            f"Do you want to activate '{username}'?"
        )

        if not confirm:
            return

        try:

            with sqlite3.connect(DB_PATH) as connection:

                cursor = connection.cursor()

                cursor.execute(
                    """
                    UPDATE users
                    SET is_active = 1
                    WHERE id = ?
                    AND role IN ('doctor', 'receptionist')
                    """,
                    (user_id,)
                )

                if cursor.rowcount == 0:
                    messagebox.showerror(
                        "Error",
                        "Account could not be activated."
                    )
                    return

            log_action(
                self.get_actor(),
                self.role,
                "Account Activated",
                "User",
                user_id,
                f"Activated account: {username}"
            )

            messagebox.showinfo(
                "Account Activated",
                f"{username}'s account has been activated."
            )

            self.load_users()

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ---------------- RESET PASSWORD ----------------

    def reset_password(self, user_id, username):

        dialog = ctk.CTkInputDialog(
            text=f"Enter a new password for {username}:",
            title="Reset Password"
        )

        new_password = dialog.get_input()

        if not new_password:
            return

        if len(new_password) < 8:
            messagebox.showwarning(
                "Weak Password",
                "Password must contain at least 8 characters."
            )
            return

        try:

            with sqlite3.connect(DB_PATH) as connection:

                connection.execute(
                    """
                    UPDATE users
                    SET password = ?
                    WHERE id = ?
                    """,
                    (hash_password(new_password), user_id)
                )

            log_action(
                self.get_actor(),
                self.role,
                "Password Reset",
                "User",
                user_id,
                f"Password reset for account: {username}"
            )

            messagebox.showinfo(
                "Success",
                "Password updated successfully."
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )
