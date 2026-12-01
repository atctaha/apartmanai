from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash
from models import db, User, Due, Request, Invoice, Announcement, Poll, PollOption, PollVote
from datetime import datetime, timedelta

admin_bp = Blueprint('admin', __name__)

def check_admin(user_id):
    user = User.query.get(user_id)
    return user and user.role == 'admin'

# --- ANNOUNCEMENTS (DUYURULAR) ---
@admin_bp.route('/announcements', methods=['GET'])
@jwt_required()
def get_announcements():
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    anns = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return jsonify([a.to_dict() for a in anns]), 200

@admin_bp.route('/announcements', methods=['POST'])
@jwt_required()
def create_announcement():
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    data = request.get_json()
    new_ann = Announcement(
        title=data.get('title'),
        content=data.get('content')
    )
    db.session.add(new_ann)
    db.session.commit()
    return jsonify({"message": "Announcement created", "announcement": new_ann.to_dict()}), 201

# --- RESIDENT MANAGEMENT ---
@admin_bp.route('/residents', methods=['GET'])
@jwt_required()
def get_residents():
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    residents = User.query.filter_by(role='resident').all()
    return jsonify([r.to_dict() for r in residents]), 200

@admin_bp.route('/residents', methods=['POST'])
@jwt_required()
def add_resident():
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    data = request.get_json()
    
    if User.query.filter_by(email=data.get('email')).first():
        return jsonify({"message": "Email already exists"}), 400

    hashed_pw = generate_password_hash(data.get('password', '123456')) # Default pass if none provided
    new_user = User(
        name=data.get('name'),
        email=data.get('email'),
        password=hashed_pw,
        apartment_number=data.get('apartment_number'),
        role='resident'
    )
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "Resident added successfully", "resident": new_user.to_dict()}), 201

# --- DUES & FINANCE (AİDAT VE BORÇLAR) ---
@admin_bp.route('/dues', methods=['GET'])
@jwt_required()
def get_all_dues():
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    dues = Due.query.all()
    due_list = []
    for d in dues:
        dd = d.to_dict()
        dd['resident_name'] = d.resident.name if d.resident else 'Bilinmiyor'
        dd['apartment_number'] = d.resident.apartment_number if d.resident else '-'
        due_list.append(dd)
    return jsonify(due_list), 200

@admin_bp.route('/dues', methods=['POST'])
@jwt_required()
def assign_due():
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    data = request.get_json()
    new_due = Due(
        user_id=data.get('user_id'),
        amount=data.get('amount'),
        month=data.get('month')
    )
    db.session.add(new_due)
    db.session.commit()
    return jsonify({"message": "Due assigned successfully", "due": new_due.to_dict()}), 201

@admin_bp.route('/dues/<int:due_id>/pay', methods=['PUT'])
@jwt_required()
def mark_due_paid(due_id):
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    due = Due.query.get_or_404(due_id)
    due.is_paid = True
    db.session.commit()
    return jsonify({"message": "Due marked as paid", "due": due.to_dict()}), 200

# --- REQUESTS / COMPLAINTS (TALEPLER) ---
@admin_bp.route('/requests', methods=['GET'])
@jwt_required()
def get_requests():
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    requests = Request.query.all()
    req_list = []
    for req in requests:
        rd = req.to_dict()
        rd['resident_name'] = req.resident.name if req.resident else 'Silinmiş Sakin'
        rd['apartment_number'] = req.resident.apartment_number if req.resident else 'Bilinmiyor'
        req_list.append(rd)
    return jsonify(req_list), 200

@admin_bp.route('/requests/<int:req_id>/reply', methods=['PUT'])
@jwt_required()
def reply_request(req_id):
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    data = request.get_json()
    req = Request.query.get_or_404(req_id)
    req.admin_reply = data.get('admin_reply')
    req.status = data.get('status', 'Çözüldü') # maybe "İnceleniyor"
    db.session.commit()
    return jsonify({"message": "Request replied successfully", "request": req.to_dict()}), 200

# --- INVOICES (FATURALAR GÖRÜNTÜLEME & MANUEL EKLEME) ---
@admin_bp.route('/invoices', methods=['GET'])
@jwt_required()
def get_invoices():
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    invoices = Invoice.query.order_by(Invoice.created_at.desc()).all()
    return jsonify([inv.to_dict() for inv in invoices]), 200

@admin_bp.route('/invoices', methods=['POST'])
@jwt_required()
def add_invoice():
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    data = request.get_json()

    new_invoice = Invoice(
        title=data.get('title'),
        amount=data.get('amount'),
        date=data.get('date')
    )
    db.session.add(new_invoice)
    db.session.commit()
    return jsonify({"message": "Invoice added successfully", "invoice": new_invoice.to_dict()}), 201

# Dashboard summary
@admin_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard_stats():
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    total_dues = db.session.query(db.func.sum(Due.amount)).scalar() or 0
    collected_dues = db.session.query(db.func.sum(Due.amount)).filter_by(is_paid=True).scalar() or 0
    open_requests = Request.query.filter(Request.status != 'Çözüldü').count()
    total_invoices = db.session.query(db.func.sum(Invoice.amount)).scalar() or 0
    
    return jsonify({
        "total_dues_expected": total_dues,
        "collected_dues": collected_dues,
        "unpaid_dues": total_dues - collected_dues,
        "open_requests": open_requests,
        "total_expenses": total_invoices,
        "net_balance": collected_dues - total_invoices
    }), 200

# --- POLLS (ANKETLER) ---
@admin_bp.route('/polls', methods=['GET'])
@jwt_required()
def get_polls():
    """Tüm anketleri listeler"""
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    polls = Poll.query.order_by(Poll.created_at.desc()).all()
    return jsonify([p.to_dict() for p in polls]), 200

@admin_bp.route('/polls', methods=['POST'])
@jwt_required()
def create_poll():
    """Yeni anket oluşturur"""
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    data = request.get_json()

    title = data.get('title')
    description = data.get('description', '')
    duration_days = int(data.get('duration_days', 7))
    options = data.get('options', [])

    if not title or len(options) < 2:
        return jsonify({"message": "Başlık ve en az 2 seçenek gerekli"}), 400

    # Bitiş tarihini hesapla
    end_date = datetime.utcnow() + timedelta(days=duration_days)

    # Anket oluştur
    new_poll = Poll(
        title=title,
        description=description,
        end_date=end_date,
        is_active=True
    )
    db.session.add(new_poll)
    db.session.flush()  # ID'yi almak için

    # Seçenekleri ekle
    for option_text in options:
        if option_text.strip():
            new_option = PollOption(
                poll_id=new_poll.id,
                option_text=option_text.strip(),
                vote_count=0
            )
            db.session.add(new_option)

    db.session.commit()

    return jsonify({
        "message": "Anket başarıyla oluşturuldu",
        "poll": new_poll.to_dict()
    }), 201

@admin_bp.route('/polls/<int:poll_id>', methods=['GET'])
@jwt_required()
def get_poll_details(poll_id):
    """Anket detaylarını ve sonuçlarını gösterir"""
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    poll = Poll.query.get_or_404(poll_id)

    # Oy veren sakinleri de ekleyelim
    votes = PollVote.query.filter_by(poll_id=poll_id).all()
    voters = []
    for vote in votes:
        voters.append({
            'user_name': vote.user.name,
            'apartment_number': vote.user.apartment_number,
            'option_text': vote.option.option_text,
            'voted_at': vote.voted_at.isoformat()
        })

    poll_data = poll.to_dict()
    poll_data['voters'] = voters

    return jsonify(poll_data), 200

@admin_bp.route('/polls/<int:poll_id>', methods=['DELETE'])
@jwt_required()
def delete_poll(poll_id):
    """Anketi siler"""
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    poll = Poll.query.get_or_404(poll_id)
    db.session.delete(poll)
    db.session.commit()
    return jsonify({"message": "Anket silindi"}), 200

@admin_bp.route('/polls/<int:poll_id>/close', methods=['PUT'])
@jwt_required()
def close_poll(poll_id):
    """Anketi kapatır"""
    if not check_admin(get_jwt_identity()): return jsonify({"message": "Unauthorized"}), 403
    poll = Poll.query.get_or_404(poll_id)
    poll.is_active = False
    db.session.commit()
    return jsonify({"message": "Anket kapatıldı", "poll": poll.to_dict()}), 200
