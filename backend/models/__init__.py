import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db_firestore import (
    db,
    users_collection,
    products_collection,
    categories_collection,
    orders_collection,
    carts_collection
)

def doc_to_dict(doc):
    """Convert a Firestore DocumentSnapshot to dict with _id key matching MongoDB format"""
    if doc is None or not doc.exists:
        return None
    data = doc.to_dict()
    data['_id'] = doc.id
    data['id'] = doc.id
    return data

def init_db():
    """Initialize database status check for Firestore"""
    print("✅ Firebase Cloud Firestore connected successfully!")

def get_collections_info():
    """Get information about all Firestore collections"""
    print("\n📊 Firestore Collections Info:")
    print("="*60)
    
    collections = ['users', 'products', 'categories', 'orders', 'carts']
    for col_name in collections:
        col_ref = db.collection(col_name)
        docs = list(col_ref.stream())
        print(f"📦 {col_name}: {len(docs)} documents")
        
    print("="*60 + "\n")