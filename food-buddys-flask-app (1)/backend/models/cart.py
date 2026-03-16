from datetime import datetime
from bson import ObjectId
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import carts_collection

class Cart:
    
    @staticmethod
    def get_or_create(user_id):
        """Get user's cart or create if doesn't exist"""
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            
            cart = carts_collection.find_one({'user_id': user_id})
            
            if not cart:
                cart_data = {
                    'user_id': user_id,
                    'items': [],
                    'created_at': datetime.utcnow(),
                    'updated_at': datetime.utcnow()
                }
                result = carts_collection.insert_one(cart_data)
                cart = carts_collection.find_one({'_id': result.inserted_id})
            
            return cart
        except Exception:
            return None
    
    @staticmethod
    def add_item(user_id, product_id, quantity=1):
        """Add item to cart"""
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            
            cart = Cart.get_or_create(user_id)
            items = cart.get('items', [])
            
            # Check if item exists
            existing_item = next((item for item in items if item['product_id'] == product_id), None)
            
            if existing_item:
                existing_item['quantity'] += quantity
            else:
                items.append({
                    'product_id': product_id,
                    'quantity': quantity,
                    'added_at': datetime.utcnow()
                })
            
            carts_collection.update_one(
                {'user_id': user_id},
                {'$set': {'items': items, 'updated_at': datetime.utcnow()}}
            )
            
            return True
        except Exception:
            return False
    
    @staticmethod
    def update_quantity(user_id, product_id, quantity):
        """Update item quantity"""
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            
            cart = Cart.get_or_create(user_id)
            items = cart.get('items', [])
            
            for item in items:
                if item['product_id'] == product_id:
                    if quantity <= 0:
                        items.remove(item)
                    else:
                        item['quantity'] = quantity
                    break
            
            carts_collection.update_one(
                {'user_id': user_id},
                {'$set': {'items': items, 'updated_at': datetime.utcnow()}}
            )
            
            return True
        except Exception:
            return False
    
    @staticmethod
    def remove_item(user_id, product_id):
        """Remove item from cart"""
        return Cart.update_quantity(user_id, product_id, 0)
    
    @staticmethod
    def clear(user_id):
        """Clear all items from cart"""
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            
            carts_collection.update_one(
                {'user_id': user_id},
                {'$set': {'items': [], 'updated_at': datetime.utcnow()}}
            )
            return True
        except Exception:
            return False
    
    @staticmethod
    def get_items_with_details(user_id):
        """Get cart items with product details"""
        from models.product import Product
        
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            
            cart = Cart.get_or_create(user_id)
            items = cart.get('items', [])
            
            detailed_items = []
            total = 0
            
            for item in items:
                product = Product.find_by_id(item['product_id'])
                if product:
                    item_total = product['price'] * item['quantity']
                    detailed_items.append({
                        'product_id': item['product_id'],
                        'name': product['name'],
                        'price': product['price'],
                        'quantity': item['quantity'],
                        'image_url': product.get('image_url'),
                        'subtotal': item_total
                    })
                    total += item_total
            
            return {'items': detailed_items, 'total': total}
        except Exception:
            return {'items': [], 'total': 0}