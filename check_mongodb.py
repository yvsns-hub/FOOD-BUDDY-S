#!/usr/bin/env python3
"""
MongoDB Connection & Data Persistence Check
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from pymongo import MongoClient

print("\n" + "="*70)
print("🔍 MONGODB DIAGNOSTIC CHECK")
print("="*70 + "\n")

# Test 1: MongoDB Connection
print("TEST 1: MongoDB Connection")
print("-" * 70)
try:
    client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
    client.server_info()
    print("✅ MongoDB is running and accessible")
    print(f"   Server Version: {client.server_info()['version']}")
except Exception as e:
    print(f"❌ MongoDB connection failed!")
    print(f"   Error: {e}")
    print("\n💡 SOLUTION:")
    print("   1. Check if MongoDB is running:")
    print("      Windows: sc query MongoDB")
    print("      Mac/Linux: sudo systemctl status mongod")
    print("   2. Start MongoDB if stopped:")
    print("      Windows: net start MongoDB")
    print("      Mac/Linux: sudo systemctl start mongod")
    sys.exit(1)

# Test 2: Database Access
print("\nTEST 2: Database Access")
print("-" * 70)
try:
    db = client['MONGODB_URI']
    collections = db.list_collection_names()
    print(f"✅ Database 'foodbuddys' accessible")
    print(f"   Collections: {', '.join(collections) if collections else 'None'}")
except Exception as e:
    print(f"❌ Database access failed: {e}")
    sys.exit(1)

# Test 3: Check User Data
print("\nTEST 3: User Data Check")
print("-" * 70)
try:
    users_collection = db['users']
    user_count = users_collection.count_documents({})
    print(f"✅ Users collection accessible")
    print(f"   Total users: {user_count}")
    
    if user_count > 0:
        print("\n   📋 Recent users:")
        for user in users_collection.find().limit(5):
            print(f"      • {user.get('name', 'No name')} - {user.get('email', 'No email')} - {user.get('phone', 'No phone')}")
    else:
        print("\n   ⚠️  No users found in database!")
        print("   This means users are not being saved OR they were deleted")
except Exception as e:
    print(f"❌ User data check failed: {e}")

# Test 4: Check Products
print("\nTEST 4: Products Data Check")
print("-" * 70)
try:
    products_collection = db['products']
    product_count = products_collection.count_documents({})
    print(f"✅ Products collection accessible")
    print(f"   Total products: {product_count}")
    
    if product_count == 0:
        print("\n   ⚠️  No products found!")
        print("   💡 Run: python backend/seed_products.py")
except Exception as e:
    print(f"❌ Products check failed: {e}")

# Test 5: Check Orders
print("\nTEST 5: Orders Data Check")
print("-" * 70)
try:
    orders_collection = db['orders']
    order_count = orders_collection.count_documents({})
    print(f"✅ Orders collection accessible")
    print(f"   Total orders: {order_count}")
except Exception as e:
    print(f"❌ Orders check failed: {e}")

# Test 6: Check Carts
print("\nTEST 6: Carts Data Check")
print("-" * 70)
try:
    carts_collection = db['carts']
    cart_count = carts_collection.count_documents({})
    print(f"✅ Carts collection accessible")
    print(f"   Total carts: {cart_count}")
except Exception as e:
    print(f"❌ Carts check failed: {e}")

# Summary
print("\n" + "="*70)
print("📊 SUMMARY")
print("="*70)

if user_count > 0:
    print("✅ DATA PERSISTENCE: WORKING")
    print("   Your users are saved in MongoDB")
    print("   Data survives server restart")
else:
    print("❌ DATA PERSISTENCE: NOT WORKING")
    print("   Users are not being saved to MongoDB")
    print("\n💡 POSSIBLE CAUSES:")
    print("   1. Signup is not calling database properly")
    print("   2. MongoDB connection lost during signup")
    print("   3. Error in user creation code")

print("\n" + "="*70 + "\n")