from flask import Blueprint, request, jsonify
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.cart import Cart
from utils.auth import token_required

cart_bp = Blueprint('cart', __name__)

@cart_bp.route('/', methods=['GET'])
@token_required
def get_cart(user):
    """Get user's cart with product details"""
    try:
        cart_data = Cart.get_items_with_details(str(user['_id']))
        return jsonify({'success': True, 'cart': cart_data}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@cart_bp.route('/add', methods=['POST'])
@token_required
def add_to_cart(user):
    """Add item to cart"""
    try:
        data = request.get_json()
        
        if not data or 'product_id' not in data:
            return jsonify({'success': False, 'error': 'product_id required'}), 400
        
        quantity = data.get('quantity', 1)
        
        success = Cart.add_item(str(user['_id']), data['product_id'], quantity)
        
        if success:
            cart_data = Cart.get_items_with_details(str(user['_id']))
            return jsonify({'success': True, 'cart': cart_data}), 200
        else:
            return jsonify({'success': False, 'error': 'Failed to add item'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@cart_bp.route('/update', methods=['PUT'])
@token_required
def update_cart(user):
    """Update item quantity"""
    try:
        data = request.get_json()
        
        if not data or 'product_id' not in data or 'quantity' not in data:
            return jsonify({'success': False, 'error': 'product_id and quantity required'}), 400
        
        success = Cart.update_quantity(str(user['_id']), data['product_id'], data['quantity'])
        
        if success:
            cart_data = Cart.get_items_with_details(str(user['_id']))
            return jsonify({'success': True, 'cart': cart_data}), 200
        else:
            return jsonify({'success': False, 'error': 'Failed to update'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@cart_bp.route('/remove', methods=['DELETE'])
@token_required
def remove_from_cart(user):
    """Remove item from cart"""
    try:
        product_id = request.args.get('product_id')
        
        if not product_id:
            return jsonify({'success': False, 'error': 'product_id required'}), 400
        
        success = Cart.remove_item(str(user['_id']), product_id)
        
        if success:
            cart_data = Cart.get_items_with_details(str(user['_id']))
            return jsonify({'success': True, 'cart': cart_data}), 200
        else:
            return jsonify({'success': False, 'error': 'Failed to remove item'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@cart_bp.route('/clear', methods=['DELETE'])
@token_required
def clear_cart(user):
    """Clear entire cart"""
    try:
        success = Cart.clear(str(user['_id']))
        
        if success:
            return jsonify({'success': True, 'message': 'Cart cleared'}), 200
        else:
            return jsonify({'success': False, 'error': 'Failed to clear cart'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500