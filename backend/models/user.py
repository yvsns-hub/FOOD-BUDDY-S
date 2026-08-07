from datetime import datetime
import bcrypt
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import users_collection, doc_to_dict

class User:
    
    @staticmethod
    def create(email, password, name, phone=None, role='user'):
        email_clean = email.lower().strip()
        existing = User.find_by_email(email_clean)
        if existing:
            raise Exception("User with this email already exists")
        
        if not email or not password or not name:
            raise Exception("Email, password, and name are required")
        
        hashed_bytes = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        hashed_password = hashed_bytes.decode('utf-8')
        
        user_data = {
            'email': email_clean,
            'password': hashed_password,
            'name': name.strip(),
            'phone': phone.strip() if phone else None,
            'role': role,
            'profile_image': None,
            'addresses': [],
            'is_active': True,
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat()
        }
        
        update_time, doc_ref = users_collection.add(user_data)
        return doc_ref.id

    @staticmethod
    def find_by_email(email):
        if not email:
            return None
        email_clean = email.lower().strip()
        docs = list(users_collection.where('email', '==', email_clean).limit(1).stream())
        if docs:
            return doc_to_dict(docs[0])
        return None

    @staticmethod
    def find_by_phone(phone):
        if not phone:
            return None
        phone_clean = phone.strip()
        docs = list(users_collection.where('phone', '==', phone_clean).limit(1).stream())
        if docs:
            return doc_to_dict(docs[0])
        return None

    @staticmethod
    def find_by_id(user_id):
        try:
            if not user_id:
                return None
            user_id = str(user_id)
            doc = users_collection.document(user_id).get()
            return doc_to_dict(doc)
        except Exception as e:
            print(f"Error finding user by id: {e}")
            return None

    @staticmethod
    def verify_password(stored_password, provided_password):
        try:
            if isinstance(stored_password, str):
                stored_password = stored_password.encode('utf-8')
            return bcrypt.checkpw(
                provided_password.encode('utf-8'),
                stored_password
            )
        except Exception as e:
            print(f"Password verification error: {e}")
            return False

    @staticmethod
    def update(user_id, update_data):
        try:
            if not user_id:
                return False
            user_id = str(user_id)
            
            update_data['updated_at'] = datetime.utcnow().isoformat()
            update_data.pop('password', None)
            update_data.pop('role', None)
            update_data.pop('_id', None)
            update_data.pop('id', None)
            
            users_collection.document(user_id).update(update_data)
            return True
        except Exception as e:
            print(f"Error updating user: {e}")
            return False

    @staticmethod
    def update_password(user_id, new_password):
        try:
            if not user_id:
                return False
            user_id = str(user_id)
            
            hashed_bytes = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
            hashed_password = hashed_bytes.decode('utf-8')
            
            users_collection.document(user_id).update({
                'password': hashed_password,
                'updated_at': datetime.utcnow().isoformat()
            })
            return True
        except Exception as e:
            print(f"Error updating password: {e}")
            return False

    @staticmethod
    def is_admin(user_id):
        user = User.find_by_id(user_id)
        return user is not None and user.get('role') == 'admin'

    @staticmethod
    def add_address(user_id, address_data):
        try:
            user = User.find_by_id(user_id)
            if not user:
                return False
            
            addresses = user.get('addresses', [])
            addresses.append(address_data)
            
            users_collection.document(str(user_id)).update({
                'addresses': addresses,
                'updated_at': datetime.utcnow().isoformat()
            })
            return True
        except Exception as e:
            print(f"Error adding address: {e}")
            return False

    @staticmethod
    def remove_address(user_id, index):
        try:
            user = User.find_by_id(user_id)
            if not user:
                return False
            
            addresses = user.get('addresses', [])
            if 0 <= index < len(addresses):
                addresses.pop(index)
                users_collection.document(str(user_id)).update({
                    'addresses': addresses,
                    'updated_at': datetime.utcnow().isoformat()
                })
                return True
            return False
        except Exception as e:
            print(f"Error removing address: {e}")
            return False