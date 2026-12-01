"""
Input validation utilities
"""
import re
from datetime import datetime


def validate_email(email):
    """
    Validate email format

    Args:
        email (str): Email address to validate

    Returns:
        tuple: (is_valid, error_message)
    """
    if not email or not isinstance(email, str):
        return False, "Email is required"

    email = email.strip()

    # Basic email regex
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if not re.match(email_regex, email):
        return False, "Invalid email format"

    if len(email) > 255:
        return False, "Email is too long"

    return True, None


def validate_password(password):
    """
    Validate password strength

    Args:
        password (str): Password to validate

    Returns:
        tuple: (is_valid, error_message)
    """
    if not password or not isinstance(password, str):
        return False, "Password is required"

    if len(password) < 6:
        return False, "Password must be at least 6 characters long"

    if len(password) > 128:
        return False, "Password is too long"

    return True, None


def validate_phone(phone):
    """
    Validate Turkish phone number format

    Args:
        phone (str): Phone number to validate

    Returns:
        tuple: (is_valid, error_message)
    """
    if not phone:
        return True, None  # Phone is optional

    phone = phone.strip()

    # Turkish phone format: 05xxxxxxxxx (11 digits)
    phone_regex = r'^0[5][0-9]{9}$'

    if not re.match(phone_regex, phone):
        return False, "Phone must be in format: 05xxxxxxxxx (11 digits)"

    return True, None


def validate_amount(amount):
    """
    Validate monetary amount

    Args:
        amount: Amount to validate (can be string, int, or float)

    Returns:
        tuple: (is_valid, error_message, converted_float)
    """
    try:
        amount_float = float(amount)

        if amount_float <= 0:
            return False, "Amount must be greater than 0", None

        if amount_float > 999999999.99:
            return False, "Amount is too large", None

        return True, None, amount_float

    except (ValueError, TypeError):
        return False, "Amount must be a valid number", None


def validate_date(date_string, date_format='%Y-%m-%d'):
    """
    Validate date string format

    Args:
        date_string (str): Date string to validate
        date_format (str): Expected date format (default: YYYY-MM-DD)

    Returns:
        tuple: (is_valid, error_message, date_object)
    """
    if not date_string:
        return False, "Date is required", None

    try:
        date_obj = datetime.strptime(date_string, date_format)
        return True, None, date_obj

    except ValueError:
        return False, f"Date must be in {date_format} format", None


def validate_enum(value, valid_values, field_name='Value'):
    """
    Validate if value is in allowed enum values

    Args:
        value: Value to validate
        valid_values (list): List of valid values
        field_name (str): Name of the field for error message

    Returns:
        tuple: (is_valid, error_message)
    """
    if not value:
        return False, f"{field_name} is required"

    if value not in valid_values:
        return False, f"{field_name} must be one of: {', '.join(str(v) for v in valid_values)}"

    return True, None


def validate_required_fields(data, required_fields):
    """
    Validate that all required fields are present in data

    Args:
        data (dict): Data dictionary to validate
        required_fields (list): List of required field names

    Returns:
        tuple: (is_valid, error_message)
    """
    if not data:
        return False, "No data provided"

    missing_fields = []
    for field in required_fields:
        if field not in data or data[field] is None or data[field] == '':
            missing_fields.append(field)

    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"

    return True, None


def validate_string_length(value, min_length=None, max_length=None, field_name='Field'):
    """
    Validate string length

    Args:
        value (str): String to validate
        min_length (int): Minimum length (optional)
        max_length (int): Maximum length (optional)
        field_name (str): Name of the field for error message

    Returns:
        tuple: (is_valid, error_message)
    """
    if not value:
        return False, f"{field_name} is required"

    value = str(value).strip()

    if min_length and len(value) < min_length:
        return False, f"{field_name} must be at least {min_length} characters"

    if max_length and len(value) > max_length:
        return False, f"{field_name} must be at most {max_length} characters"

    return True, None


def validate_positive_integer(value, field_name='Value'):
    """
    Validate positive integer

    Args:
        value: Value to validate
        field_name (str): Name of the field for error message

    Returns:
        tuple: (is_valid, error_message, converted_int)
    """
    try:
        value_int = int(value)

        if value_int <= 0:
            return False, f"{field_name} must be a positive integer", None

        return True, None, value_int

    except (ValueError, TypeError):
        return False, f"{field_name} must be a valid integer", None


def validate_pagination(page, limit, max_limit=100):
    """
    Validate pagination parameters

    Args:
        page: Page number
        limit: Items per page
        max_limit (int): Maximum allowed limit

    Returns:
        tuple: (is_valid, error_message, validated_page, validated_limit)
    """
    try:
        page_int = int(page) if page else 1
        limit_int = int(limit) if limit else 20

        if page_int < 1:
            return False, "Page must be at least 1", None, None

        if limit_int < 1:
            return False, "Limit must be at least 1", None, None

        if limit_int > max_limit:
            return False, f"Limit cannot exceed {max_limit}", None, None

        return True, None, page_int, limit_int

    except (ValueError, TypeError):
        return False, "Page and limit must be valid integers", None, None
