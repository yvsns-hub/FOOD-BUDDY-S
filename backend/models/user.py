from datetime import datetime
from bson import ObjectId
import bcrypt
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import users_collection


class User:
    
    @staticmethod
    def create(email, password, name, phone=None, role='user'):
        existing_user = users_collection.find_one({'email': email.lower()})
        if existing_user:
            raise Exception("User with this email already exists")
        
        if not email or not password or not name:
            raise Exception("Email, password, and name are required")
        
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        user_data = {
            'email': email.lower().strip(),
            'password': hashed_password,
            'name': name.strip(),
            'phone': phone,
            'role': role,
            'profile_image': None,
            'addresses': [],
            'is_active': True,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = users_collection.insert_one(user_data)
        return str(result.inserted_id)
    
    
    @staticmethod
    def find_by_email(email):
        return users_collection.find_one({'email': email.lower().strip()})
    
    @staticmethod
    def find_by_phone(phone):
        """Find user by phone number"""
        return users_collection.find_one({'phone': phone.strip()})
    
    @staticmethod
    def find_by_id(user_id):
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            return users_collection.find_one({'_id': user_id})
        except Exception:
            return None
    
    
    @staticmethod
    def verify_password(stored_password, provided_password):
        try:
            return bcrypt.checkpw(
                provided_password.encode('utf-8'),
                stored_password
            )
        except Exception:
            return False
    
    
    @staticmethod
    def update(user_id, update_data):
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            
            update_data['updated_at'] = datetime.utcnow()
            update_data.pop('password', None)
            update_data.pop('role', None)
            
            result = users_collection.update_one(
                {'_id': user_id},
                {'$set': update_data}
            )
            
            return result.modified_count > 0
        except Exception as e:
            print(f"Error updating user: {e}")
            return False
    
    @staticmethod
    def update_password(user_id, new_password):
        """Update user password"""
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            
            hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
            
            result = users_collection.update_one(
                {'_id': user_id},
                {'$set': {
                    'password': hashed_password,
                    'updated_at': datetime.utcnow()
                }}
            )
            
            return result.modified_count > 0
        except Exception as e:
            print(f"Error updating password: {e}")
            return False
    
    
    @staticmethod
    def is_admin(user_id):
        user = User.find_by_id(user_id)
        return user and user.get('role') == 'admin'
    
    @staticmethod
    def add_address(user_id, address_data):
        """Add delivery address to user's profile"""
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            
            result = users_collection.update_one(
                {'_id': user_id},
                {
                    '$push': {'addresses': address_data},
                    '$set': {'updated_at': datetime.utcnow()}
                }
            )
            return result.modified_count > 0
        except Exception as e:
            print(f"Error adding address: {e}")
            return False

    @staticmethod
    def remove_address(user_id, index):
        """Remove delivery address by index"""
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
            
            user = users_collection.find_one({'_id': user_id})
            if not user:
                return False
            
            addresses = user.get('addresses', [])
            if 0 <= index < len(addresses):
                addresses.pop(index)
                result = users_collection.update_one(
                    {'_id': user_id},
                    {
                        '$set': {
                            'addresses': addresses,
                            'updated_at': datetime.utcnow()
                        }
                    }
                )
                return result.modified_count > 0
            return False
        except Exception as e:
            print(f"Error removing address: {e}")
            return False