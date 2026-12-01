"""
Import all models for easy access
"""
from app.models.user import User
from app.models.apartment import Apartment
from app.models.announcement import Announcement
from app.models.complaint import Complaint, ComplaintResponse
from app.models.payment import Payment
from app.models.expense import Expense
from app.models.anomaly import Anomaly

__all__ = [
    'User',
    'Apartment',
    'Announcement',
    'Complaint',
    'ComplaintResponse',
    'Payment',
    'Expense',
    'Anomaly'
]
