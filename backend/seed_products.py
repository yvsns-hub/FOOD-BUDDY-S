#!/usr/bin/env python3
"""
Seed products from existing data.js into MongoDB
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import init_db, products_collection
from models.product import Product


def seed_products():
    """Seed products into database"""
    
    print("\n" + "="*60)
    print("🌱 Seeding Products")
    print("="*60 + "\n")
    
    # Initialize database
    init_db()
    
    # Products data from your existing data.js
    products_data = [
        # PIZZAS
        {
            'name': 'Margherita Pizza',
            'description': 'Classic tomato sauce, mozzarella & fresh basil.',
            'price': 199,
            'category': 'Pizza',
            'image_url': '/static/images/pizza1.png',
            'stock_quantity': 50
        },
        {
            'name': 'Pepperoni Pizza',
            'description': 'Loaded with juicy pepperoni & melted cheese.',
            'price': 249,
            'category': 'Pizza',
            'image_url': '/static/images/pizza2.png',
            'stock_quantity': 50
        },
        {
            'name': 'Veggie Supreme Pizza',
            'description': 'Bell peppers, onions, olives & tomatoes.',
            'price': 229,
            'category': 'Pizza',
            'image_url': '/static/images/pizza3.png',
            'stock_quantity': 50
        },
        
        # BURGERS
        {
            'name': 'Classic Cheeseburger',
            'description': 'Juicy beef patty with cheddar & lettuce.',
            'price': 149,
            'category': 'Burger',
            'image_url': '/static/images/burger1.png',
            'stock_quantity': 40
        },
        {
            'name': 'Chicken Burger',
            'description': 'Crispy chicken, coleslaw & special sauce.',
            'price': 169,
            'category': 'Burger',
            'image_url': '/static/images/burger2.png',
            'stock_quantity': 40
        },
        {
            'name': 'Veggie Burger',
            'description': 'Fresh veggie patty with avocado spread.',
            'price': 129,
            'category': 'Burger',
            'image_url': '/static/images/burger3.png',
            'stock_quantity': 40
        },
        
        # INDIAN
        {
            'name': 'Chicken Biryani',
            'description': 'Aromatic basmati rice with spiced chicken.',
            'price': 189,
            'category': 'Indian',
            'image_url': '/static/images/biryani.png',
            'stock_quantity': 30
        },
        {
            'name': 'Paneer Tikka Masala',
            'description': 'Creamy tomato-based curry with paneer.',
            'price': 179,
            'category': 'Indian',
            'image_url': '/static/images/panner.png',
            'stock_quantity': 30
        },
        {
            'name': 'Dal Makhani',
            'description': 'Slow-cooked black lentils, butter & cream.',
            'price': 139,
            'category': 'Indian',
            'image_url': '/static/images/dalmakan.png',
            'stock_quantity': 35
        },
        {
            'name': 'Tandoori Chicken',
            'description': 'Marinated chicken roasted in a clay oven.',
            'price': 219,
            'category': 'Indian',
            'image_url': '/static/images/tandoori.png',
            'stock_quantity': 25
        },
        
        # SNACKS
        {
            'name': 'Crispy French Fries',
            'description': 'Golden fried potatoes with seasoning salt.',
            'price': 89,
            'category': 'Snacks',
            'image_url': '/static/images/frenchfries.png',
            'stock_quantity': 100
        },
        {
            'name': 'Mozzarella Sticks',
            'description': 'Breaded & fried with marinara dip.',
            'price': 119,
            'category': 'Snacks',
            'image_url': '/static/images/mozzarella.png',
            'stock_quantity': 60
        },
        {
            'name': 'Samosa (2 pcs)',
            'description': 'Crispy potato-filled samosa with chutney.',
            'price': 59,
            'category': 'Snacks',
            'image_url': '/static/images/samosa.png',
            'stock_quantity': 80
        },
        
        # DRINKS
        {
            'name': 'Mango Lassi',
            'description': 'Chilled yoghurt drink with ripe mango.',
            'price': 69,
            'category': 'Drinks',
            'image_url': '/static/images/mangolassi.png',
            'stock_quantity': 50
        },
        {
            'name': 'Cold Coffee',
            'description': 'Creamy iced coffee topped with whipped cream.',
            'price': 79,
            'category': 'Drinks',
            'image_url': '/static/images/coffee.png',
            'stock_quantity': 50
        },
        {
            'name': 'Fresh Lemonade',
            'description': 'Freshly squeezed lemon with a hint of mint.',
            'price': 49,
            'category': 'Drinks',
            'image_url': '/static/images/lemonade.png',
            'stock_quantity': 60
        },
        
        # DESSERTS
        {
            'name': 'Gulab Jamun (4 pcs)',
            'description': 'Soft milk-solid dumplings in rose syrup.',
            'price': 59,
            'category': 'Dessert',
            'image_url': '/static/images/julabjamun.png',
            'stock_quantity': 40
        },
        {
            'name': 'Chocolate Cake Slice',
            'description': 'Rich dark chocolate cake with ganache.',
            'price': 99,
            'category': 'Dessert',
            'image_url': '/static/images/chocolatecake.png',
            'stock_quantity': 30
        }
    ]
    
    # Check if products already exist
    existing_count = products_collection.count_documents({})
    
    if existing_count > 0:
        print(f"⚠️  Found {existing_count} existing products in database")
        choice = input("Do you want to clear existing products and reseed? (yes/no): ")
        
        if choice.lower() == 'yes':
            products_collection.delete_many({})
            print("🗑️  Cleared existing products")
        else:
            print("❌ Seeding cancelled")
            return
    
    # Insert products
    print("\n📦 Inserting products...\n")
    
    created_count = 0
    for product_data in products_data:
        try:
            product_id = Product.create(
                name=product_data['name'],
                description=product_data['description'],
                price=product_data['price'],
                category=product_data['category'],
                image_url=product_data.get('image_url'),
                stock_quantity=product_data.get('stock_quantity', 100)
            )
            print(f"✅ Created: {product_data['name']} (ID: {product_id})")
            created_count += 1
            
        except Exception as e:
            print(f"❌ Error creating {product_data['name']}: {e}")
    
    # Summary
    print("\n" + "="*60)
    print(f"🎉 Seeding completed!")
    print(f"📊 Products created: {created_count}/{len(products_data)}")
    print("="*60 + "\n")
    
    # Show categories
    categories = Product.get_categories()
    print("📋 Categories in database:")
    for category in categories:
        count = len(Product.find_by_category(category))
        print(f"   - {category}: {count} items")
    print()


if __name__ == '__main__':
    seed_products()