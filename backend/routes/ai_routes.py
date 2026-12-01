from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Invoice, User
import os
from services.ai_service import analyze_invoice_with_vision

ai_bp = Blueprint('ai', __name__)

def check_admin(user_id):
    user = User.query.get(user_id)
    return user and user.role == 'admin'

@ai_bp.route('/analyze-invoice', methods=['POST'])
@jwt_required()
def analyze_invoice():
    """
    AI ile fatura analizi yapar.
    Fatura görselini yükler, OpenAI Vision API ile analiz eder.
    Otomatik olarak gider türü, tutar ve tarih çıkarır.
    Anomali tespiti yapar (önceki faturalara göre %40+ artış/azalış).
    """
    if not check_admin(get_jwt_identity()):
        return jsonify({"message": "Unauthorized"}), 403

    # Dosya yüklenmiş mi kontrol et
    if 'file' not in request.files:
        return jsonify({"error": "Lütfen bir fatura görseli yükleyin"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Dosya seçilmedi"}), 400

    # Dosyayı geçici olarak kaydet
    upload_folder = os.path.join(os.getcwd(), 'uploads', 'invoices')
    os.makedirs(upload_folder, exist_ok=True)

    file_path = os.path.join(upload_folder, file.filename)
    file.save(file_path)

    try:
        # Önceki faturaları getir (anomali tespiti için)
        previous_invoices = Invoice.query.order_by(Invoice.created_at.desc()).limit(12).all()
        previous_invoices_data = [inv.to_dict() for inv in previous_invoices]

        # AI ile faturayı analiz et
        ai_result = analyze_invoice_with_vision(file_path, previous_invoices_data)

        # Yeni faturayı veritabanına ekle
        new_invoice = Invoice(
            title=ai_result.get('title', 'Bilinmeyen Fatura'),
            amount=ai_result.get('amount', 0.0),
            date=ai_result.get('date', 'Bilinmiyor'),
            ai_analysis=ai_result.get('analysis', '') + "\n\n" + ai_result.get('anomaly_message', '')
        )
        db.session.add(new_invoice)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Fatura başarıyla analiz edildi ve sisteme eklendi!",
            "invoice": new_invoice.to_dict(),
            "ai_result": ai_result
        }), 201

    except Exception as e:
        print(f"Invoice analysis error: {e}")
        return jsonify({"error": f"Fatura analizi sırasında hata oluştu: {str(e)}"}), 500

    finally:
        # Geçici dosyayı temizle
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except:
            pass
