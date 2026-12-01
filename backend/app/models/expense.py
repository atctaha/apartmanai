"""
Expense model - Manages expenses and invoices with AI analysis
"""
from datetime import datetime
from config.database import db


class Expense(db.Model):
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    expense_date = db.Column(db.Date, nullable=False, index=True)
    category = db.Column(db.Enum('electricity', 'water', 'gas', 'cleaning', 'security', 'repair', 'other', name='expense_categories'), nullable=False, index=True)
    invoice_url = db.Column(db.String(500))  # Path to uploaded invoice file
    uploaded_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    ai_analyzed = db.Column(db.Boolean, default=False, index=True)
    ai_category = db.Column(db.String(50))  # AI detected category
    ai_confidence = db.Column(db.Numeric(5, 2))  # AI confidence score (0-100)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    anomalies = db.relationship('Anomaly', backref='expense', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Expense {self.title} - {self.amount}>'

    def to_dict(self, include_uploader=True, include_anomalies=False):
        """Convert expense to dictionary"""
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'amount': float(self.amount),
            'expense_date': self.expense_date.isoformat() if self.expense_date else None,
            'category': self.category,
            'invoice_url': self.invoice_url,
            'ai_analyzed': self.ai_analyzed,
            'ai_category': self.ai_category,
            'ai_confidence': float(self.ai_confidence) if self.ai_confidence else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

        if include_uploader and self.uploader:
            data['uploaded_by'] = {
                'id': self.uploader.id,
                'full_name': self.uploader.full_name
            }

        if include_anomalies:
            data['anomalies'] = [anomaly.to_dict() for anomaly in self.anomalies]
            data['has_anomaly'] = self.anomalies.count() > 0
        else:
            data['has_anomaly'] = self.anomalies.count() > 0

        return data
