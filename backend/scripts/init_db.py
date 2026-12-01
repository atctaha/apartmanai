# -*- coding: utf-8 -*-
"""
Database initialization script
Creates all database tables
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from config.database import db


def init_database():
    """Initialize database and create all tables"""
    print("Initializing database...")

    app = create_app()

    with app.app_context():
        # Drop all tables (be careful in production!)
        print("Dropping existing tables...")
        db.drop_all()

        # Create all tables
        print("Creating tables...")
        db.create_all()

        print("Database initialized successfully!")
        print(f"Database location: {app.config['SQLALCHEMY_DATABASE_URI']}")


if __name__ == '__main__':
    init_database()
