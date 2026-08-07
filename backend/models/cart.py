from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import carts_collection, doc_to_dict

class Cart:
    
    @staticmethod
    def get_or_create(user_id):
        try:
            uid = str(user_id)
            docs = list(carts_collection.where('user_id', '==', uid).limit(1).stream())
            
            if docs:
                return doc_to_dict(docs[0])
            
            cart_data = {
                'user_id': uid,
                'items': [],
                'created_at': datetime.utcnow().isoformat(),
                'updated_at': datetime.utcnow().isoformat()
            }
            update_time, doc_ref = carts_collection.add(cart_data)
            return doc_to_dict(doc_ref.get())
        except Exception as e:
            print(f"Error getting/creating cart: {e}")
            return None

    @staticmethod
    def add_item(user_id, product_id, quantity=1):
        try:
            uid = str(user_id)
            pid = str(product_id)
            cart = Cart.get_or_create(uid)
            if not cart:
                return False
            
            cid = cart['id']
            items = cart.get('items', [])
            
            existing_item = next((item for item in items if item['product_id'] == pid), None)
            if existing_item:
                existing_item['quantity'] += int(quantity)
            else:
                items.append({
                    'product_id': pid,
                    'quantity': int(quantity),
                    'added_at': datetime.utcnow().isoformat()
                })
            
            carts_collection.document(cid).update({
                'items': items,
                'updated_at': datetime.utcnow().isoformat()
            })
            return True
        except Exception as e:
            print(f"Error adding to cart: {e}")
            return False

    @staticmethod
    def update_quantity(user_id, product_id, quantity):
        try:
            uid = str(user_id)
            pid = str(product_id)
            qty = int(quantity)
            
            cart = Cart.get_or_create(uid)
            if not cart:
                return False
            
            cid = cart['id']
            items = cart.get('items', [])
            
            new_items = []
            for item in items:
                if item['product_id'] == pid:
                    if qty > 0:
                        item['quantity'] = qty
                        new_items.append(item)
                else:
                    new_items.append(item)
            
            carts_collection.document(cid).update({
                'items': new_items,
                'updated_at': datetime.utcnow().isoformat()
            })
            return True
        except Exception as e:
            print(f"Error updating cart quantity: {e}")
            return False

    @staticmethod
    def remove_item(user_id, product_id):
        return Cart.update_quantity(user_id, product_id, 0)

    @staticmethod
    def clear(user_id):
        try:
            uid = str(user_id)
            cart = Cart.get_or_create(uid)
            if cart:
                carts_collection.document(cart['id']).update({
                    'items': [],
                    'updated_at': datetime.utcnow().isoformat()
                })
            return True
        except Exception as e:
            print(f"Error clearing cart: {e}")
            return False

    @staticmethod
    def get_items_with_details(user_id):
        from models.product import Product
        try:
            uid = str(user_id)
            cart = Cart.get_or_create(uid)
            if not cart:
                return {'items': [], 'total': 0}
            
            items = cart.get('items', [])
            detailed_items = []
            total = 0
            
            for item in items:
                product = Product.find_by_id(item['product_id'])
                if product:
                    subtotal = product['price'] * item['quantity']
                    detailed_items.append({
                        'product_id': item['product_id'],
                        'name': product['name'],
                        'price': product['price'],
                        'quantity': item['quantity'],
                        'image_url': product.get('image_url'),
                        'subtotal': subtotal
                    })
                    total += subtotal
            
            return {'items': detailed_items, 'total': round(total, 2)}
        except Exception as e:
            print(f"Error getting cart items with details: {e}")
            return {'items': [], 'total': 0}