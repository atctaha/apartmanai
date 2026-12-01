"""
Anomaly model - AI detected anomalies in expenses
"""
from datetime import datetime
from config.database import db


class Anomaly(db.Model):
    __tablename__ = 'anomalies'

    id = db.Column(db.Integer, primary_key=True)
    expense_id = db.Column(db.Integer, db.ForeignKey('expenses.id', ondelete='CASCADE'), nullable=False, index=True)
    anomaly_type = db.Column(db.Enum('spike', 'drop', 'unusual_pattern', name='anomaly_types'), nullable=False)
    description = db.Column(db.Text, nullable=False)
    severity = db.Column(db.Enum('low', 'medium', 'high', 'critical', name='anomaly_severity'), default='medium', index=True)
    percentage_change = db.Column(db.Numeric(6, 2))  # +30.5 or -15.2
    previous_amount = db.Column(db.Numeric(10, 2))
    current_amount = db.Column(db.Numeric(10, 2))
    is_acknowledged = db.Column(db.Boolean, default=False, index=True)
    acknowledged_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    acknowledged_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f'<Anomaly {self.anomaly_type} - Expense {self.expense_id}>'

    def to_dict(self, include_expense=False):
        """Convert anomaly to dictionary"""
        data = {
            'id': self.id,
            'expense_id': self.expense_id,
            'anomaly_type': self.anomaly_type,
            'description': self.description,
            'severity': self.severity,
            'percentage_change': float(self.percentage_change) if self.percentage_change else None,
            'previous_amount': float(self.previous_amount) if self.previous_amount else None,
            'current_amount': float(self.current_amount) if self.current_amount else None,
            'is_acknowledged': self.is_acknowledged,
            'acknowledged_at': self.acknowledged_at.isoformat() if self.acknowledged_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

        if include_expense and self.expense:
            data['expense'] = {
                'id': self.expense.id,
                'title': self.expense.title,
                'category': self.expense.category,
                'amount': float(self.expense.amount)
            }

        return data
