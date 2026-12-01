"""
Create admin/manager user script
"""
import sys
import os
import getpass

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from config.database import db
from app.models.user import User
from app.utils.helpers import hash_password


def create_admin():
    """Create admin/manager user interactively"""
    print("=" * 50)
    print("= CREATE ADMIN/MANAGER USER")
    print("=" * 50)

    app = create_app()

    with app.app_context():
        # Get admin details
        print("\nPlease enter admin details:")

        email = input("Email: ").strip().lower()

        # Check if email already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            print(f"\nL Error: User with email '{email}' already exists!")
            return

        full_name = input("Full Name: ").strip()
        phone = input("Phone (optional, format: 05xxxxxxxxx): ").strip()

        # Get password securely
        while True:
            password = getpass.getpass("Password: ")
            if len(password) < 6:
                print("L Password must be at least 6 characters long. Try again.")
                continue

            password_confirm = getpass.getpass("Confirm Password: ")
            if password != password_confirm:
                print("L Passwords do not match. Try again.")
                continue

            break

        # Create admin user
        try:
            admin_user = User(
                email=email,
                password_hash=hash_password(password),
                full_name=full_name,
                phone=phone if phone else None,
                role='manager',
                apartment_id=None,
                is_active=True
            )

            db.session.add(admin_user)
            db.session.commit()

            print("\n" + "=" * 50)
            print(" Admin user created successfully!")
            print("=" * 50)
            print(f"Email: {email}")
            print(f"Name: {full_name}")
            print(f"Role: Manager")
            print(f"ID: {admin_user.id}")
            print("=" * 50)
            print("\n=¡ You can now login with these credentials!")

        except Exception as e:
            db.session.rollback()
            print(f"\nL Error creating admin user: {str(e)}")


if __name__ == '__main__':
    create_admin()
