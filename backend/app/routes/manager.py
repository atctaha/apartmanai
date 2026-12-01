"""
Manager routes - Resident management, apartment management, dashboard
"""
from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from sqlalchemy import func

from config.database import db
from app.models.user import User
from app.models.apartment import Apartment
from app.models.announcement import Announcement
from app.models.complaint import Complaint
from app.models.payment import Payment
from app.models.expense import Expense
from app.models.anomaly import Anomaly
from app.utils.decorators import manager_required
from app.utils.helpers import hash_password, paginate_query

# Create blueprint
bp = Blueprint('manager', __name__, url_prefix='/api/v1/manager')


# ==================== RESIDENT MANAGEMENT ====================

@bp.route('/residents', methods=['POST'])
@manager_required
def add_resident(current_user):
    """
    POST /api/v1/manager/residents
    Add a new resident

    Request body:
    {
        "email": "resident@email.com",
        "password": "temp123",
        "full_name": "John Doe",
        "phone": "05551234567",
        "apartment_id": 5
    }
    """
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['email', 'password', 'full_name']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400

        email = data['email'].strip().lower()
        password = data['password']
        full_name = data['full_name'].strip()
        phone = data.get('phone', '').strip()
        apartment_id = data.get('apartment_id')

        # Check if email already exists
        if User.query.filter_by(email=email).first():
            return jsonify({
                'success': False,
                'error': 'Email already exists'
            }), 400

        # Validate apartment if provided
        if apartment_id:
            apartment = Apartment.query.get(apartment_id)
            if not apartment:
                return jsonify({
                    'success': False,
                    'error': 'Apartment not found'
                }), 404

            # Check if apartment is already occupied
            existing_resident = User.query.filter_by(apartment_id=apartment_id, role='resident').first()
            if existing_resident:
                return jsonify({
                    'success': False,
                    'error': f'Apartment {apartment.apartment_number} is already occupied'
                }), 400

        # Create new resident
        new_resident = User(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            phone=phone,
            role='resident',
            apartment_id=apartment_id,
            is_active=True
        )

        db.session.add(new_resident)

        # Update apartment occupancy
        if apartment_id:
            apartment.is_occupied = True

        db.session.commit()

        # TODO: Send email with credentials (will be implemented in email service)

        return jsonify({
            'success': True,
            'data': new_resident.to_dict(),
            'message': 'Resident added successfully'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/residents', methods=['GET'])
@manager_required
def list_residents(current_user):
    """
    GET /api/v1/manager/residents
    List all residents with pagination and filters

    Query params:
    - page: Page number (default: 1)
    - limit: Items per page (default: 20)
    - apartment_id: Filter by apartment
    - is_active: Filter by active status (true/false)
    """
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        apartment_id = request.args.get('apartment_id', type=int)
        is_active = request.args.get('is_active')

        # Build query
        query = User.query.filter_by(role='resident')

        # Apply filters
        if apartment_id:
            query = query.filter_by(apartment_id=apartment_id)

        if is_active is not None:
            is_active_bool = is_active.lower() == 'true'
            query = query.filter_by(is_active=is_active_bool)

        # Order by creation date (newest first)
        query = query.order_by(User.created_at.desc())

        # Paginate
        result = paginate_query(query, page, limit)

        # Convert to dict
        residents = [resident.to_dict() for resident in result['items']]

        return jsonify({
            'success': True,
            'data': {
                'residents': residents,
                'pagination': result['pagination']
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/residents/<int:resident_id>', methods=['PUT'])
@manager_required
def update_resident(current_user, resident_id):
    """
    PUT /api/v1/manager/residents/:id
    Update resident information

    Request body:
    {
        "full_name": "Updated Name",
        "phone": "05559999999",
        "apartment_id": 7,
        "is_active": true
    }
    """
    try:
        resident = User.query.get(resident_id)

        if not resident or resident.role != 'resident':
            return jsonify({
                'success': False,
                'error': 'Resident not found'
            }), 404

        data = request.get_json()

        # Update fields
        if 'full_name' in data:
            resident.full_name = data['full_name'].strip()

        if 'phone' in data:
            resident.phone = data['phone'].strip()

        if 'is_active' in data:
            resident.is_active = data['is_active']

        # Update apartment
        if 'apartment_id' in data:
            new_apartment_id = data['apartment_id']

            # If apartment is changing
            if new_apartment_id != resident.apartment_id:
                # Free old apartment
                if resident.apartment_id:
                    old_apartment = Apartment.query.get(resident.apartment_id)
                    if old_apartment:
                        old_apartment.is_occupied = False

                # Check new apartment
                if new_apartment_id:
                    new_apartment = Apartment.query.get(new_apartment_id)
                    if not new_apartment:
                        return jsonify({
                            'success': False,
                            'error': 'New apartment not found'
                        }), 404

                    # Check if new apartment is occupied
                    existing_resident = User.query.filter_by(
                        apartment_id=new_apartment_id,
                        role='resident'
                    ).filter(User.id != resident_id).first()

                    if existing_resident:
                        return jsonify({
                            'success': False,
                            'error': f'Apartment {new_apartment.apartment_number} is already occupied'
                        }), 400

                    new_apartment.is_occupied = True

                resident.apartment_id = new_apartment_id

        resident.updated_at = datetime.utcnow()
        db.session.commit()

        return jsonify({
            'success': True,
            'data': resident.to_dict(),
            'message': 'Resident updated successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/residents/<int:resident_id>', methods=['DELETE'])
@manager_required
def delete_resident(current_user, resident_id):
    """
    DELETE /api/v1/manager/residents/:id
    Delete a resident
    """
    try:
        resident = User.query.get(resident_id)

        if not resident or resident.role != 'resident':
            return jsonify({
                'success': False,
                'error': 'Resident not found'
            }), 404

        # Free apartment
        if resident.apartment_id:
            apartment = Apartment.query.get(resident.apartment_id)
            if apartment:
                apartment.is_occupied = False

        db.session.delete(resident)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Resident deleted successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==================== APARTMENT MANAGEMENT ====================

@bp.route('/apartments', methods=['POST'])
@manager_required
def add_apartment(current_user):
    """
    POST /api/v1/manager/apartments
    Add a new apartment

    Request body:
    {
        "apartment_number": "B-205",
        "floor": 2,
        "block": "B",
        "size_m2": 120.5
    }
    """
    try:
        data = request.get_json()

        # Validate required fields
        if not data.get('apartment_number'):
            return jsonify({
                'success': False,
                'error': 'apartment_number is required'
            }), 400

        apartment_number = data['apartment_number'].strip()

        # Check if apartment number already exists
        if Apartment.query.filter_by(apartment_number=apartment_number).first():
            return jsonify({
                'success': False,
                'error': 'Apartment number already exists'
            }), 400

        # Create new apartment
        new_apartment = Apartment(
            apartment_number=apartment_number,
            floor=data.get('floor'),
            block=data.get('block', '').strip(),
            size_m2=data.get('size_m2'),
            is_occupied=False
        )

        db.session.add(new_apartment)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': new_apartment.to_dict(),
            'message': 'Apartment added successfully'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/apartments', methods=['GET'])
@manager_required
def list_apartments(current_user):
    """
    GET /api/v1/manager/apartments
    List all apartments

    Query params:
    - is_occupied: Filter by occupancy (true/false)
    """
    try:
        is_occupied = request.args.get('is_occupied')

        # Build query
        query = Apartment.query

        # Apply filter
        if is_occupied is not None:
            is_occupied_bool = is_occupied.lower() == 'true'
            query = query.filter_by(is_occupied=is_occupied_bool)

        # Order by apartment number
        apartments = query.order_by(Apartment.apartment_number).all()

        # Convert to dict with resident info
        apartments_data = [apt.to_dict(include_resident=True) for apt in apartments]

        return jsonify({
            'success': True,
            'data': {
                'apartments': apartments_data
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==================== DASHBOARD STATS ====================

@bp.route('/dashboard/stats', methods=['GET'])
@manager_required
def dashboard_stats(current_user):
    """
    GET /api/v1/manager/dashboard/stats
    Get dashboard statistics
    """
    try:
        # Apartment stats
        total_apartments = Apartment.query.count()
        occupied_apartments = Apartment.query.filter_by(is_occupied=True).count()

        # Resident stats
        total_residents = User.query.filter_by(role='resident').count()
        active_residents = User.query.filter_by(role='resident', is_active=True).count()

        # Complaint stats
        pending_complaints = Complaint.query.filter_by(status='pending').count()
        total_complaints = Complaint.query.count()

        # Payment stats
        pending_payments = Payment.query.filter_by(status='pending').count()
        overdue_payments = Payment.query.filter_by(status='overdue').count()

        # Calculate this month's revenue
        current_month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        monthly_revenue = db.session.query(func.sum(Payment.amount)).filter(
            Payment.status == 'paid',
            Payment.paid_at >= current_month_start
        ).scalar() or 0

        # Calculate this month's expenses
        monthly_expenses = db.session.query(func.sum(Expense.amount)).filter(
            Expense.expense_date >= current_month_start.date()
        ).scalar() or 0

        # Recent anomalies (unacknowledged)
        recent_anomalies = Anomaly.query.filter_by(is_acknowledged=False).count()

        return jsonify({
            'success': True,
            'data': {
                'apartments': {
                    'total': total_apartments,
                    'occupied': occupied_apartments,
                    'vacant': total_apartments - occupied_apartments
                },
                'residents': {
                    'total': total_residents,
                    'active': active_residents,
                    'inactive': total_residents - active_residents
                },
                'complaints': {
                    'total': total_complaints,
                    'pending': pending_complaints
                },
                'payments': {
                    'pending': pending_payments,
                    'overdue': overdue_payments
                },
                'finance': {
                    'monthly_revenue': float(monthly_revenue),
                    'monthly_expenses': float(monthly_expenses),
                    'net_income': float(monthly_revenue - monthly_expenses)
                },
                'anomalies': {
                    'unacknowledged': recent_anomalies
                }
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
