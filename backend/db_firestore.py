import os
import json
import firebase_admin
from firebase_admin import credentials, firestore

def get_firestore_db():
    if not firebase_admin._apps:
        # Check if service account JSON string is provided in env (ideal for Render/Railway)
        firebase_json_env = os.getenv('FIREBASE_SERVICE_ACCOUNT_JSON')
        
        if firebase_json_env:
            cred_dict = json.loads(firebase_json_env)
            cred = credentials.Certificate(cred_dict)
        else:
            # Fallback to key file path
            key_path = os.getenv(
                'FIREBASE_KEY_PATH',
                os.path.join(os.path.dirname(__file__), 'firebase-key.json')
            )
            if not os.path.exists(key_path):
                raise FileNotFoundError(f"Firebase key file not found at: {key_path}")
            cred = credentials.Certificate(key_path)
            
        firebase_admin.initialize_app(cred)
        
    return firestore.client()

db = get_firestore_db()

# Collections
users_collection = db.collection('users')
products_collection = db.collection('products')
categories_collection = db.collection('categories')
orders_collection = db.collection('orders')
carts_collection = db.collection('carts')
