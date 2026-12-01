"""
Complaint and ComplaintResponse models
"""
from datetime import datetime
from config.database import db


class Complaint(db.Model):
    __tablename__ = 'complaints'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.Enum('maintenance', 'noise', 'cleanliness', 'security', 'other', name='complaint_categories'), default='other', index=True)
    status = db.Column(db.Enum('pending', 'in_progress', 'resolved', 'rejected', name='complaint_status'), default='pending', index=True)
    priority = db.Column(db.Enum('low', 'medium', 'high', name='complaint_priority'), default='medium')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    responses = db.relationship('ComplaintResponse', backref='complaint', lazy='dynamic', cascade='all, delete-orphan', order_by='ComplaintResponse.created_at')

    def __repr__(self):
        return f'<Complaint {self.title} - {self.status}>'

    def to_dict(self, include_user=True, include_responses=False):
        """Convert complaint to dictionary"""
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'status': self.status,
            'priority': self.priority,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None
        }

        if include_user and self.user:
            data['user'] = {
                'id': self.user.id,
                'full_name': self.user.full_name,
                'apartment_number': self.user.apartment.apartment_number if self.user.apartment else None
            }

        if include_responses:
            data['responses'] = [response.to_dict() for response in self.responses]
            data['response_count'] = self.responses.count()
        else:
            data['response_count'] = self.responses.count()

        return data


class ComplaintResponse(db.Model):
    __tablename__ = 'complaint_responses'

    id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey('complaints.id', ondelete='CASCADE'), nullable=False, index=True)
    responder_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    response = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f'<ComplaintResponse for Complaint {self.complaint_id}>'

    def to_dict(self, include_responder=True):
        """Convert complaint response to dictionary"""
        data = {
            'id': self.id,
            'complaint_id': self.complaint_id,
            'response': self.response,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

        if include_responder and self.responder:
            data['responder'] = {
                'id': self.responder.id,
                'full_name': self.responder.full_name
            }

        return data
