from datetime import datetime
from bson import ObjectId
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import products_collection


class Product:
    """Product model for menu items management"""
    
    @staticmethod
    def create(name, description, price, category, image_url=None, stock_quantity=100):
        """
        Create a new product
        
        Args:
            name: Product name
            description: Product description
            price: Product price
            category: Product category
            image_url: Image URL/path
            stock_quantity: Available stock
        
        Returns:
            str: Product ID if successful
        """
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
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = products_collection.insert_one(product_data)
        return str(result.inserted_id)
    
    
    @staticmethod
    def find_all(filters=None, skip=0, limit=100):
        """
        Get all products with optional filters
        
        Args:
            filters: Query filters (e.g., {'category': 'Pizza'})
            skip: Number of documents to skip (for pagination)
            limit: Maximum number of documents to return
        
        Returns:
            list: List of product documents
        """
        query = filters or {}
        products = products_collection.find(query).skip(skip).limit(limit).sort('created_at', -1)
        return list(products)
    
    
    @staticmethod
    def find_by_id(product_id):
        """
        Find product by ID
        
        Args:
            product_id: Product ObjectId or string
        
        Returns:
            dict: Product document or None
        """
        try:
            if isinstance(product_id, str):
                product_id = ObjectId(product_id)
            return products_collection.find_one({'_id': product_id})
        except Exception:
            return None
    
    
    @staticmethod
    def find_by_category(category, available_only=True):
        """
        Find products by category
        
        Args:
            category: Category name
            available_only: Only return available products
        
        Returns:
            list: List of products in category
        """
        query = {'category': category}
        if available_only:
            query['is_available'] = True
        
        return list(products_collection.find(query).sort('name', 1))
    
    
    @staticmethod
    def update(product_id, update_data):
        """
        Update product
        
        Args:
            product_id: Product ObjectId or string
            update_data: Dictionary of fields to update
        
        Returns:
            bool: True if successful
        """
        try:
            if isinstance(product_id, str):
                product_id = ObjectId(product_id)
            
            # Add updated_at timestamp
            update_data['updated_at'] = datetime.utcnow()
            
            result = products_collection.update_one(
                {'_id': product_id},
                {'$set': update_data}
            )
            
            return result.modified_count > 0
        except Exception as e:
            print(f"Error updating product: {e}")
            return False
    
    
    @staticmethod
    def delete(product_id, soft_delete=True):
        """
        Delete product (soft or hard delete)
        
        Args:
            product_id: Product ObjectId or string
            soft_delete: If True, just mark as unavailable; if False, actually delete
        
        Returns:
            bool: True if successful
        """
        try:
            if isinstance(product_id, str):
                product_id = ObjectId(product_id)
            
            if soft_delete:
                # Soft delete - just mark as unavailable
                result = products_collection.update_one(
                    {'_id': product_id},
                    {'$set': {
                        'is_available': False,
                        'updated_at': datetime.utcnow()
                    }}
                )
                return result.modified_count > 0
            else:
                # Hard delete - actually remove from database
                result = products_collection.delete_one({'_id': product_id})
                return result.deleted_count > 0
        except Exception:
            return False
    
    
    @staticmethod
    def search(query_text, category=None, available_only=True):
        """
        Search products by name or description
        
        Args:
            query_text: Search term
            category: Optional category filter
            available_only: Only search available products
        
        Returns:
            list: List of matching products
        """
        search_query = {
            '$or': [
                {'name': {'$regex': query_text, '$options': 'i'}},
                {'description': {'$regex': query_text, '$options': 'i'}}
            ]
        }
        
        if category:
            search_query['category'] = category
        
        if available_only:
            search_query['is_available'] = True
        
        return list(products_collection.find(search_query).sort('name', 1))
    
    
    @staticmethod
    def get_categories():
        """
        Get all unique categories
        
        Returns:
            list: List of category names
        """
        categories = products_collection.distinct('category')
        return sorted(categories)
    
    
    @staticmethod
    def update_stock(product_id, quantity_change):
        """
        Update product stock quantity
        
        Args:
            product_id: Product ObjectId or string
            quantity_change: Number to add/subtract (negative to decrease)
        
        Returns:
            bool: True if successful
        """
        try:
            if isinstance(product_id, str):
                product_id = ObjectId(product_id)
            
            result = products_collection.update_one(
                {'_id': product_id},
                {
                    '$inc': {'stock_quantity': quantity_change},
                    '$set': {'updated_at': datetime.utcnow()}
                }
            )
            
            return result.modified_count > 0
        except Exception:
            return False