
# MediCore Hospital Management System
# Role-Based Access Control (RBAC)

ROLE_PERMISSIONS = {
    "admin": {
        "dashboard.view",

        "patients.view",
        "patients.create",
        "patients.update",
        "patients.delete",

        "doctors.view",
        "doctors.create",
        "doctors.update",
        "doctors.delete",

        "appointments.view",
        "appointments.create",
        "appointments.update",
        "appointments.cancel",
        "appointments.queue_update",

        "medical_records.view",
        "medical_records.create",
        "medical_records.update",
        "medical_records.delete",

        "billing.view",
        "billing.create",
        "billing.mark_paid",
        "billing.export",

        "reports.view",
        "reports.export",

        "users.view",

        "audit_logs.view"
    },

    "receptionist": {
        "dashboard.view",

        "patients.view",
        "patients.create",
        "patients.update",
        "patients.delete",

        "doctors.view",
        "doctors.create",
        "doctors.update",
        "doctors.delete",

        "appointments.view",
        "appointments.create",
        "appointments.update",
        "appointments.cancel",
        "appointments.queue_update",

        "billing.view",
        "billing.create",
        "billing.mark_paid",
        "billing.export"
    },

    "doctor": {
        "dashboard.view",

        "patients.view",

        "appointments.view",
        "appointments.queue_update",

        "medical_records.view",
        "medical_records.create",
        "medical_records.update"
    }
}


def normalize_role(role):
    if not role:
        return ""

    return str(role).strip().lower().replace(" ", "_")


def has_permission(role, permission):
    role = normalize_role(role)

    user_permissions = ROLE_PERMISSIONS.get(role, set())

    return permission in user_permissions


def can_access_page(role, page):
    role = normalize_role(role)
    page = str(page).strip().lower()

    return has_permission(role, f"{page}.view")


def get_allowed_pages(role):
    role = normalize_role(role)

    permissions = ROLE_PERMISSIONS.get(role, set())

    return sorted({
        permission.split(".")[0]
        for permission in permissions
        if permission.endswith(".view")
    })


def require_permission(role, permission):
    if not has_permission(role, permission):
        raise PermissionError(
            "You do not have permission to perform this action."
        )


def get_role_display_name(role):
    names = {
        "admin": "Admin",
        "receptionist": "Receptionist",
        "doctor": "Doctor"
    }

    return names.get(normalize_role(role), "Unknown")
