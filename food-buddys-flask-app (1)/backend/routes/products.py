from flask import Blueprint, request, jsonify
from bson import ObjectId
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.product import Product
from utils.auth import admin_required

products_bp = Blueprint('products', __name__)

@products_bp.route('/', methods=['GET'])
def get_all_products():
    try:
        filters = {}
        if request.args.get('category'):
            filters['category'] = request.args.get('category')
        if request.args.get('available', 'true') == 'true':
            filters['is_available'] = True
        
        products = Product.find_all(filters=filters)
        for p in products:
            p['_id'] = str(p['_id'])
        
        return jsonify({'success': True, 'products': products}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@products_bp.route('/<product_id>', methods=['GET'])
def get_product(product_id):
    try:
        product = Product.find_by_id(product_id)
        if not product:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        product['_id'] = str(product['_id'])
        return jsonify({'success': True, 'product': product}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@products_bp.route('/admin/create', methods=['POST'])
@admin_required
def create_product():  # FIXED: Removed 'user' parameter
    try:
        # Access user from request.current_user (set by decorator)
        user = request.current_user
        
        data = request.get_json()
        if not all(k in data for k in ['name', 'price', 'category']):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        product_id = Product.create(
            name=data['name'],
            description=data.get('description', ''),
            price=data['price'],
            category=data['category'],
            image_url=data.get('image_url'),
            stock_quantity=data.get('stock_quantity', 100)
        )
        return jsonify({'success': True, 'product_id': product_id}), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@products_bp.route('/admin/update/<product_id>', methods=['PUT'])
@admin_required
def update_product(product_id):  # FIXED: Removed 'user' parameter
    try:
        # Access user from request.current_user (set by decorator)
        user = request.current_user
        
        if not Product.find_by_id(product_id):
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        Product.update(product_id, request.get_json())
        return jsonify({'success': True}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@products_bp.route('/admin/delete/<product_id>', methods=['DELETE'])
@admin_required
def delete_product(product_id):  # FIXED: Removed 'user' parameter
    try:
        # Access user from request.current_user (set by decorator)
        user = request.current_user
        
        if not Product.find_by_id(product_id):
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        Product.delete(product_id)
        return jsonify({'success': True}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500