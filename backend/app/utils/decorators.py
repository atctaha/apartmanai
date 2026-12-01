"""
Custom decorators for authentication and authorization
"""
from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity

from app.models.user import User


def jwt_required_custom(fn):
    """
    Custom JWT required decorator that also fetches the user
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        return fn(*args, **kwargs)
    return wrapper


def manager_required(fn):
    """
    Decorator to require manager role
    Usage: @manager_required
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        # Verify JWT token
        verify_jwt_in_request()

        # Get user identity from token
        user_id = get_jwt_identity()

        # Fetch user from database
        user = User.query.get(user_id)

        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404

        if not user.is_active:
            return jsonify({
                'success': False,
                'error': 'Account is deactivated'
            }), 403

        if user.role != 'manager':
            return jsonify({
                'success': False,
                'error': 'Manager access required'
            }), 403

        # Pass user to the route function
        return fn(current_user=user, *args, **kwargs)

    return wrapper


def resident_required(fn):
    """
    Decorator to require resident role
    Usage: @resident_required
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        # Verify JWT token
        verify_jwt_in_request()

        # Get user identity from token
        user_id = get_jwt_identity()

        # Fetch user from database
        user = User.query.get(user_id)

        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404

        if not user.is_active:
            return jsonify({
                'success': False,
                'error': 'Account is deactivated'
            }), 403

        if user.role != 'resident':
            return jsonify({
                'success': False,
                'error': 'Resident access required'
            }), 403

        # Pass user to the route function
        return fn(current_user=user, *args, **kwargs)

    return wrapper


def auth_required(fn):
    """
    Decorator to require any authenticated user (manager or resident)
    Usage: @auth_required
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        # Verify JWT token
        verify_jwt_in_request()

        # Get user identity from token
        user_id = get_jwt_identity()

        # Fetch user from database
        user = User.query.get(user_id)

        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404

        if not user.is_active:
            return jsonify({
                'success': False,
                'error': 'Account is deactivated'
            }), 403

        # Pass user to the route function
        return fn(current_user=user, *args, **kwargs)

    return wrapper
