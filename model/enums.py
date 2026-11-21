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
    editing_grade = "editing_grade"
    editing_interests = "editing_interests"
    reporting = "reporting"


class ReportStatus(str, enum.Enum):
    open = "open"
    resolved = "resolved"