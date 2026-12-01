"""
Complaint routes - Complaint management and responses
"""
from flask import Blueprint, request, jsonify
from datetime import datetime

from config.database import db
from app.models.complaint import Complaint, ComplaintResponse
from app.models.user import User
from app.utils.decorators import manager_required, resident_required, auth_required
from app.utils.helpers import paginate_query

# Create blueprint
bp = Blueprint('complaints', __name__, url_prefix='/api/v1/complaints')


@bp.route('', methods=['POST'])
@resident_required
def create_complaint(current_user):
    """
    POST /api/v1/complaints
    Create a new complaint (resident only)

    Request body:
    {
        "title": "Water leak in bathroom",
        "description": "There is a water leak...",
        "category": "maintenance"
    }
    """
    try:
        data = request.get_json()

        # Validate required fields
        if not data.get('title') or not data.get('description'):
            return jsonify({
                'success': False,
                'error': 'Title and description are required'
            }), 400

        title = data['title'].strip()
        description = data['description'].strip()
        category = data.get('category', 'other')

        # Validate category
        valid_categories = ['maintenance', 'noise', 'cleanliness', 'security', 'other']
        if category not in valid_categories:
            return jsonify({
                'success': False,
                'error': f'Category must be one of: {", ".join(valid_categories)}'
            }), 400

        # Create complaint
        new_complaint = Complaint(
            title=title,
            description=description,
            category=category,
            user_id=current_user.id,
            status='pending'
        )

        db.session.add(new_complaint)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': new_complaint.to_dict(),
            'message': 'Complaint created successfully'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('', methods=['GET'])
@auth_required
def list_complaints(current_user):
    """
    GET /api/v1/complaints
    List complaints with pagination

    Query params:
    - page: Page number (default: 1)
    - limit: Items per page (default: 20)
    - category: Filter by category (maintenance, noise, cleanliness, security, other)
    - status: Filter by status (pending, in_progress, resolved, rejected)
    - user_id: Filter by user (manager only)

    Notes:
    - Residents can only see their own complaints
    - Managers can see all complaints
    """
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        category = request.args.get('category')
        status = request.args.get('status')
        user_id = request.args.get('user_id', type=int)

        # Build query
        query = Complaint.query

        # Residents can only see their own complaints
        if current_user.role == 'resident':
            query = query.filter_by(user_id=current_user.id)
        # Managers can filter by user_id
        elif user_id:
            query = query.filter_by(user_id=user_id)

        # Apply filters
        if category:
            query = query.filter_by(category=category)

        if status:
            query = query.filter_by(status=status)

        # Order by created date (newest first)
        query = query.order_by(Complaint.created_at.desc())

        # Paginate
        result = paginate_query(query, page, limit)

        # Convert to dict
        complaints = [complaint.to_dict() for complaint in result['items']]

        return jsonify({
            'success': True,
            'data': {
                'complaints': complaints,
                'pagination': result['pagination']
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/<int:complaint_id>', methods=['GET'])
@auth_required
def get_complaint(current_user, complaint_id):
    """
    GET /api/v1/complaints/:id
    Get a single complaint by ID with responses

    Notes:
    - Residents can only view their own complaints
    - Managers can view all complaints
    """
    try:
        complaint = Complaint.query.get(complaint_id)

        if not complaint:
            return jsonify({
                'success': False,
                'error': 'Complaint not found'
            }), 404

        # Check permission - residents can only view their own complaints
        if current_user.role == 'resident' and complaint.user_id != current_user.id:
            return jsonify({
                'success': False,
                'error': 'Access denied'
            }), 403

        return jsonify({
            'success': True,
            'data': complaint.to_dict(include_responses=True)
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/<int:complaint_id>', methods=['PUT'])
@manager_required
def update_complaint_status(current_user, complaint_id):
    """
    PUT /api/v1/complaints/:id
    Update complaint status (manager only)

    Request body:
    {
        "status": "in_progress"
    }

    Valid statuses: pending, in_progress, resolved, rejected
    """
    try:
        complaint = Complaint.query.get(complaint_id)

        if not complaint:
            return jsonify({
                'success': False,
                'error': 'Complaint not found'
            }), 404

        data = request.get_json()

        # Validate status
        if 'status' not in data:
            return jsonify({
                'success': False,
                'error': 'Status is required'
            }), 400

        status = data['status']
        valid_statuses = ['pending', 'in_progress', 'resolved', 'rejected']
        if status not in valid_statuses:
            return jsonify({
                'success': False,
                'error': f'Status must be one of: {", ".join(valid_statuses)}'
            }), 400

        complaint.status = status
        complaint.updated_at = datetime.utcnow()

        # Set resolved_at if status is resolved
        if status == 'resolved' and not complaint.resolved_at:
            complaint.resolved_at = datetime.utcnow()

        db.session.commit()

        return jsonify({
            'success': True,
            'data': complaint.to_dict(),
            'message': 'Complaint status updated successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/<int:complaint_id>/responses', methods=['POST'])
@manager_required
def add_complaint_response(current_user, complaint_id):
    """
    POST /api/v1/complaints/:id/responses
    Add a response to a complaint (manager only)

    Request body:
    {
        "response_text": "We have dispatched a technician..."
    }
    """
    try:
        complaint = Complaint.query.get(complaint_id)

        if not complaint:
            return jsonify({
                'success': False,
                'error': 'Complaint not found'
            }), 404

        data = request.get_json()

        # Validate response text
        if not data.get('response_text'):
            return jsonify({
                'success': False,
                'error': 'Response text is required'
            }), 400

        response_text = data['response_text'].strip()

        # Create response
        new_response = ComplaintResponse(
            complaint_id=complaint_id,
            response=response_text,
            responder_id=current_user.id
        )

        db.session.add(new_response)

        # Update complaint status to in_progress if it was pending
        if complaint.status == 'pending':
            complaint.status = 'in_progress'

        complaint.updated_at = datetime.utcnow()
        db.session.commit()

        return jsonify({
            'success': True,
            'data': new_response.to_dict(),
            'message': 'Response added successfully'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
