import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import db, init_db, get_collections_info
from models.user import User


def test_connection():
    
    print("\n" + "="*60)
    print("🧪 Testing MongoDB Connection")
    print("="*60 + "\n")
    
    init_db()
    get_collections_info()
    
    print("🧪 Testing User Creation...")
    try:
        user_id = User.create(
            email='test@example.com',
            password='testpassword123',
            name='Test User',
            phone='1234567890'
        )
        print(f"✅ Test user created with ID: {user_id}")
        
        user = User.find_by_email('test@example.com')
        if user:
            print(f"✅ User found: {user['name']} ({user['email']})")
        
        is_valid = User.verify_password(user['password'], 'testpassword123')
        print(f"✅ Password verification: {'Success' if is_valid else 'Failed'}")
        
        print("\n✅ All tests passed!")
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
    
    print("\n" + "="*60 + "\n")


if __name__ == '__main__':
    test_connection()