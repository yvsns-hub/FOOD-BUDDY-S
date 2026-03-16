"""
Simple Admin Orders API - No Complex Auth
Just checks if user is admin from token
"""

from flask import Blueprint, request, jsonify
from bson import ObjectId
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import db

simple_admin_bp = Blueprint('simple_admin', __name__)

def get_token_from_request():
    """Extract token from Authorization header"""
    auth_header = request.headers.get('Authorization')
    if auth_header and auth_header.startswith('Bearer '):
        return auth_header.split(' ')[1]
    return None

def verify_admin_token(token):
    """Simple token verification - just check if user exists and is admin"""
    try:
        import jwt
        from config import Config
        
        # Decode token
        payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
        user_id = payload.get('user_id')
        
        # Get user from database
        users_collection = db['users']
        user = users_collection.find_one({'_id': ObjectId(user_id)})
        
        if user and user.get('role') == 'admin':
            return True, user
        return False, None
        
    except Exception as e:
        print(f"Token verification error: {e}")
        return False, None


@simple_admin_bp.route('/simple-admin/orders', methods=['GET'])
def get_admin_orders():
    """
    Simple endpoint to get all orders - admin only
    No complex authentication, just token check
    """
    try:
        # Get token
        token = get_token_from_request()
        
        if not token:
            return jsonify({
                'success': False,
                'error': 'No token provided',
                'help': 'Make sure you are logged in as admin'
            }), 401
        
        # Verify admin
        is_admin, user = verify_admin_token(token)
        
        if not is_admin:
            return jsonify({
                'success': False,
                'error': 'Unauthorized - Admin access required',
                'help': 'Please login with admin account'
            }), 403
        
        # Get all orders from database
        orders_collection = db['orders']
        orders = list(orders_collection.find({}))
        
        # Convert ObjectId to string
        for order in orders:
            order['_id'] = str(order['_id'])
            if 'user_id' in order:
                order['user_id'] = str(order['user_id'])
        
        # Calculate stats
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
        return jsonify({
            'success': False,
            'error': str(e),
            'help': 'Check server logs for details'
        }), 500


@simple_admin_bp.route('/simple-admin/stats', methods=['GET'])
def get_admin_stats():
    """
    Get dashboard statistics
    Products, Orders, Revenue, Low Stock
    """
    try:
        # Get token
        token = get_token_from_request()
        
        if not token:
            return jsonify({'success': False, 'error': 'No token'}), 401
        
        # Verify admin
        is_admin, user = verify_admin_token(token)
        
        if not is_admin:
            return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        
        # Get collections
        products_collection = db['products']
        orders_collection = db['orders']
        
        # Get all data
        products = list(products_collection.find({}))
        orders = list(orders_collection.find({}))
        
        # Calculate stats
        stats = {
            'total_products': len(products),
            'total_orders': len(orders),
            'total_revenue': sum(order.get('total_amount', 0) for order in orders),
            'low_stock': len([p for p in products if p.get('stock_quantity', 0) < 10]),
            'pending_orders': len([o for o in orders if o.get('status') == 'pending']),
            'completed_orders': len([o for o in orders if o.get('status') == 'completed'])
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
    """Test endpoint to check if admin API is working"""
    return jsonify({
        'success': True,
        'message': 'Simple Admin API is working!',
        'endpoint': '/api/simple-admin/orders',
        'instructions': 'Use this endpoint in dashboard instead'
    }), 200