import enum


class LogTopicEnum(str, enum.Enum):
    payments = "payments"
    errors = "errors"
    users = "users"
    storage = "storage"
    orders = "orders"
    inquiries = "inquiries"
    jobs = "jobs"
