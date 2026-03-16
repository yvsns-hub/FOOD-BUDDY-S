"""
JWT Authentication Utilities
generate_token, decode_token, token_required, admin_required
"""

import jwt
import os
import sys
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify

# Add backend directory to path so config can be imported
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config


def generate_token(user_id, email, role='user'):
    """Generate a signed JWT token valid for JWT_EXPIRATION_HOURS hours"""
    payload = {
        'user_id': str(user_id),
        'email': email,
        'role': role,
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(hours=Config.JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm='HS256')


def decode_token(token):
    """Decode and verify a JWT token. Returns (payload, error_message)."""
    try:
        payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
        return payload, None
    except jwt.ExpiredSignatureError:
        return None, 'Token has expired. Please log in again.'
    except jwt.InvalidTokenError as e:
        return None, f'Invalid token: {str(e)}'


def _extract_token():
    """Helper to pull Bearer token from Authorization header"""
    auth = request.headers.get('Authorization', '')
    if auth.startswith('Bearer '):
        return auth.split(' ', 1)[1]
    return None


def token_required(f):
    """
    Decorator: requires a valid JWT token.
    Injects the full user dict as the first argument AND sets request.current_user.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = _extract_token()
        if not token:
            return jsonify({'success': False, 'error': 'Authorization token required'}), 401

        payload, error = decode_token(token)
        if error:
            return jsonify({'success': False, 'error': error}), 401

        # Fetch full user from database
        from models.user import User
        user = User.find_by_id(payload['user_id'])
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 401

        # Make payload available on request context too (for backward compat)
        request.current_user = payload

        return f(user, *args, **kwargs)
    return decorated


def admin_required(f):
    """
    Decorator: requires a valid JWT token with role == 'admin'.
    Injects the full user dict as the first argument.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = _extract_token()
        if not token:
            return jsonify({'success': False, 'error': 'Authorization token required'}), 401

        payload, error = decode_token(token)
        if error:
            return jsonify({'success': False, 'error': error}), 401

        if payload.get('role') != 'admin':
            return jsonify({'success': False, 'error': 'Admin access required'}), 403

        from models.user import User
        user = User.find_by_id(payload['user_id'])
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 401

        request.current_user = payload
        return f(user, *args, **kwargs)
    return decorated
