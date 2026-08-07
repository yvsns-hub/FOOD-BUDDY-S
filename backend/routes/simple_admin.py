"""
Simple Admin Orders API - No Complex Auth
Just checks if user is admin from token
"""

from flask import Blueprint, request, jsonify
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.user import User
from models.order import Order
from models.product import Product

simple_admin_bp = Blueprint('simple_admin', __name__)

def get_token_from_request():
    auth_header = request.headers.get('Authorization')
    if auth_header and auth_header.startswith('Bearer '):
        return auth_header.split(' ')[1]
    return None

def verify_admin_token(token):
    try:
        import jwt
        from config import Config
        
        payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
        user_id = payload.get('user_id')
        
        user = User.find_by_id(user_id)
        if user and user.get('role') == 'admin':
            return True, user
        return False, None
        
    except Exception as e:
        print(f"Token verification error: {e}")
        return False, None


@simple_admin_bp.route('/simple-admin/orders', methods=['GET'])
def get_admin_orders():
    try:
        token = get_token_from_request()
        if not token:
            return jsonify({'success': False, 'error': 'No token provided'}), 401
        
        is_admin, user = verify_admin_token(token)
        if not is_admin:
            return jsonify({'success': False, 'error': 'Unauthorized - Admin access required'}), 403
        
        orders = Order.find_all()
        total_orders = len(orders)
        total_revenue = sum(order.get('total_amount', 0) for order in orders)
        
        return jsonify({
            'success': True,
            'orders': orders,
            'count': total_orders,
            'total_revenue': total_revenue,
            'message': f'Successfully fetched {total_orders} orders'
        }), 200
        
    except Exception as e:
        print(f"Error in simple admin orders: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@simple_admin_bp.route('/simple-admin/stats', methods=['GET'])
def get_admin_stats():
    try:
        token = get_token_from_request()
        if not token:
            return jsonify({'success': False, 'error': 'No token'}), 401
        
        is_admin, user = verify_admin_token(token)
        if not is_admin:
            return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        
        products = Product.find_all()
        orders = Order.find_all()
        
        stats = {
            'total_products': len(products),
            'total_orders': len(orders),
            'total_revenue': sum(order.get('total_amount', 0) for order in orders),
            'low_stock': len([p for p in products if p.get('stock_quantity', 0) < 10]),
            'pending_orders': len([o for o in orders if o.get('status') == 'pending']),
            'completed_orders': len([o for o in orders if o.get('status') in ['completed', 'delivered']])
        }
        
        return jsonify({
            'success': True,
            'stats': stats
        }), 200
        
    except Exception as e:
        print(f"Error in simple admin stats: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@simple_admin_bp.route('/simple-admin/test', methods=['GET'])
def test_admin():
    return jsonify({
        'success': True,
        'message': 'Simple Admin API is working with Firestore!',
        'endpoint': '/api/simple-admin/orders'
    }), 200