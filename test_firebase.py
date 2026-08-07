import os
import sys

# Force UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

import firebase_admin
from firebase_admin import credentials, firestore

# Path to Firebase Admin SDK Key
key_path = os.path.join(os.path.dirname(__file__), 'backend', 'firebase-key.json')

print(f"Loading key from: {key_path}")

try:
    cred = credentials.Certificate(key_path)
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    
    print("SUCCESS: Firebase initialized successfully!")
    
    # Test writing to Firestore
    doc_ref = db.collection('test_connection').document('status')
    doc_ref.set({
        'message': "Hello from Food Buddy's Backend!",
        'project': 'food-buddy-s',
        'status': 'Connected'
    })
    print("SUCCESS: Document successfully written to Firestore 'test_connection/status'!")
    
    # Read back document
    doc = doc_ref.get()
    if doc.exists:
        print(f"READ RESULT: {doc.to_dict()}")
    else:
        print("ERROR: Document not found")

except Exception as e:
    print(f"Firebase Error: {e}")
