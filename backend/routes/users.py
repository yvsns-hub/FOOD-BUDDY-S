from flask import Blueprint, request, jsonify
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.user import User
from models.order import Order
from utils.auth import token_required

users_bp = Blueprint('users', __name__)

@users_bp.route('/profile', methods=['GET'])
@token_required
def get_profile(user):
    user['_id'] = str(user['_id'])
    user.pop('password', None)
    return jsonify({'success': True, 'user': user}), 200

@users_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile(user):
    data = request.get_json()
    
    # Remove fields that shouldn't be updated directly
    data.pop('password', None)
    data.pop('role', None)
    data.pop('_id', None)
    
    success = User.update(str(user['_id']), data)
    
    if success:
        updated_user = User.find_by_id(str(user['_id']))
        updated_user['_id'] = str(updated_user['_id'])
        updated_user.pop('password', None)
        return jsonify({'success': True, 'user': updated_user}), 200
    else:
        return jsonify({'success': False, 'error': 'Update failed'}), 500

@users_bp.route('/password', methods=['PUT'])
@token_required
def change_password(user):
    data = request.get_json()
    
    if not data or 'old_password' not in data or 'new_password' not in data:
        return jsonify({'success': False, 'error': 'old_password and new_password required'}), 400
    
    # Verify old password
    if not User.verify_password(user['password'], data['old_password']):
        return jsonify({'success': False, 'error': 'Invalid old password'}), 401
    
    # Update password
    success = User.update_password(str(user['_id']), data['new_password'])
    
    if success:
        return jsonify({'success': True, 'message': 'Password updated'}), 200
    else:
        return jsonify({'success': False, 'error': 'Failed to update password'}), 500

@users_bp.route('/addresses', methods=['POST'])
@token_required
def add_address(user):
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'error': 'Address data required'}), 400
    
    success = User.add_address(str(user['_id']), data)
    
    if success:
        updated_user = User.find_by_id(str(user['_id']))
        return jsonify({'success': True, 'addresses': updated_user.get('addresses', [])}), 200
    else:
        return jsonify({'success': False, 'error': 'Failed to add address'}), 500

@users_bp.route('/addresses/<int:index>', methods=['DELETE'])
@token_required
def delete_address(user, index):
    success = User.remove_address(str(user['_id']), index)
    
    if success:
        updated_user = User.find_by_id(str(user['_id']))
        return jsonify({'success': True, 'addresses': updated_user.get('addresses', [])}), 200
    else:
        return jsonify({'success': False, 'error': 'Failed to delete address'}), 500

@users_bp.route('/orders', methods=['GET'])
@token_required
def get_user_orders(user):
    orders = Order.find_by_user(str(user['_id']))
    
    for order in orders:
        order['_id'] = str(order['_id'])
        order['user_id'] = str(order['user_id'])
    
    return jsonify({'success': True, 'orders': orders}), 200