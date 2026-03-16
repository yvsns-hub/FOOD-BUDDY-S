from flask import Blueprint, request, jsonify
from bson import ObjectId
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.order import Order
from models.cart import Cart
from utils.auth import token_required, admin_required

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/', methods=['POST'])
@token_required
def create_order(user):
    """Create order from cart"""
    try:
        data = request.get_json()
        
        if not data or 'delivery_address' not in data:
            return jsonify({'success': False, 'error': 'delivery_address required'}), 400
        
        # Get cart items
        cart_data = Cart.get_items_with_details(str(user['_id']))
        
        # If cart is empty, try fallback_items from request body (UPI payment flow)
        if not cart_data['items']:
            fallback = data.get('fallback_items', [])
            if fallback:
                # Compute total from fallback items
                total = sum((item.get('price', 0) * item.get('quantity', 1)) for item in fallback) + 40
                cart_data = {'items': fallback, 'total': total}
        
        if not cart_data['items']:
            return jsonify({'success': False, 'error': 'Cart is empty'}), 400
        
        # Decrease stock for each item
        from models.product import Product
        for item in cart_data['items']:
            Product.update_stock(item['product_id'], -item['quantity'])
        
        # Create order
        order_id = Order.create(
            user_id=str(user['_id']),
            items=cart_data['items'],
            total_amount=cart_data['total'],
            delivery_address=data['delivery_address'],
            payment_method=data.get('payment_method', 'cod')
        )
        
        if order_id:
            # Clear cart
            Cart.clear(str(user['_id']))
            return jsonify({'success': True, 'order_id': order_id}), 201
        else:
            return jsonify({'success': False, 'error': 'Failed to create order'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@orders_bp.route('/', methods=['GET'])
@token_required
def get_my_orders(user):
    """Get user's orders"""
    try:
        orders = Order.find_by_user(str(user['_id']))
        
        for order in orders:
            order['_id'] = str(order['_id'])
            order['user_id'] = str(order['user_id'])
        
        return jsonify({'success': True, 'orders': orders}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@orders_bp.route('/<order_id>', methods=['GET'])
@token_required
def get_order(user, order_id):
    """Get single order"""
    try:
        order = Order.find_by_id(order_id)
        
        if not order:
            return jsonify({'success': False, 'error': 'Order not found'}), 404
        
        # Check if order belongs to user
        if str(order['user_id']) != str(user['_id']) and user.get('role') != 'admin':
            return jsonify({'success': False, 'error': 'Access denied'}), 403
        
        order['_id'] = str(order['_id'])
        order['user_id'] = str(order['user_id'])
        
        return jsonify({'success': True, 'order': order}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@orders_bp.route('/admin/all', methods=['GET'])
@admin_required
def get_all_orders(user):
    """Get all orders (admin)"""
    try:
        status = request.args.get('status')
        filters = {'status': status} if status else {}
        
        orders = Order.find_all(filters)
        
        for order in orders:
            order['_id'] = str(order['_id'])
            order['user_id'] = str(order['user_id'])
        
        return jsonify({'success': True, 'orders': orders, 'count': len(orders)}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@orders_bp.route('/admin/<order_id>/status', methods=['PATCH'])
@admin_required
def update_order_status(user, order_id):
    """Update order status (admin)"""
    try:
        data = request.get_json()
        
        if not data or 'status' not in data:
            return jsonify({'success': False, 'error': 'status required'}), 400
        
        success = Order.update_status(order_id, data['status'])
        
        if success:
            return jsonify({'success': True, 'message': 'Status updated'}), 200
        else:
            return jsonify({'success': False, 'error': 'Failed to update status'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500