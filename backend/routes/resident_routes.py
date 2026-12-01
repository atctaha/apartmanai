from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Due, Request, Announcement, VisitorCode, Poll, PollOption, PollVote
from datetime import datetime, timedelta
import secrets
import string

resident_bp = Blueprint('resident', __name__)

# --- DUES & PAYMENT SIMULATION ---
@resident_bp.route('/my-dues', methods=['GET'])
@jwt_required()
def my_dues():
    user_id = get_jwt_identity()
    dues = Due.query.filter_by(user_id=user_id).order_by(Due.created_at.desc()).all()
    return jsonify([d.to_dict() for d in dues]), 200

@resident_bp.route('/pay-due/<int:due_id>', methods=['POST'])
@jwt_required()
def simulate_payment(due_id):
    # This is a payment simulation endpoint.
    user_id = get_jwt_identity()
    due = Due.query.filter_by(id=due_id, user_id=user_id).first()
    if not due:
        return jsonify({"message": "Due not found or not yours"}), 404
    if due.is_paid:
        return jsonify({"message": "Already paid"}), 400
    
    # Simulate payment success
    due.is_paid = True
    db.session.commit()
    return jsonify({"message": "Payment simulation successful", "due": due.to_dict()}), 200

# --- REQUESTS / COMPLAINTS ---
@resident_bp.route('/requests', methods=['GET'])
@jwt_required()
def my_requests():
    user_id = get_jwt_identity()
    requests = Request.query.filter_by(user_id=user_id).order_by(Request.created_at.desc()).all()
    return jsonify([r.to_dict() for r in requests]), 200

@resident_bp.route('/requests', methods=['POST'])
@jwt_required()
def create_request():
    user_id = get_jwt_identity()
    data = request.get_json()
    new_req = Request(
        user_id=user_id,
        subject=data.get('subject'),
        description=data.get('description'),
        status='Açık'
    )
    db.session.add(new_req)
    db.session.commit()
    return jsonify({"message": "Request created successfully", "request": new_req.to_dict()}), 201

# --- ALL VISIBLE REQUESTS & ANNOUNCEMENTS ---
@resident_bp.route('/all-requests', methods=['GET'])
@jwt_required()
def all_requests():
    # As per user request, all requests and replies should be visible to everyone
    requests = Request.query.order_by(Request.created_at.desc()).all()
    req_list = []
    for req in requests:
        rd = req.to_dict()
        rd['resident_name'] = req.resident.name if req.resident else 'Silinmiş Sakin'
        rd['apartment_number'] = req.resident.apartment_number if req.resident else 'Bilinmiyor'
        req_list.append(rd)
    return jsonify(req_list), 200

@resident_bp.route('/announcements', methods=['GET'])
@jwt_required()
def get_announcements():
    ann = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return jsonify([a.to_dict() for a in ann]), 200

# --- VISITOR CODES ---
def generate_code():
    """8 karakterli benzersiz kod üretir"""
    chars = string.ascii_uppercase + string.digits
    while True:
        code = ''.join(secrets.choice(chars) for _ in range(8))
        # Kodun benzersiz olduğundan emin ol
        if not VisitorCode.query.filter_by(code=code).first():
            return code

@resident_bp.route('/visitor-codes', methods=['POST'])
@jwt_required()
def create_visitor_code():
    """Sakin için misafir/kurye kodu oluşturur"""
    user_id = get_jwt_identity()
    data = request.get_json()

    visitor_name = data.get('visitor_name')
    visitor_phone = data.get('visitor_phone', '')
    code_type = data.get('code_type', 'single')  # 'single' or 'multiple'
    duration_minutes = int(data.get('duration_minutes', 30))  # Default 30 dakika

    if not visitor_name:
        return jsonify({"message": "Visitor name is required"}), 400

    # Geçerlilik süresini hesapla
    valid_from = datetime.utcnow()
    valid_until = valid_from + timedelta(minutes=duration_minutes)

    # Max kullanım sayısı
    max_uses = 999 if code_type == 'multiple' else 1

    # Benzersiz kod oluştur
    code = generate_code()

    # Yeni VisitorCode oluştur
    new_code = VisitorCode(
        user_id=user_id,
        code=code,
        visitor_name=visitor_name,
        visitor_phone=visitor_phone,
        code_type=code_type,
        valid_from=valid_from,
        valid_until=valid_until,
        max_uses=max_uses,
        current_uses=0,
        is_active=True
    )

    db.session.add(new_code)
    db.session.commit()

    return jsonify({
        "message": "Visitor code created successfully",
        "code": new_code.to_dict()
    }), 201

@resident_bp.route('/visitor-codes', methods=['GET'])
@jwt_required()
def get_my_visitor_codes():
    """Sakinin oluşturduğu tüm kodları listeler"""
    user_id = get_jwt_identity()
    codes = VisitorCode.query.filter_by(user_id=user_id).order_by(VisitorCode.created_at.desc()).all()
    return jsonify([c.to_dict() for c in codes]), 200

@resident_bp.route('/visitor-codes/<int:code_id>', methods=['DELETE'])
@jwt_required()
def delete_visitor_code(code_id):
    """Sakinin oluşturduğu kodu iptal eder"""
    user_id = get_jwt_identity()
    code = VisitorCode.query.filter_by(id=code_id, user_id=user_id).first()

    if not code:
        return jsonify({"message": "Code not found or not yours"}), 404

    code.is_active = False
    db.session.commit()

    return jsonify({"message": "Code deactivated successfully"}), 200

# --- POLLS (ANKETLER) ---
@resident_bp.route('/polls', methods=['GET'])
@jwt_required()
def get_active_polls():
    """Aktif anketleri listeler"""
    user_id = get_jwt_identity()
    now = datetime.utcnow()

    # Aktif ve süresi dolmamış anketler
    polls = Poll.query.filter(
        Poll.is_active == True,
        Poll.end_date > now
    ).order_by(Poll.created_at.desc()).all()

    poll_list = []
    for poll in polls:
        poll_data = poll.to_dict()

        # Sakin oy vermiş mi?
        user_vote = PollVote.query.filter_by(poll_id=poll.id, user_id=user_id).first()
        poll_data['has_voted'] = user_vote is not None
        if user_vote:
            poll_data['user_vote_option_id'] = user_vote.option_id

        poll_list.append(poll_data)

    return jsonify(poll_list), 200

@resident_bp.route('/polls/<int:poll_id>/vote', methods=['POST'])
@jwt_required()
def vote_on_poll(poll_id):
    """Ankete oy verir"""
    user_id = get_jwt_identity()
    data = request.get_json()
    option_id = data.get('option_id')

    if not option_id:
        return jsonify({"message": "option_id gerekli"}), 400

    # Anket var mı ve aktif mi?
    poll = Poll.query.get_or_404(poll_id)
    now = datetime.utcnow()

    if not poll.is_active or now > poll.end_date:
        return jsonify({"message": "Bu anket artık aktif değil"}), 400

    # Daha önce oy vermiş mi?
    existing_vote = PollVote.query.filter_by(poll_id=poll_id, user_id=user_id).first()
    if existing_vote:
        return jsonify({"message": "Bu ankete zaten oy verdiniz"}), 400

    # Seçenek geçerli mi?
    option = PollOption.query.filter_by(id=option_id, poll_id=poll_id).first()
    if not option:
        return jsonify({"message": "Geçersiz seçenek"}), 404

    # Oy ver
    new_vote = PollVote(
        poll_id=poll_id,
        user_id=user_id,
        option_id=option_id
    )
    db.session.add(new_vote)

    # Oy sayısını artır
    option.vote_count += 1
    db.session.commit()

    return jsonify({
        "message": "Oyunuz kaydedildi",
        "poll": poll.to_dict()
    }), 200
