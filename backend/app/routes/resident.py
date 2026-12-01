"""
Resident routes - Profile management
"""
from flask import Blueprint, request, jsonify
from datetime import datetime

from config.database import db
from app.models.payment import Payment
from app.utils.decorators import resident_required

# Create blueprint
bp = Blueprint('resident', __name__, url_prefix='/api/v1/resident')


@bp.route('/profile', methods=['GET'])
@resident_required
def get_profile(current_user):
    """
    GET /api/v1/resident/profile
    Get current resident's profile with apartment and outstanding payments

    Returns:
    {
        "success": true,
        "data": {
            "id": 2,
            "email": "resident@email.com",
            "full_name": "John Doe",
            "phone": "05551234567",
            "apartment": {...},
            "outstanding_payments": [...]
        }
    }
    """
    try:
        # Get user profile
        profile_data = current_user.to_dict()

        # Get outstanding payments
        outstanding_payments = Payment.query.filter_by(
            user_id=current_user.id,
            status='pending'
        ).order_by(Payment.payment_month).all()

        # Also get overdue payments
        overdue_payments = Payment.query.filter_by(
            user_id=current_user.id,
            status='overdue'
        ).order_by(Payment.payment_month).all()

        # Combine and convert to dict
        all_outstanding = outstanding_payments + overdue_payments
        outstanding_data = [payment.to_dict(include_user=False, include_apartment=False)
                           for payment in all_outstanding]

        # Add outstanding payments to profile
        profile_data['outstanding_payments'] = outstanding_data
        profile_data['outstanding_count'] = len(outstanding_data)

        # Calculate total outstanding amount
        total_outstanding = sum(float(payment.amount) for payment in all_outstanding)
        profile_data['total_outstanding_amount'] = total_outstanding

        return jsonify({
            'success': True,
            'data': profile_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/profile', methods=['PUT'])
@resident_required
def update_profile(current_user):
    """
    PUT /api/v1/resident/profile
    Update resident's profile (only phone number allowed)

    Request body:
    {
        "phone": "05559876543"
    }

    Returns:
    {
        "success": true,
        "data": {...},
        "message": "Profile updated successfully"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400

        # Only allow phone number update
        # Residents cannot change email, name, or apartment
        if 'phone' in data:
            current_user.phone = data['phone'].strip()
            current_user.updated_at = datetime.utcnow()

            db.session.commit()

            return jsonify({
                'success': True,
                'data': current_user.to_dict(),
                'message': 'Profile updated successfully'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Only phone number can be updated'
            }), 400

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
