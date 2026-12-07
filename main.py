
import customtkinter as ctk
from tkinter import messagebox

from pages.login import LoginPage
from pages.dashboard import DashboardPage
from pages.patients import PatientsPage
from pages.doctors import DoctorsPage
from pages.appointments import AppointmentsPage
from pages.medical_records import MedicalRecordsPage
from pages.reports import ReportsPage
from pages.billing import BillingPage
from pages.users import UsersPage
from pages.audit_logs import AuditLogsPage

from database import initialize_database
from permissions import can_access_page, normalize_role


BG = "#0B1422"


class HospitalApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("MediCore | Hospital Management System")
        self.state("zoomed")
        self.minsize(1100, 650)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.configure(fg_color=BG)
        self.resizable(True, True)

        self.current_role = None
        self.current_username = None

        self.show_login()

    def clear_page(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_login(self):
        self.current_role = None
        self.current_username = None

        self.clear_page()

        login_page = LoginPage(self)
        login_page.pack(fill="both", expand=True)

    def show_dashboard(self, role):
        role = normalize_role(role)

        if not can_access_page(role, "dashboard"):
            messagebox.showerror(
                "Access Denied",
                "You cannot access the Dashboard."
            )
            return

        self.current_role = role
        self.clear_page()

        dashboard_page = DashboardPage(self, role)
        dashboard_page.pack(fill="both", expand=True)

    def check_access(self, role, page):

        role = normalize_role(role)

        if role != self.current_role:
            messagebox.showerror(
                "Access Denied",
                "Invalid user session. Please login again."
            )
            self.show_login()
            return False

        if not can_access_page(role, page):
            messagebox.showerror(
                "Access Denied",
                f"You do not have permission to access {page.replace('_', ' ').title()}."
            )
            return False

        return True

    def show_patients(self, role):

        if not self.check_access(role, "patients"):
            return

        self.clear_page()

        patients_page = PatientsPage(self, role)
        patients_page.pack(fill="both", expand=True)

    def show_doctors(self, role):

        if not self.check_access(role, "doctors"):
            return

        self.clear_page()

        doctors_page = DoctorsPage(self, role)
        doctors_page.pack(fill="both", expand=True)

    def show_appointments(self, role):

        if not self.check_access(role, "appointments"):
            return

        self.clear_page()

        appointments_page = AppointmentsPage(self, role)
        appointments_page.pack(fill="both", expand=True)

    def show_medical_records(self, role):

        if not self.check_access(role, "medical_records"):
            return

        self.clear_page()

        medical_records_page = MedicalRecordsPage(self, role)
        medical_records_page.pack(fill="both", expand=True)

    def show_reports(self, role):

        if not self.check_access(role, "reports"):
            return

        self.clear_page()

        reports_page = ReportsPage(self, role)
        reports_page.pack(fill="both", expand=True)

    def show_billing(self, role):

        if not self.check_access(role, "billing"):
            return

        self.clear_page()

        billing_page = BillingPage(self, role)
        billing_page.pack(fill="both", expand=True)

    def show_users(self, role):

        if not self.check_access(role, "users"):
            return

        self.clear_page()

        users_page = UsersPage(self, role)
        users_page.pack(fill="both", expand=True)

    # ---------------- AUDIT LOGS ----------------

    def show_audit_logs(self, role):

        if not self.check_access(role, "audit_logs"):
            return

        self.clear_page()

        audit_page = AuditLogsPage(self, role)
        audit_page.pack(fill="both", expand=True)


if __name__ == "__main__":

    initialize_database()

    app = HospitalApp()
    app.mainloop()
