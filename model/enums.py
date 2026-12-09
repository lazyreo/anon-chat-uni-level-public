import enum


class LogTopicEnum(str, enum.Enum):
    payments = "payments"
    errors = "errors"
    users = "users"
    storage = "storage"
    orders = "orders"
    inquiries = "inquiries"
    jobs = "jobs"


class UserState(str, enum.Enum):
    none = "none"
    awaiting_email = "awaiting_email"
    awaiting_code = "awaiting_code"
    editing_nickname = "editing_nickname"
    editing_gender = "editing_gender"
    editing_grade = "editing_grade"
    editing_school = "editing_school"
    editing_interests = "editing_interests"
    reporting = "reporting"
    admin_add_domain = "admin_add_domain"
    admin_remove_domain = "admin_remove_domain"
    admin_ban_email = "admin_ban_email"
    admin_unban_email = "admin_unban_email"


class ReportStatus(str, enum.Enum):
    open = "open"
    resolved = "resolved"
