from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import products_collection, doc_to_dict

class Product:
    """Product model for menu items management backed by Firebase Firestore"""
    
    @staticmethod
    def create(name, description, price, category, image_url=None, stock_quantity=100):
        if not name or not price or not category:
            raise Exception("Name, price, and category are required")
        
        product_data = {
            'name': name.strip(),
            'description': description.strip() if description else '',
            'price': float(price),
            'category': category.strip(),
            'image_url': image_url,
            'is_available': True,
            'stock_quantity': int(stock_quantity),
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat()
        }
        
        update_time, doc_ref = products_collection.add(product_data)
        return doc_ref.id

    @staticmethod
    def find_all(filters=None, skip=0, limit=100):
        query = products_collection
        if filters:
            for key, val in filters.items():
                query = query.where(key, '==', val)
        
        docs = list(query.stream())
        results = [doc_to_dict(doc) for doc in docs]
        
        # Sort by created_at desc
        results.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        return results[skip:skip+limit]

    @staticmethod
    def find_by_id(product_id):
        try:
            if not product_id:
                return None
            doc = products_collection.document(str(product_id)).get()
            return doc_to_dict(doc)
        except Exception as e:
            print(f"Error finding product by id: {e}")
            return None

    @staticmethod
    def find_by_category(category, available_only=True):
        query = products_collection.where('category', '==', category)
        if available_only:
            query = query.where('is_available', '==', True)
        
        docs = list(query.stream())
        results = [doc_to_dict(doc) for doc in docs]
        results.sort(key=lambda x: x.get('name', ''))
        return results

    @staticmethod
    def update(product_id, update_data):
        try:
            if not product_id:
                return False
            pid = str(product_id)
            update_data['updated_at'] = datetime.utcnow().isoformat()
            update_data.pop('_id', None)
            update_data.pop('id', None)
            
            products_collection.document(pid).update(update_data)
            return True
        except Exception as e:
            print(f"Error updating product: {e}")
            return False

    @staticmethod
    def delete(product_id, soft_delete=True):
        try:
            if not product_id:
                return False
            pid = str(product_id)
            if soft_delete:
                products_collection.document(pid).update({
                    'is_available': False,
                    'updated_at': datetime.utcnow().isoformat()
                })
            else:
                products_collection.document(pid).delete()
            return True
        except Exception as e:
            print(f"Error deleting product: {e}")
            return False

    @staticmethod
    def search(query_text, category=None, available_only=True):
        all_docs = list(products_collection.stream())
        results = []
        q = query_text.lower().strip() if query_text else ''
        
        for doc in all_docs:
            p = doc_to_dict(doc)
            if available_only and not p.get('is_available', True):
                continue
            if category and p.get('category') != category:
                continue
            
            if not q or (q in p.get('name', '').lower() or q in p.get('description', '').lower()):
                results.append(p)
                
        results.sort(key=lambda x: x.get('name', ''))
        return results

    @staticmethod
    def get_categories():
        all_docs = list(products_collection.stream())
        categories = set()
        for doc in all_docs:
            cat = doc.to_dict().get('category')
            if cat:
                categories.add(cat)
        return sorted(list(categories))

    @staticmethod
    def update_stock(product_id, quantity_change):
        try:
            if not product_id:
                return False
            pid = str(product_id)
            doc_ref = products_collection.document(pid)
            doc = doc_ref.get()
            if not doc.exists:
                return False
            
            current_stock = doc.to_dict().get('stock_quantity', 0)
            new_stock = current_stock + int(quantity_change)
            doc_ref.update({
                'stock_quantity': new_stock,
                'updated_at': datetime.utcnow().isoformat()
            })
            return True
        except Exception as e:
            print(f"Error updating stock: {e}")
            return False