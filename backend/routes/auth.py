from flask import Blueprint, request, jsonify
from email_validator import validate_email, EmailNotValidError
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.user import User
from utils.auth import generate_token, decode_token, token_required

# Create Blueprint
auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login-otp', methods=['POST'])
def login_with_otp():
    """Login user after OTP verification (phone-based)"""
    try:
        data = request.get_json()
        phone = data.get('phone', '').strip()
        
        if not phone:
            return jsonify({'success': False, 'error': 'Phone required'}), 400
        
        # Normalize phone format (remove spaces, dashes, etc)
        phone_normalized = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        
        # Try to find user with normalized phone first
        user = User.find_by_phone(phone_normalized)
        
        # If not found, try original format
        if not user:
            user = User.find_by_phone(phone)
        
        # If still not found, try without +91
        if not user and phone_normalized.startswith('+91'):
            user = User.find_by_phone(phone_normalized[3:])
        
        # If still not found, try with +91
        if not user and not phone_normalized.startswith('+'):
            user = User.find_by_phone('+91' + phone_normalized)
        
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        # Generate token - FIXED: Pass correct arguments
        token = generate_token(str(user['_id']), user['email'], user.get('role', 'user'))
        
        return jsonify({
            'success': True,
            'token': token,
            'user': {
                '_id': str(user['_id']),
                'email': user['email'],
                'name': user['name'],
                'phone': user.get('phone'),
                'role': user.get('role', 'user')
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user
    
    Body:
        email: User email
        password: User password
        name: User full name
        phone: User phone (optional)
    
    Returns:
        JSON with success status and token
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data:
            return jsonify({
                'success': False,
                'message': 'No data provided'
            }), 400
        
        email = data.get('email', '').strip()
        password = data.get('password', '').strip()
        name = data.get('name', '').strip()
        phone = data.get('phone', '').strip()
        
        # Validate email
        if not email:
            return jsonify({
                'success': False,
                'message': 'Email is required'
            }), 400
        
        try:
            valid = validate_email(email)
            email = valid.email
        except EmailNotValidError as e:
            return jsonify({
                'success': False,
                'message': f'Invalid email: {str(e)}'
            }), 400
        
        # Validate password
        if not password:
            return jsonify({
                'success': False,
                'message': 'Password is required'
            }), 400
        
        if len(password) < 6:
            return jsonify({
                'success': False,
                'message': 'Password must be at least 6 characters'
            }), 400
        
        # Validate name
        if not name:
            return jsonify({
                'success': False,
                'message': 'Name is required'
            }), 400
        
        # Normalize phone format (remove spaces, dashes, parentheses)
        if phone:
            phone = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        
        # Create user
        user_id = User.create(
            email=email,
            password=password,
            name=name,
            phone=phone if phone else None
        )
        
        # Generate token
        token = generate_token(user_id, email, 'user')
        
        return jsonify({
            'success': True,
            'message': 'User registered successfully',
            'token': token,
            'user': {
                'id': user_id,
                'email': email,
                'name': name,
                'role': 'user'
            }
        }), 201
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Login user
    
    Body:
        email: User email
        password: User password
    
    Returns:
        JSON with success status and token
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No data provided'
            }), 400
        
        email = data.get('email', '').strip()
        password = data.get('password', '').strip()
        
        # Validate input
        if not email or not password:
            return jsonify({
                'success': False,
                'message': 'Email and password are required'
            }), 400
        
        # Find user
        user = User.find_by_email(email)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401
        
        # Check if account is active
        if not user.get('is_active', True):
            return jsonify({
                'success': False,
                'message': 'Account is deactivated'
            }), 401
        
        # Verify password
        if not User.verify_password(user['password'], password):
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401
        
        # Generate token
        token = generate_token(
            str(user['_id']),
            user['email'],
            user.get('role', 'user')
        )
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': str(user['_id']),
                'email': user['email'],
                'name': user['name'],
                'role': user.get('role', 'user'),
                'phone': user.get('phone'),
                'profile_image': user.get('profile_image')
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400


@auth_bp.route('/verify', methods=['GET'])
@token_required
def verify(user):
    """
    Verify token and get current user info

    Headers:
        Authorization: Bearer <token>

    Returns:
        JSON with user information
    """
    try:
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404

        return jsonify({
            'success': True,
            'user': {
                'id': str(user['_id']),
                'email': user['email'],
                'name': user['name'],
                'role': user.get('role', 'user'),
                'phone': user.get('phone'),
                'profile_image': user.get('profile_image'),
                'addresses': user.get('addresses', [])
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400


@auth_bp.route('/me', methods=['GET'])
@token_required
def get_profile(user):
    """
    Get current user profile (same as verify, just different endpoint)

    Headers:
        Authorization: Bearer <token>
    """
    try:
        return jsonify({
            'success': True,
            'user': {
                'id': str(user['_id']),
                'email': user['email'],
                'name': user['name'],
                'role': user.get('role', 'user'),
                'phone': user.get('phone'),
                'profile_image': user.get('profile_image'),
                'addresses': user.get('addresses', [])
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Reset password after email OTP verification"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip().lower()
        new_password = data.get('newPassword', '')
        
        if not email or not new_password:
            return jsonify({'success': False, 'error': 'Email and new password required'}), 400
        
        if len(new_password) < 6:
            return jsonify({'success': False, 'error': 'Password must be at least 6 characters'}), 400
        
        # Find user by email
        user = User.find_by_email(email)
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        # Update password
        success = User.update_password(str(user['_id']), new_password)
        
        if success:
            return jsonify({'success': True, 'message': 'Password reset successful'}), 200
        else:
            return jsonify({'success': False, 'error': 'Failed to reset password'}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500