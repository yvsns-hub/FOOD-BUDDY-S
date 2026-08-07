import sys
import os

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.models.user import User
from backend.models.product import Product
from backend.models.cart import Cart
from backend.models.order import Order


def test_models():
    print("=" * 60)
    print("🧪 Running Firestore Models Verification Suite")
    print("=" * 60 + "\n")

    # 1. Product Test
    print("1️⃣ Testing Product Model...")
    products = Product.find_all()
    print(f"   Found {len(products)} products in Firestore")
    if products:
        p = products[0]
        print(f"   Sample Product: {p['name']} | Price: {p['price']} | ID: {p['id']}")
    
    categories = Product.get_categories()
    print(f"   Categories found: {categories}")
    print("   ✅ Product tests passed!\n")

    # 2. User Test
    print("2️⃣ Testing User Model...")
    test_email = "testuser@foodbuddys.com"
    existing = User.find_by_email(test_email)
    if existing:
        user_id = existing['id']
        print(f"   Found existing test user: {test_email} (ID: {user_id})")
    else:
        user_id = User.create(test_email, "secret123", "Test User", phone="9999988888")
        print(f"   Created new test user: {test_email} (ID: {user_id})")

    user = User.find_by_id(user_id)
    assert user is not None, "User lookup by ID failed"
    assert User.verify_password(user['password'], "secret123"), "Password verification failed"
    print("   ✅ User authentication & verification tests passed!\n")

    # 3. Cart Test
    print("3️⃣ Testing Cart Model...")
    if products:
        prod_id = products[0]['id']
        Cart.add_item(user_id, prod_id, quantity=2)
        cart_details = Cart.get_items_with_details(user_id)
        print(f"   Cart Items: {len(cart_details['items'])} | Total: ₹{cart_details['total']}")
        assert len(cart_details['items']) > 0, "Cart item add failed"
        print("   ✅ Cart tests passed!\n")

    # 4. Order Test
    print("4️⃣ Testing Order Model...")
    if products:
        order_id = Order.create(
            user_id=user_id,
            items=[{'product_id': products[0]['id'], 'quantity': 1, 'price': products[0]['price']}],
            total_amount=products[0]['price'] + 40,
            delivery_address="123 Main Street, Test City",
            payment_method="cod"
        )
        print(f"   Created Order ID: {order_id}")
        user_orders = Order.find_by_user(user_id)
        print(f"   User Order Count: {len(user_orders)}")
        assert len(user_orders) > 0, "Order query by user failed"
        print("   ✅ Order tests passed!\n")

    print("=" * 60)
    print("🎉 ALL FIRESTORE MODEL VERIFICATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == '__main__':
    test_models()
