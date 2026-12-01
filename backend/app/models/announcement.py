"""
Announcement model - Manages announcements from manager
"""
from datetime import datetime
from config.database import db


class Announcement(db.Model):
    __tablename__ = 'announcements'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    priority = db.Column(db.Enum('low', 'medium', 'high', 'urgent', name='priority_levels'), default='medium', index=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Announcement {self.title}>'

    def to_dict(self, include_creator=True):
        """Convert announcement to dictionary"""
        data = {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'priority': self.priority,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

        if include_creator and self.creator:
            data['created_by'] = {
                'id': self.creator.id,
                'full_name': self.creator.full_name
            }

        return data
