from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config

# Initialize MongoDB client
try:
    client = MongoClient(Config.MONGODB_URI, serverSelectionTimeoutMS=5000)
    client.server_info()
    print("✅ MongoDB connected successfully!")
except Exception as e:
    print(f"❌ MongoDB connection failed: {e}")
    sys.exit(1)

# Get database
db = client[Config.MONGODB_DB]

# Collections
users_collection = db['users']
products_collection = db['products']
categories_collection = db['categories']
orders_collection = db['orders']
carts_collection = db['carts']


def init_db():
    """Initialize database with indexes"""
    
    print("\n🔧 Initializing database indexes...")
    
    try:
        # User indexes
        users_collection.create_index('email', unique=True)
        users_collection.create_index('role')
        users_collection.create_index('is_active')
        print("✅ User indexes created")
        
        # Product indexes
        products_collection.create_index('name')
        products_collection.create_index('category')
        products_collection.create_index('is_available')
        products_collection.create_index([('name', 'text'), ('description', 'text')])
        print("✅ Product indexes created")
        
        # Category indexes
        categories_collection.create_index('name', unique=True)
        print("✅ Category indexes created")
        
        # Order indexes
        orders_collection.create_index('user_id')
        orders_collection.create_index('status')
        orders_collection.create_index([('created_at', DESCENDING)])
        print("✅ Order indexes created")
        
        # Cart indexes
        carts_collection.create_index('user_id', unique=True)
        print("✅ Cart indexes created")
        
        print("🎉 Database initialization completed!\n")
        
    except Exception as e:
        print(f"⚠️  Error creating indexes: {e}")


def get_collections_info():
    """Get information about all collections"""
    print("\n📊 Database Collections Info:")
    print("="*60)
    
    for collection_name in db.list_collection_names():
        count = db[collection_name].count_documents({})
        print(f"📦 {collection_name}: {count} documents")
    
    print("="*60 + "\n")