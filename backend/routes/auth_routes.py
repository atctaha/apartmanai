from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from models import User, db, VisitorCode
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({"message": "Missing email or password"}), 400

    user = User.query.filter_by(email=data.get('email')).first()
    
    if not user or not check_password_hash(user.password, data.get('password')):
        return jsonify({"message": "Invalid email or password"}), 401
    
    # Create JWT token valid for 1 day
    access_token = create_access_token(identity=str(user.id))
    
    return jsonify({
        "message": "Login successful",
        "token": access_token,
        "user": user.to_dict()
    }), 200

# Helper route for the developer to quickly create an admin user (remove/secure in production)
@auth_bp.route('/setup-admin', methods=['POST'])
def setup_admin():
    data = request.get_json()
    email = data.get('email', 'admin@aptisafe.com')
    password = data.get('password', 'admin123')
    name = data.get('name', 'Yönetici Ahmet')

    if User.query.filter_by(email=email).first():
        return jsonify({"message": "Admin user already exists"}), 400
    
    hashed_pw = generate_password_hash(password)
    new_admin = User(name=name, email=email, password=hashed_pw, role='admin')
    
    db.session.add(new_admin)
    db.session.commit()
    return jsonify({"message": "Admin user created successfully"}), 201

# --- PUBLIC VISITOR CODE VERIFICATION ---
@auth_bp.route('/verify/<code>', methods=['GET'])
def verify_visitor_code(code):
    """Public endpoint - QR kod doğrulama (authentication gerektirmez)"""
    visitor_code = VisitorCode.query.filter_by(code=code.upper()).first()

    if not visitor_code:
        return jsonify({
            "valid": False,
            "message": "Geçersiz kod"
        }), 404

    # Kodun geçerliliğini kontrol et
    if visitor_code.is_valid():
        # Kullanım sayısını artır
        visitor_code.current_uses += 1
        db.session.commit()

        return jsonify({
            "valid": True,
            "message": "Kod geçerli",
            "data": {
                "visitor_name": visitor_code.visitor_name,
                "visitor_phone": visitor_code.visitor_phone,
                "apartment_number": visitor_code.apartment_number,
                "user_name": visitor_code.user_name,
                "valid_until": visitor_code.valid_until.isoformat(),
                "code_type": visitor_code.code_type,
                "current_uses": visitor_code.current_uses,
                "max_uses": visitor_code.max_uses
            }
        }), 200
    else:
        # Geçersizlik sebebini belirle
        now = datetime.utcnow()
        if not visitor_code.is_active:
            reason = "Kod iptal edilmiş"
        elif now > visitor_code.valid_until:
            reason = "Kod süresi dolmuş"
        elif visitor_code.current_uses >= visitor_code.max_uses:
            reason = "Kod kullanım limiti aşılmış"
        else:
            reason = "Kod henüz geçerli değil"

        return jsonify({
            "valid": False,
            "message": reason,
            "data": {
                "visitor_name": visitor_code.visitor_name,
                "created_at": visitor_code.created_at.isoformat(),
                "valid_until": visitor_code.valid_until.isoformat()
            }
        }), 400
