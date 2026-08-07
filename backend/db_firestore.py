import os
import json
import base64
import firebase_admin
from firebase_admin import credentials, firestore

def get_firestore_db():
    if not firebase_admin._apps:
        # Check if service account JSON string is provided in env (ideal for Render/Railway/Production)
        firebase_json_env = (
            os.getenv('FIREBASE_SERVICE_ACCOUNT_JSON') or
            os.getenv('FIREBASE_CREDENTIALS_JSON') or
            os.getenv('FIREBASE_CREDENTIALS') or
            os.getenv('FIREBASE_KEY_JSON') or
            os.getenv('FIREBASE_JSON')
        )
        
        if firebase_json_env:
            try:
                cred_dict = json.loads(firebase_json_env)
                cred = credentials.Certificate(cred_dict)
            except Exception as e:
                raise ValueError(f"Failed to parse Firebase JSON from environment variable: {e}")
        else:
            # Check for base64 encoded credentials in env
            firebase_b64 = os.getenv('FIREBASE_CREDENTIALS_BASE64') or os.getenv('FIREBASE_KEY_BASE64')
            if firebase_b64:
                try:
                    json_str = base64.b64decode(firebase_b64).decode('utf-8')
                    cred_dict = json.loads(json_str)
                    cred = credentials.Certificate(cred_dict)
                except Exception as e:
                    raise ValueError(f"Failed to parse base64 Firebase credentials: {e}")
            else:
                # Fallback to key file path
                key_path = os.getenv('FIREBASE_KEY_PATH')
                candidates = []
                
                if key_path:
                    candidates.append(key_path)
                    candidates.append(os.path.join(os.path.dirname(__file__), key_path))
                    candidates.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), key_path))
                
                # Standard default locations
                candidates.append(os.path.join(os.path.dirname(__file__), 'firebase-key.json'))
                candidates.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'firebase-key.json'))
                candidates.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'backend', 'firebase-key.json'))

                found_path = None
                for candidate in candidates:
                    if candidate and os.path.exists(candidate):
                        found_path = candidate
                        break

                if found_path:
                    cred = credentials.Certificate(found_path)
                elif os.getenv('GOOGLE_APPLICATION_CREDENTIALS') and os.path.exists(os.getenv('GOOGLE_APPLICATION_CREDENTIALS')):
                    cred = credentials.ApplicationDefault()
                else:
                    target_path = key_path or os.path.join(os.path.dirname(__file__), 'firebase-key.json')
                    raise FileNotFoundError(
                        f"Firebase key file not found at: {target_path}\n"
                        "To fix this on Render / Cloud Deployment:\n"
                        "1. Go to your Render Dashboard -> Environment Settings.\n"
                        "2. Add environment variable 'FIREBASE_SERVICE_ACCOUNT_JSON' with your Firebase Service Account JSON string as the value.\n"
                        "Alternatively, set 'FIREBASE_KEY_PATH' to a valid secret file path."
                    )
            
        firebase_admin.initialize_app(cred)
        
    return firestore.client()

db = get_firestore_db()

# Collections
users_collection = db.collection('users')
products_collection = db.collection('products')
categories_collection = db.collection('categories')
orders_collection = db.collection('orders')
carts_collection = db.collection('carts')
