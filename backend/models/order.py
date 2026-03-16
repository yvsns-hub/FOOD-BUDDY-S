from datetime import datetime
from bson import ObjectId
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import orders_collection

class Order:
    
    @staticmethod
    def create(user_id, items, total_amount, delivery_address, payment_method='cod'):
        """Create new order"""
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            
            order_data = {
                'user_id': user_id,
                'items': items,
                'total_amount': float(total_amount),
                'delivery_address': delivery_address,
                'payment_method': payment_method,
                'status': 'pending',
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            }
            
            result = orders_collection.insert_one(order_data)
            return str(result.inserted_id)
        except Exception as e:
            print(f"Error creating order: {e}")
            return None
    
    @staticmethod
    def find_by_user(user_id):
        """Get all orders for a user"""
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            
            orders = orders_collection.find({'user_id': user_id}).sort('created_at', -1)
            return list(orders)
        except Exception:
            return []
    
    @staticmethod
    def find_by_id(order_id):
        """Find order by ID"""
        try:
            if isinstance(order_id, str):
                order_id = ObjectId(order_id)
            return orders_collection.find_one({'_id': order_id})
        except Exception:
            return None
    
    @staticmethod
    def update_status(order_id, status):
        """Update order status"""
        try:
            if isinstance(order_id, str):
                order_id = ObjectId(order_id)
            
            result = orders_collection.update_one(
                {'_id': order_id},
                {'$set': {'status': status, 'updated_at': datetime.utcnow()}}
            )
            return result.modified_count > 0
        except Exception:
            return False
    
    @staticmethod
    def find_all(filters=None):
        """Get all orders (admin)"""
        try:
            query = filters or {}
            orders = orders_collection.find(query).sort('created_at', -1)
            return list(orders)
        except Exception:
            return []