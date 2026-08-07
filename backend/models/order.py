from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import orders_collection, doc_to_dict

class Order:
    
    @staticmethod
    def create(user_id, items, total_amount, delivery_address, payment_method='cod'):
        try:
            uid = str(user_id)
            order_data = {
                'user_id': uid,
                'items': items,
                'total_amount': float(total_amount),
                'delivery_address': delivery_address,
                'payment_method': payment_method,
                'status': 'pending',
                'created_at': datetime.utcnow().isoformat(),
                'updated_at': datetime.utcnow().isoformat()
            }
            
            update_time, doc_ref = orders_collection.add(order_data)
            return doc_ref.id
        except Exception as e:
            print(f"Error creating order: {e}")
            return None

    @staticmethod
    def find_by_user(user_id):
        try:
            uid = str(user_id)
            docs = list(orders_collection.where('user_id', '==', uid).stream())
            results = [doc_to_dict(doc) for doc in docs]
            results.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            return results
        except Exception as e:
            print(f"Error finding orders by user: {e}")
            return []

    @staticmethod
    def find_by_id(order_id):
        try:
            if not order_id:
                return None
            doc = orders_collection.document(str(order_id)).get()
            return doc_to_dict(doc)
        except Exception as e:
            print(f"Error finding order by id: {e}")
            return None

    @staticmethod
    def update_status(order_id, status):
        try:
            if not order_id:
                return False
            orders_collection.document(str(order_id)).update({
                'status': status,
                'updated_at': datetime.utcnow().isoformat()
            })
            return True
        except Exception as e:
            print(f"Error updating order status: {e}")
            return False

    @staticmethod
    def find_all(filters=None):
        try:
            docs = list(orders_collection.stream())
            results = []
            for doc in docs:
                o = doc_to_dict(doc)
                if filters:
                    match = True
                    for k, v in filters.items():
                        if o.get(k) != v:
                            match = False
                            break
                    if match:
                        results.append(o)
                else:
                    results.append(o)
                    
            results.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            return results
        except Exception as e:
            print(f"Error finding all orders: {e}")
            return []