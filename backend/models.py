from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    apartment_number = db.Column(db.String(50), nullable=True) # Daire numarası
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='resident', nullable=False) # 'admin' or 'resident'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    dues = db.relationship('Due', backref='resident', lazy=True)
    requests = db.relationship('Request', backref='resident', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'apartment_number': self.apartment_number,
            'email': self.email,
            'role': self.role
        }

class Due(db.Model):
    __tablename__ = 'dues' # Aidat veya Borçlar
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    month = db.Column(db.String(50), nullable=False) # e.g. "Ocak 2025"
    is_paid = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'amount': self.amount,
            'month': self.month,
            'is_paid': self.is_paid,
            'created_at': self.created_at.isoformat()
        }

class Invoice(db.Model):
    __tablename__ = 'invoices' # Faturalar (Elektrik, Su vs. site geneli giderler)
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False) # e.g. Elektrik Faturası
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.String(50), nullable=False) # e.g. "24.02" or "Şubat 2025"
    ai_analysis = db.Column(db.Text, nullable=True) # ChatGPT yorumu (örn: Geçen aya göre %20 arttı)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'amount': self.amount,
            'date': self.date,
            'ai_analysis': self.ai_analysis,
            'created_at': self.created_at.isoformat()
        }

class Request(db.Model):
    __tablename__ = 'requests' # İstek / Dilek / Şikayet
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), default='Açık', nullable=False) # Açık, İnceleniyor, Çözüldü
    admin_reply = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'subject': self.subject,
            'description': self.description,
            'status': self.status,
            'admin_reply': self.admin_reply,
            'created_at': self.created_at.isoformat()
        }

class Announcement(db.Model):
    __tablename__ = 'announcements'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'created_at': self.created_at.isoformat()
        }

class VisitorCode(db.Model):
    __tablename__ = 'visitor_codes'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    code = db.Column(db.String(10), unique=True, nullable=False)
    visitor_name = db.Column(db.String(100), nullable=False)
    visitor_phone = db.Column(db.String(20), nullable=True)
    code_type = db.Column(db.String(20), nullable=False) # 'single' or 'multiple'
    valid_from = db.Column(db.DateTime, default=datetime.utcnow)
    valid_until = db.Column(db.DateTime, nullable=False)
    max_uses = db.Column(db.Integer, default=1)
    current_uses = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='visitor_codes', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'code': self.code,
            'visitor_name': self.visitor_name,
            'visitor_phone': self.visitor_phone,
            'code_type': self.code_type,
            'valid_from': self.valid_from.isoformat() + 'Z',
            'valid_until': self.valid_until.isoformat() + 'Z',
            'max_uses': self.max_uses,
            'current_uses': self.current_uses,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() + 'Z',
            'user_name': self.user.name if self.user else None,
            'apartment_number': self.user.apartment_number if self.user else None
        }

    def is_valid(self):
        """Kodun geçerli olup olmadığını kontrol eder"""
        now = datetime.utcnow()
        return (
            self.is_active and
            self.valid_from <= now <= self.valid_until and
            self.current_uses < self.max_uses
        )

class Poll(db.Model):
    __tablename__ = 'polls'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    end_date = db.Column(db.DateTime, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    options = db.relationship('PollOption', backref='poll', lazy=True, cascade='all, delete-orphan')
    votes = db.relationship('PollVote', backref='poll', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        now = datetime.utcnow()
        total_votes = sum(option.vote_count for option in self.options)
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'end_date': self.end_date.isoformat(),
            'is_active': self.is_active and now < self.end_date,
            'created_at': self.created_at.isoformat(),
            'options': [opt.to_dict() for opt in self.options],
            'total_votes': total_votes
        }

class PollOption(db.Model):
    __tablename__ = 'poll_options'
    id = db.Column(db.Integer, primary_key=True)
    poll_id = db.Column(db.Integer, db.ForeignKey('polls.id'), nullable=False)
    option_text = db.Column(db.String(200), nullable=False)
    vote_count = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            'id': self.id,
            'poll_id': self.poll_id,
            'option_text': self.option_text,
            'vote_count': self.vote_count
        }

class PollVote(db.Model):
    __tablename__ = 'poll_votes'
    id = db.Column(db.Integer, primary_key=True)
    poll_id = db.Column(db.Integer, db.ForeignKey('polls.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    option_id = db.Column(db.Integer, db.ForeignKey('poll_options.id'), nullable=False)
    voted_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='poll_votes', lazy=True)
    option = db.relationship('PollOption', backref='votes', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'poll_id': self.poll_id,
            'user_id': self.user_id,
            'option_id': self.option_id,
            'voted_at': self.voted_at.isoformat()
        }
