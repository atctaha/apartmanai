"""
Authentication routes - Login, Logout, Get current user
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity

from app.models.user import User
from app.utils.helpers import verify_password
from app.utils.decorators import auth_required

# Create blueprint
bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')


@bp.route('/login', methods=['POST'])
def login():
    """
    POST /api/v1/auth/login
    Login with email and password

    Request body:
    {
        "email": "user@example.com",
        "password": "password123"
    }

    Returns:
    {
        "success": true,
        "data": {
            "token": "jwt_access_token",
            "refresh_token": "jwt_refresh_token",
            "user": { user_object }
        }
    }
    """
    try:
        data = request.get_json()

        # Validate input
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400

        email = data.get('email', '').strip().lower()
        password = data.get('password', '')

        if not email or not password:
            return jsonify({
                'success': False,
                'error': 'Email and password are required'
            }), 400

        # Find user by email
        user = User.query.filter_by(email=email).first()

        if not user:
            return jsonify({
                'success': False,
                'error': 'Invalid email or password'
            }), 401

        # Verify password
        if not verify_password(password, user.password_hash):
            return jsonify({
                'success': False,
                'error': 'Invalid email or password'
            }), 401

        # Check if account is active
        if not user.is_active:
            return jsonify({
                'success': False,
                'error': 'Account is deactivated'
            }), 403

        # Create JWT tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)

        return jsonify({
            'success': True,
            'data': {
                'token': access_token,
                'refresh_token': refresh_token,
                'user': user.to_dict()
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """
    POST /api/v1/auth/logout
    Logout current user (client should delete token)

    Returns:
    {
        "success": true,
        "message": "Successfully logged out"
    }
    """
    # In a real implementation, you might want to blacklist the token
    # For now, client-side token deletion is sufficient
    return jsonify({
        'success': True,
        'message': 'Successfully logged out'
    }), 200


@bp.route('/me', methods=['GET'])
@auth_required
def get_current_user(current_user):
    """
    GET /api/v1/auth/me
    Get current authenticated user information

    Returns:
    {
        "success": true,
        "data": { user_object }
    }
    """
    try:
        return jsonify({
            'success': True,
            'data': current_user.to_dict()
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """
    POST /api/v1/auth/refresh
    Refresh access token using refresh token

    Returns:
    {
        "success": true,
        "data": {
            "token": "new_jwt_access_token"
        }
    }
    """
    try:
        user_id = get_jwt_identity()
        new_access_token = create_access_token(identity=user_id)

        return jsonify({
            'success': True,
            'data': {
                'token': new_access_token
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
