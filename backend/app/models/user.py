"""
User model - Manages both managers and residents
"""
from datetime import datetime
from config.database import db


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    role = db.Column(db.Enum('manager', 'resident', name='user_roles'), nullable=False, index=True)
    apartment_id = db.Column(db.Integer, db.ForeignKey('apartments.id', ondelete='SET NULL'), nullable=True, index=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    apartment = db.relationship('Apartment', backref='residents', foreign_keys=[apartment_id])
    announcements = db.relationship('Announcement', backref='creator', lazy='dynamic', cascade='all, delete-orphan')
    complaints = db.relationship('Complaint', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    complaint_responses = db.relationship('ComplaintResponse', backref='responder', lazy='dynamic', cascade='all, delete-orphan')
    payments = db.relationship('Payment', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    expenses = db.relationship('Expense', backref='uploader', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.email} - {self.role}>'

    def to_dict(self, include_apartment=True):
        """Convert user to dictionary"""
        data = {
            'id': self.id,
            'email': self.email,
            'full_name': self.full_name,
            'phone': self.phone,
            'role': self.role,
            'apartment_id': self.apartment_id,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

        if include_apartment and self.apartment:
            data['apartment'] = {
                'id': self.apartment.id,
                'apartment_number': self.apartment.apartment_number,
                'floor': self.apartment.floor,
                'block': self.apartment.block
            }

        return data

    def is_manager(self):
        """Check if user is a manager"""
        return self.role == 'manager'

    def is_resident(self):
        """Check if user is a resident"""
        return self.role == 'resident'
