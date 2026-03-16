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

@products_bp.route('/search', methods=['GET'])
def search_products():
    try:
        q = request.args.get('q', '')
        products = Product.find_all()
        results = [p for p in products if q.lower() in p.get('name','').lower() or q.lower() in p.get('description','').lower()]
        for p in results:
            p['_id'] = str(p['_id'])
        return jsonify({'success': True, 'products': results}), 200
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
def create_product(user):
    try:
        data = request.get_json()
        if not data or not all(k in data for k in ['name', 'price', 'category']):
            return jsonify({'success': False, 'error': 'Missing required fields: name, price, category'}), 400
        product_id = Product.create(
            name=data['name'],
            description=data.get('description', ''),
            price=float(data['price']),
            category=data['category'],
            image_url=data.get('image_url', '/static/images/default.png'),
            stock_quantity=int(data.get('stock_quantity', 100))
        )
        return jsonify({'success': True, 'product_id': product_id}), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@products_bp.route('/admin/update/<product_id>', methods=['PUT'])
@admin_required
def update_product(user, product_id):
    try:
        if not Product.find_by_id(product_id):
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        data = request.get_json()
        Product.update(product_id, data)
        return jsonify({'success': True, 'message': 'Product updated'}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@products_bp.route('/admin/delete/<product_id>', methods=['DELETE'])
@admin_required
def delete_product(user, product_id):
    try:
        if not Product.find_by_id(product_id):
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        Product.delete(product_id)
        return jsonify({'success': True, 'message': 'Product deleted'}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@products_bp.route('/admin/update_stock/<product_id>', methods=['PATCH'])
@admin_required
def update_stock(user, product_id):
    try:
        data = request.get_json()
        Product.update_stock(product_id, data.get('change', 0))
        return jsonify({'success': True}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
