"""
Helper utilities for the application
"""
import bcrypt
import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename


def hash_password(password):
    """
    Hash a password using bcrypt

    Args:
        password (str): Plain text password

    Returns:
        str: Hashed password
    """
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')


def verify_password(password, hashed_password):
    """
    Verify a password against a hash

    Args:
        password (str): Plain text password
        hashed_password (str): Hashed password to compare against

    Returns:
        bool: True if password matches, False otherwise
    """
    password_bytes = password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed_bytes)


def allowed_file(filename, allowed_extensions=None):
    """
    Check if file extension is allowed

    Args:
        filename (str): Name of the file
        allowed_extensions (set): Set of allowed extensions. If None, uses default set

    Returns:
        bool: True if file extension is allowed
    """
    if allowed_extensions is None:
        # Default allowed extensions for invoices/documents
        allowed_extensions = {'pdf', 'png', 'jpg', 'jpeg'}

    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions


def save_uploaded_file(file, subfolder='uploads', allowed_extensions=None):
    """
    Save an uploaded file securely

    Args:
        file: FileStorage object from Flask
        subfolder (str): Subfolder within UPLOAD_FOLDER (e.g., 'invoices', 'documents')
        allowed_extensions (set): Set of allowed file extensions. If None, uses default set

    Returns:
        str: Relative path to saved file (e.g., 'invoices/20240115_123456_abc123.pdf')

    Raises:
        ValueError: If file is invalid or extension not allowed
    """
    if not file or file.filename == '':
        raise ValueError('No file provided')

    if not allowed_file(file.filename, allowed_extensions):
        if allowed_extensions is None:
            allowed_extensions = {'pdf', 'png', 'jpg', 'jpeg'}
        raise ValueError(f'File type not allowed. Allowed: {", ".join(allowed_extensions)}')

    # Generate unique filename
    original_filename = secure_filename(file.filename)
    file_ext = original_filename.rsplit('.', 1)[1].lower()
    unique_filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.{file_ext}"

    # Build relative path
    relative_path = os.path.join(subfolder, unique_filename)

    # Get upload folder from Flask config
    from flask import current_app
    upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')

    # Create full directory path
    full_dir = os.path.join(upload_folder, subfolder)
    os.makedirs(full_dir, exist_ok=True)

    # Save file
    full_path = os.path.join(upload_folder, relative_path)
    file.save(full_path)

    return relative_path


def generate_transaction_id():
    """
    Generate a unique transaction ID for payments

    Returns:
        str: Unique transaction ID
    """
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_part = uuid.uuid4().hex[:8].upper()
    return f"TRX-{timestamp}-{random_part}"


def paginate_query(query, page, per_page, max_per_page=100):
    """
    Paginate a SQLAlchemy query

    Args:
        query: SQLAlchemy query object
        page (int): Page number (1-indexed)
        per_page (int): Items per page
        max_per_page (int): Maximum items per page

    Returns:
        dict: Pagination data with items, total, pages, etc.
    """
    # Validate and limit per_page
    per_page = min(int(per_page), max_per_page)
    page = max(int(page), 1)

    # Get total count
    total = query.count()

    # Calculate total pages
    total_pages = (total + per_page - 1) // per_page

    # Get items for current page
    items = query.offset((page - 1) * per_page).limit(per_page).all()

    return {
        'items': items,
        'pagination': {
            'current_page': page,
            'per_page': per_page,
            'total_items': total,
            'total_pages': total_pages,
            'has_next': page < total_pages,
            'has_prev': page > 1
        }
    }


def calculate_days_overdue(target_date):
    """
    Calculate how many days overdue from a target date

    Args:
        target_date (date): Target date to compare against

    Returns:
        int: Number of days overdue (0 if not overdue)
    """
    today = datetime.now().date()
    if isinstance(target_date, datetime):
        target_date = target_date.date()

    delta = (today - target_date).days
    return max(0, delta)


def format_currency(amount):
    """
    Format amount as currency (Turkish Lira)

    Args:
        amount (float): Amount to format

    Returns:
        str: Formatted currency string
    """
    return f"�{amount:,.2f}"
