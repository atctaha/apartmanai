"""
Database configuration for SQLite
"""
import os
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()


def init_db(app):
    """
    Initialize database with Flask app
    """
    # Get database URL from environment or use default SQLite
    database_url = os.getenv('DATABASE_URL', 'sqlite:///apartman.db')

    # Configure SQLAlchemy
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ECHO'] = os.getenv('DEBUG', 'False') == 'True'

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    return db


def create_tables(app):
    """
    Create all database tables
    """
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")


def drop_tables(app):
    """
    Drop all database tables (use with caution!)
    """
    with app.app_context():
        db.drop_all()
        print("All database tables dropped!")
