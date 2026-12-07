
import customtkinter as ctk
import tkinter as tk
import sqlite3
import os

from PIL import Image, ImageTk
from database import verify_password, log_action


BASE_PATH = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DB_PATH = os.path.join(BASE_PATH, "hospital.db")
BG_PATH = os.path.join(BASE_PATH, "assets", "login_bg.png")


BG = "#0B1422"
CARD = "#142338"
TEAL = "#28C7B7"
WHITE = "#F4F7FB"
MUTED = "#9EADC1"


class LoginPage(ctk.CTkFrame):

    def __init__(self, app):
        super().__init__(app, fg_color=BG)

        self.app = app
        self.original_background = None
        self.background_photo = None
        self.background_image_id = None
        self.resize_job = None

        try:
            self.original_background = Image.open(
                BG_PATH
            ).convert("RGB")

            print("Login background loaded successfully!")

        except Exception as error:
            print("Background loading error:", error)

        self.background_canvas = tk.Canvas(
            self,
            bg=BG,
            highlightthickness=0,
            borderwidth=0
        )

        self.background_canvas.place(
            x=0,
            y=0,
            relwidth=1,
            relheight=1
        )

        self.background_canvas.bind(
            "<Configure>",
            self.on_background_resize
        )

        self.login_card = ctk.CTkFrame(
            self,
            width=470,
            height=540,
            fg_color=CARD,
            corner_radius=22,
            border_width=1,
            border_color="#30445B"
        )

        self.login_card.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        self.login_card.pack_propagate(False)

        logo = ctk.CTkLabel(
            self.login_card,
            text="✚",
            font=("Arial", 48, "bold"),
            text_color=TEAL
        )
        logo.pack(pady=(35, 0))

        title = ctk.CTkLabel(
            self.login_card,
            text="MEDICORE",
            font=("Arial", 30, "bold"),
            text_color=WHITE
        )
        title.pack(pady=(5, 3))

        subtitle = ctk.CTkLabel(
            self.login_card,
            text="HOSPITAL MANAGEMENT SYSTEM",
            font=("Arial", 11, "bold"),
            text_color=MUTED
        )
        subtitle.pack(pady=(0, 25))

        welcome = ctk.CTkLabel(
            self.login_card,
            text="Welcome Back",
            font=("Arial", 23, "bold"),
            text_color=WHITE
        )
        welcome.pack(pady=(0, 5))

        description = ctk.CTkLabel(
            self.login_card,
            text="Login to continue to your account",
            font=("Arial", 13),
            text_color=MUTED
        )
        description.pack(pady=(0, 20))

        username_label = ctk.CTkLabel(
            self.login_card,
            text="Username",
            font=("Arial", 13, "bold"),
            text_color=WHITE
        )
        username_label.pack(anchor="w", padx=60)

        self.username_entry = ctk.CTkEntry(
            self.login_card,
            width=350,
            height=45,
            placeholder_text="Enter your username",
            corner_radius=10,
            border_color="#30445B",
            fg_color="#0F1C2D",
            text_color=WHITE
        )
        self.username_entry.pack(pady=(7, 15))

        password_label = ctk.CTkLabel(
            self.login_card,
            text="Password",
            font=("Arial", 13, "bold"),
            text_color=WHITE
        )
        password_label.pack(anchor="w", padx=60)

        self.password_entry = ctk.CTkEntry(
            self.login_card,
            width=350,
            height=45,
            placeholder_text="Enter your password",
            show="*",
            corner_radius=10,
            border_color="#30445B",
            fg_color="#0F1C2D",
            text_color=WHITE
        )
        self.password_entry.pack(pady=(7, 10))

        self.message_label = ctk.CTkLabel(
            self.login_card,
            text="",
            text_color="#FF7070",
            font=("Arial", 12)
        )
        self.message_label.pack(pady=5)

        login_button = ctk.CTkButton(
            self.login_card,
            text="LOGIN  →",
            width=350,
            height=48,
            corner_radius=10,
            fg_color=TEAL,
            hover_color="#1FA99C",
            text_color="#071A20",
            font=("Arial", 15, "bold"),
            command=self.login
        )
        login_button.pack(pady=(10, 15))

        footer = ctk.CTkLabel(
            self.login_card,
            text="Secure Hospital Management System",
            font=("Arial", 11),
            text_color=MUTED
        )
        footer.pack(pady=(5, 0))

        self.password_entry.bind(
            "<Return>",
            lambda event: self.login()
        )

        self.username_entry.focus()

        self.after(300, self.update_background)

    def on_background_resize(self, event):

        if self.resize_job is not None:
            self.after_cancel(self.resize_job)

        self.resize_job = self.after(
            100,
            self.update_background
        )

    def update_background(self):

        self.resize_job = None

        if self.original_background is None:
            return

        width = self.background_canvas.winfo_width()
        height = self.background_canvas.winfo_height()

        if width <= 1 or height <= 1:
            return

        try:

            resized = self.original_background.resize(
                (width, height),
                Image.Resampling.LANCZOS
            )

            self.background_photo = ImageTk.PhotoImage(
                resized
            )

            if self.background_image_id is None:

                self.background_image_id = (
                    self.background_canvas.create_image(
                        0,
                        0,
                        image=self.background_photo,
                        anchor="nw"
                    )
                )

            else:

                self.background_canvas.itemconfigure(
                    self.background_image_id,
                    image=self.background_photo
                )

            self.background_canvas.tag_lower(
                self.background_image_id
            )

            self.login_card.lift()

        except Exception as error:

            print("Background display error:", error)

    def login(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:

            self.message_label.configure(
                text="Please enter username and password."
            )
            return

        connection = None

        try:

            connection = sqlite3.connect(DB_PATH)

            connection.execute(
                "PRAGMA foreign_keys = ON"
            )

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT password, role, is_active
                FROM users
                WHERE username = ?
                """,
                (username,)
            )

            user = cursor.fetchone()

            if user and verify_password(password, user[0]):

                role = user[1]
                is_active = user[2]

                if not is_active:

                    log_action(
                        username,
                        role,
                        "Deactivated Login Attempt",
                        "Authentication",
                        None,
                        "Inactive account attempted to login"
                    )

                    self.message_label.configure(
                        text="Your account has been deactivated.\nPlease contact the administrator."
                    )

                    return

                # Store the logged-in user's identity
                self.app.current_username = username
                self.app.current_role = role

                log_action(
                    username,
                    role,
                    "Login",
                    "Authentication",
                    None,
                    "User logged in successfully"
                )

                self.message_label.configure(
                    text=""
                )

                self.app.show_dashboard(role)

            else:

                failed_role = user[1] if user else "unknown"

                log_action(
                    username,
                    failed_role,
                    "Failed Login",
                    "Authentication",
                    None,
                    "Invalid username or password"
                )

                self.message_label.configure(
                    text="Invalid username or password."
                )

        except sqlite3.Error as error:

            print("Login Error:", error)

            self.message_label.configure(
                text="Database error."
            )

        except Exception as error:

            print("Unexpected Login Error:", error)

            self.message_label.configure(
                text="Something went wrong. Please try again."
            )

        finally:

            if connection:
                connection.close()
