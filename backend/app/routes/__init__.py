"""
Import all route blueprints
"""
from app.routes import auth, manager, resident, announcement, complaint, payment, expense

__all__ = ['auth', 'manager', 'resident', 'announcement', 'complaint', 'payment', 'expense']
