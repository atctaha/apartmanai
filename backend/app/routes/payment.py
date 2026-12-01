"""
Payment routes - Payment management and simulation
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
import uuid

from config.database import db
from app.models.payment import Payment
from app.models.user import User
from app.models.apartment import Apartment
from app.utils.decorators import manager_required, resident_required, auth_required
from app.utils.helpers import paginate_query

# Create blueprint
bp = Blueprint('payments', __name__, url_prefix='/api/v1/payments')


@bp.route('', methods=['POST'])
@manager_required
def create_payment(current_user):
    """
    POST /api/v1/payments
    Create a new payment for a resident (manager only)

    Request body:
    {
        "user_id": 5,
        "payment_type": "monthly_dues",
        "amount": 500.00,
        "payment_month": "2024-01",
        "description": "January monthly dues"
    }
    """
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['user_id', 'payment_type', 'amount', 'payment_month']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400

        user_id = data['user_id']
        payment_type = data['payment_type']
        amount = data['amount']
        payment_month = data['payment_month']
        description = data.get('description', '').strip()

        # Validate user exists and is a resident
        user = User.query.get(user_id)
        if not user or user.role != 'resident':
            return jsonify({
                'success': False,
                'error': 'Resident not found'
            }), 404

        # Validate payment type
        valid_types = ['monthly_dues', 'special_assessment', 'utility', 'penalty', 'other']
        if payment_type not in valid_types:
            return jsonify({
                'success': False,
                'error': f'Payment type must be one of: {", ".join(valid_types)}'
            }), 400

        # Validate amount
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'Amount must be a positive number'
            }), 400

        # Check if payment already exists for this user and month
        existing_payment = Payment.query.filter_by(
            user_id=user_id,
            payment_month=payment_month,
            payment_type=payment_type
        ).first()

        if existing_payment:
            return jsonify({
                'success': False,
                'error': f'Payment already exists for {payment_month}'
            }), 400

        # Create payment
        new_payment = Payment(
            user_id=user_id,
            payment_type=payment_type,
            amount=amount,
            payment_month=payment_month,
            description=description,
            status='pending'
        )

        db.session.add(new_payment)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': new_payment.to_dict(),
            'message': 'Payment created successfully'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('', methods=['GET'])
@auth_required
def list_payments(current_user):
    """
    GET /api/v1/payments
    List payments with pagination

    Query params:
    - page: Page number (default: 1)
    - limit: Items per page (default: 20)
    - payment_type: Filter by type (monthly_dues, special_assessment, utility, penalty, other)
    - status: Filter by status (pending, paid, overdue)
    - payment_month: Filter by month (e.g., "2024-01")
    - user_id: Filter by user (manager only)

    Notes:
    - Residents can only see their own payments
    - Managers can see all payments
    """
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        payment_type = request.args.get('payment_type')
        status = request.args.get('status')
        payment_month = request.args.get('payment_month')
        user_id = request.args.get('user_id', type=int)

        # Build query
        query = Payment.query

        # Residents can only see their own payments
        if current_user.role == 'resident':
            query = query.filter_by(user_id=current_user.id)
        # Managers can filter by user_id
        elif user_id:
            query = query.filter_by(user_id=user_id)

        # Apply filters
        if payment_type:
            query = query.filter_by(payment_type=payment_type)

        if status:
            query = query.filter_by(status=status)

        if payment_month:
            query = query.filter_by(payment_month=payment_month)

        # Order by payment month (newest first)
        query = query.order_by(Payment.payment_month.desc(), Payment.created_at.desc())

        # Paginate
        result = paginate_query(query, page, limit)

        # Convert to dict
        payments = [payment.to_dict() for payment in result['items']]

        return jsonify({
            'success': True,
            'data': {
                'payments': payments,
                'pagination': result['pagination']
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/<int:payment_id>/pay', methods=['POST'])
@resident_required
def simulate_payment(current_user, payment_id):
    """
    POST /api/v1/payments/:id/pay
    Simulate payment (resident only)

    Request body:
    {
        "payment_method": "credit_card"  // optional
    }

    This endpoint simulates a payment by:
    1. Generating a unique transaction ID
    2. Marking the payment as paid
    3. Recording the payment date
    """
    try:
        payment = Payment.query.get(payment_id)

        if not payment:
            return jsonify({
                'success': False,
                'error': 'Payment not found'
            }), 404

        # Check permission - residents can only pay their own payments
        if payment.user_id != current_user.id:
            return jsonify({
                'success': False,
                'error': 'Access denied'
            }), 403

        # Check if already paid
        if payment.status == 'paid':
            return jsonify({
                'success': False,
                'error': 'Payment already completed'
            }), 400

        data = request.get_json() or {}
        payment_method = data.get('payment_method', 'credit_card')

        # Generate unique transaction ID
        transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"

        # Update payment
        payment.status = 'paid'
        payment.paid_at = datetime.utcnow()
        payment.transaction_id = transaction_id
        payment.payment_method = payment_method

        db.session.commit()

        return jsonify({
            'success': True,
            'data': payment.to_dict(),
            'message': 'Payment completed successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
