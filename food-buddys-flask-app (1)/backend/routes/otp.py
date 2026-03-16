from flask import Blueprint, request, jsonify
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.otp import generate_otp, store_otp, verify_otp, send_otp_sms, send_otp_email
from models.user import User

otp_bp = Blueprint('otp', __name__)

@otp_bp.route('/send', methods=['POST'])
def send_otp():
    """Send OTP to phone or email"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        phone = data.get('phone')
        email = data.get('email')
        
        if not phone and not email:
            return jsonify({'success': False, 'error': 'Phone or email required'}), 400
        
        # Generate OTP
        otp = generate_otp(6)
        
        # Store OTP
        identifier = phone if phone else email
        store_otp(identifier, otp, expiry_minutes=5)
        
        # Send OTP
        if phone:
            send_otp_sms(phone, otp)
            return jsonify({
                'success': True, 
                'message': f'OTP sent to {phone}',
                'identifier': identifier
            }), 200
        else:
            send_otp_email(email, otp)
            return jsonify({
                'success': True, 
                'message': f'OTP sent to {email}',
                'identifier': identifier
            }), 200
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@otp_bp.route('/verify', methods=['POST'])
def verify_otp_route():
    """Verify OTP"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        identifier = data.get('identifier')
        otp = data.get('otp')
        
        if not identifier or not otp:
            return jsonify({'success': False, 'error': 'Identifier and OTP required'}), 400
        
        # Verify OTP
        is_valid, message = verify_otp(identifier, otp)
        
        if is_valid:
            return jsonify({'success': True, 'message': message}), 200
        else:
            return jsonify({'success': False, 'error': message}), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@otp_bp.route('/resend', methods=['POST'])
def resend_otp():
    """Resend OTP"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        identifier = data.get('identifier')
        
        if not identifier:
            return jsonify({'success': False, 'error': 'Identifier required'}), 400
        
        # Generate new OTP
        otp = generate_otp(6)
        
        # Store OTP
        store_otp(identifier, otp, expiry_minutes=5)
        
        # Send OTP
        if '@' in identifier:
            send_otp_email(identifier, otp)
        else:
            send_otp_sms(identifier, otp)
        
        return jsonify({
            'success': True, 
            'message': f'OTP resent to {identifier}'
        }), 200
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500