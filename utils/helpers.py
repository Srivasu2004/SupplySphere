
from datetime import datetime


def format_currency(amount):
    return f"₹{amount:,.2f}"


def current_date():
    return datetime.now().strftime("%Y-%m-%d")


def generate_tracking_number():
    return "SS" + datetime.now().strftime("%Y%m%d%H%M%S")


def validate_email(email):
    return "@" in email and "." in email.split("@")[-1]


def validate_phone(phone):
    return phone.isdigit() and len(phone) == 10
