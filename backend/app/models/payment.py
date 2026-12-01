"""
Payment model - Manages apartment fee payments (simulation)
"""
from datetime import datetime
from config.database import db


class Payment(db.Model):
    __tablename__ = 'payments'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    apartment_id = db.Column(db.Integer, db.ForeignKey('apartments.id', ondelete='CASCADE'), nullable=False, index=True)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    payment_month = db.Column(db.Date, nullable=False, index=True)  # Which month this payment is for
    payment_type = db.Column(db.Enum('monthly_fee', 'extra_fee', 'repair', 'other', name='payment_types'), default='monthly_fee')
    status = db.Column(db.Enum('pending', 'paid', 'overdue', 'cancelled', name='payment_status'), default='pending', index=True)
    payment_method = db.Column(db.String(50))  # credit_card, bank_transfer, etc.
    transaction_id = db.Column(db.String(100), unique=True)  # Simulated transaction ID
    paid_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Payment {self.id} - {self.amount} - {self.status}>'

    def to_dict(self, include_user=True, include_apartment=True):
        """Convert payment to dictionary"""
        data = {
            'id': self.id,
            'amount': float(self.amount),
            'payment_month': self.payment_month.isoformat() if self.payment_month else None,
            'payment_type': self.payment_type,
            'status': self.status,
            'payment_method': self.payment_method,
            'transaction_id': self.transaction_id,
            'paid_at': self.paid_at.isoformat() if self.paid_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

        if include_user and self.user:
            data['user'] = {
                'id': self.user.id,
                'full_name': self.user.full_name
            }

        if include_apartment and self.apartment:
            data['apartment'] = {
                'id': self.apartment.id,
                'apartment_number': self.apartment.apartment_number
            }

        return data
