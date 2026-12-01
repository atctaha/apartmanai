"""
Apartment model - Manages apartment units
"""
from datetime import datetime
from config.database import db


class Apartment(db.Model):
    __tablename__ = 'apartments'

    id = db.Column(db.Integer, primary_key=True)
    apartment_number = db.Column(db.String(10), unique=True, nullable=False, index=True)
    floor = db.Column(db.Integer)
    block = db.Column(db.String(10))
    size_m2 = db.Column(db.Numeric(6, 2))
    is_occupied = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    payments = db.relationship('Payment', backref='apartment', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Apartment {self.apartment_number}>'

    def to_dict(self, include_resident=False):
        """Convert apartment to dictionary"""
        data = {
            'id': self.id,
            'apartment_number': self.apartment_number,
            'floor': self.floor,
            'block': self.block,
            'size_m2': float(self.size_m2) if self.size_m2 else None,
            'is_occupied': self.is_occupied,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

        if include_resident and self.residents:
            # Get first resident (assuming one resident per apartment)
            resident = self.residents[0] if self.residents else None
            if resident:
                data['resident'] = {
                    'id': resident.id,
                    'full_name': resident.full_name,
                    'email': resident.email,
                    'phone': resident.phone
                }

        return data
