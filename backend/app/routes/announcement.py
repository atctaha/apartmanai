"""
Announcement routes - CRUD operations for announcements
"""
from flask import Blueprint, request, jsonify
from datetime import datetime

from config.database import db
from app.models.announcement import Announcement
from app.utils.decorators import manager_required, auth_required
from app.utils.helpers import paginate_query

# Create blueprint
bp = Blueprint('announcements', __name__, url_prefix='/api/v1/announcements')


@bp.route('', methods=['POST'])
@manager_required
def create_announcement(current_user):
    """
    POST /api/v1/announcements
    Create a new announcement (manager only)

    Request body:
    {
        "title": "Maintenance Notice",
        "content": "Water will be shut off tomorrow...",
        "priority": "high"
    }
    """
    try:
        data = request.get_json()

        # Validate required fields
        if not data.get('title') or not data.get('content'):
            return jsonify({
                'success': False,
                'error': 'Title and content are required'
            }), 400

        title = data['title'].strip()
        content = data['content'].strip()
        priority = data.get('priority', 'medium')

        # Validate priority
        valid_priorities = ['low', 'medium', 'high', 'urgent']
        if priority not in valid_priorities:
            return jsonify({
                'success': False,
                'error': f'Priority must be one of: {", ".join(valid_priorities)}'
            }), 400

        # Create announcement
        new_announcement = Announcement(
            title=title,
            content=content,
            created_by=current_user.id,
            priority=priority,
            is_active=True
        )

        db.session.add(new_announcement)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': new_announcement.to_dict(),
            'message': 'Announcement created successfully'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('', methods=['GET'])
@auth_required
def list_announcements(current_user):
    """
    GET /api/v1/announcements
    List all announcements with pagination

    Query params:
    - page: Page number (default: 1)
    - limit: Items per page (default: 20)
    - priority: Filter by priority (low, medium, high, urgent)
    - is_active: Filter by active status (true/false)
    """
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        priority = request.args.get('priority')
        is_active = request.args.get('is_active')

        # Build query
        query = Announcement.query

        # Apply filters
        if priority:
            query = query.filter_by(priority=priority)

        if is_active is not None:
            is_active_bool = is_active.lower() == 'true'
            query = query.filter_by(is_active=is_active_bool)

        # Order by created date (newest first)
        query = query.order_by(Announcement.created_at.desc())

        # Paginate
        result = paginate_query(query, page, limit)

        # Convert to dict
        announcements = [announcement.to_dict() for announcement in result['items']]

        return jsonify({
            'success': True,
            'data': {
                'announcements': announcements,
                'pagination': result['pagination']
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/<int:announcement_id>', methods=['GET'])
@auth_required
def get_announcement(current_user, announcement_id):
    """
    GET /api/v1/announcements/:id
    Get a single announcement by ID
    """
    try:
        announcement = Announcement.query.get(announcement_id)

        if not announcement:
            return jsonify({
                'success': False,
                'error': 'Announcement not found'
            }), 404

        return jsonify({
            'success': True,
            'data': announcement.to_dict()
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/<int:announcement_id>', methods=['PUT'])
@manager_required
def update_announcement(current_user, announcement_id):
    """
    PUT /api/v1/announcements/:id
    Update an announcement (manager only)

    Request body:
    {
        "title": "Updated Title",
        "content": "Updated content",
        "priority": "urgent",
        "is_active": true
    }
    """
    try:
        announcement = Announcement.query.get(announcement_id)

        if not announcement:
            return jsonify({
                'success': False,
                'error': 'Announcement not found'
            }), 404

        data = request.get_json()

        # Update fields
        if 'title' in data:
            announcement.title = data['title'].strip()

        if 'content' in data:
            announcement.content = data['content'].strip()

        if 'priority' in data:
            priority = data['priority']
            valid_priorities = ['low', 'medium', 'high', 'urgent']
            if priority not in valid_priorities:
                return jsonify({
                    'success': False,
                    'error': f'Priority must be one of: {", ".join(valid_priorities)}'
                }), 400
            announcement.priority = priority

        if 'is_active' in data:
            announcement.is_active = data['is_active']

        announcement.updated_at = datetime.utcnow()
        db.session.commit()

        return jsonify({
            'success': True,
            'data': announcement.to_dict(),
            'message': 'Announcement updated successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/<int:announcement_id>', methods=['DELETE'])
@manager_required
def delete_announcement(current_user, announcement_id):
    """
    DELETE /api/v1/announcements/:id
    Delete an announcement (manager only)
    """
    try:
        announcement = Announcement.query.get(announcement_id)

        if not announcement:
            return jsonify({
                'success': False,
                'error': 'Announcement not found'
            }), 404

        db.session.delete(announcement)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Announcement deleted successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
