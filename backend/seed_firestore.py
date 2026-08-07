import sys
import os

# Force UTF-8 stdout
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import init_db, products_collection
from models.product import Product
from models.user import User

def seed_all():
    print("="*60)
    print("🌱 Seeding Firebase Cloud Firestore (Admin & Products)")
    print("="*60 + "\n")
    
    init_db()
    
    # 1. SEED ADMIN USER
    admin_email = 'admin@foodbuddys.com'
    admin_password = 'admin123'
    admin_name = 'Admin User'
    
    try:
        existing_admin = User.find_by_email(admin_email)
        if existing_admin:
            print(f"⚠️  Admin user already exists: {admin_email} (ID: {existing_admin['_id']})")
        else:
            admin_id = User.create(
                email=admin_email,
                password=admin_password,
                name=admin_name,
                role='admin'
            )
            print(f"✅ Admin user created: {admin_email} (ID: {admin_id})")
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        
    print("-" * 60)
    
    # 2. SEED PRODUCTS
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
    
    # Check existing products in Firestore
    existing_docs = list(products_collection.stream())
    if len(existing_docs) > 0:
        print(f"📦 Found {len(existing_docs)} existing products in Firestore")
        print("Refreshing/updating product catalog...")
    
    created_count = 0
    for product_data in products_data:
        try:
            # Avoid duplicate products by checking name
            matching = [d for d in existing_docs if d.to_dict().get('name') == product_data['name']]
            if not matching:
                pid = Product.create(
                    name=product_data['name'],
                    description=product_data['description'],
                    price=product_data['price'],
                    category=product_data['category'],
                    image_url=product_data.get('image_url'),
                    stock_quantity=product_data.get('stock_quantity', 100)
                )
                print(f"✅ Inserted: {product_data['name']} (ID: {pid})")
                created_count += 1
            else:
                print(f"ℹ️  Already exists: {product_data['name']}")
        except Exception as e:
            print(f"❌ Error inserting {product_data['name']}: {e}")
            
    print("\n" + "="*60)
    print("🎉 Seeding finished successfully!")
    print("="*60 + "\n")

if __name__ == '__main__':
    seed_all()
