import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import init_db
from models.user import User


def seed_admin():
    
    print("\n" + "="*60)
    print("👤 Creating Admin User")
    print("="*60 + "\n")
    
    init_db()
    
    admin_email = 'admin@foodbuddys.com'
    admin_password = 'admin123'
    admin_name = 'Admin User'
    
    try:
        existing_admin = User.find_by_email(admin_email)
        
        if existing_admin:
            print(f"⚠️  Admin user already exists: {admin_email}")
            print(f"   User ID: {existing_admin['_id']}")
        else:
            admin_id = User.create(
                email=admin_email,
                password=admin_password,
                name=admin_name,
                role='admin'
            )
            
            print(f"✅ Admin user created successfully!")
            print(f"   Email: {admin_email}")
            print(f"   Password: {admin_password}")
            print(f"   User ID: {admin_id}")
    
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
    
    print("\n" + "="*60 + "\n")


if __name__ == '__main__':
    seed_admin()