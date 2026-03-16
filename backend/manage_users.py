"""
FOOD BUDDY'S - User Management Script
Run from inside the backend folder:
    cd backend
    python manage_users.py
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import init_db, users_collection
from models.user import User
import bcrypt
from bson import ObjectId
from datetime import datetime


def list_all_users():
    print("\n" + "="*65)
    print("  ALL USERS IN DATABASE")
    print("="*65)
    users = list(users_collection.find({}, {'password': 0}))
    if not users:
        print("  No users found.")
    for u in users:
        role_badge = "👑 ADMIN" if u.get('role') == 'admin' else "👤 User"
        print(f"\n  {role_badge}")
        print(f"  ID    : {u['_id']}")
        print(f"  Name  : {u.get('name')}")
        print(f"  Email : {u.get('email')}")
        print(f"  Phone : {u.get('phone', '—')}")
        print(f"  Active: {u.get('is_active', True)}")
        print(f"  Joined: {u.get('created_at', '—')}")
    print("\n" + "="*65)
    return users


def change_admin_email_and_password():
    print("\n" + "="*65)
    print("  CHANGE ADMIN EMAIL & PASSWORD")
    print("="*65)

    # Find existing admin
    admin = users_collection.find_one({'role': 'admin'})
    if not admin:
        print("  ❌ No admin account found! Run seed_admin.py first.")
        return

    print(f"\n  Current admin email: {admin['email']}")
    print(f"  Current admin name : {admin['name']}")

    new_email    = input("\n  Enter new admin email (or press Enter to keep current): ").strip()
    new_password = input("  Enter new admin password (or press Enter to keep current): ").strip()
    new_name     = input("  Enter new admin name   (or press Enter to keep current): ").strip()

    update = {'updated_at': datetime.utcnow()}

    if new_email:
        # Check not already taken by someone else
        existing = users_collection.find_one({'email': new_email.lower(), '_id': {'$ne': admin['_id']}})
        if existing:
            print(f"  ❌ Email '{new_email}' is already used by another account.")
            return
        update['email'] = new_email.lower().strip()

    if new_password:
        if len(new_password) < 6:
            print("  ❌ Password must be at least 6 characters.")
            return
        hashed = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
        update['password'] = hashed

    if new_name:
        update['name'] = new_name.strip()

    if len(update) == 1:  # only updated_at
        print("  ℹ️  Nothing changed.")
        return

    users_collection.update_one({'_id': admin['_id']}, {'$set': update})
    print("\n  ✅ Admin account updated successfully!")
    print(f"  New email   : {update.get('email', admin['email'])}")
    print(f"  New name    : {update.get('name', admin['name'])}")
    if new_password:
        print(f"  New password: {new_password}")


def delete_test_users():
    print("\n" + "="*65)
    print("  DELETE TEST / UNWANTED USERS")
    print("="*65)

    # Show all non-admin users
    users = list(users_collection.find({'role': {'$ne': 'admin'}}, {'password': 0}))
    if not users:
        print("  ✅ No regular users found.")
        return

    print(f"\n  Found {len(users)} non-admin user(s):\n")
    for i, u in enumerate(users):
        print(f"  [{i+1}] {u.get('email')}  |  {u.get('name')}  |  joined {str(u.get('created_at','?'))[:10]}")

    print("\n  Options:")
    print("  - Type numbers separated by commas to delete specific users  e.g.  1,3")
    print("  - Type 'all' to delete ALL non-admin users")
    print("  - Type 'cancel' to go back")

    choice = input("\n  Your choice: ").strip().lower()

    if choice == 'cancel':
        print("  Cancelled.")
        return

    if choice == 'all':
        confirm = input(f"  ⚠️  Delete ALL {len(users)} non-admin users? Type YES to confirm: ").strip()
        if confirm == 'YES':
            result = users_collection.delete_many({'role': {'$ne': 'admin'}})
            print(f"\n  ✅ Deleted {result.deleted_count} user(s).")
        else:
            print("  Cancelled.")
        return

    # Parse comma-separated numbers
    try:
        indices = [int(x.strip()) - 1 for x in choice.split(',')]
        to_delete = [users[i] for i in indices if 0 <= i < len(users)]
    except (ValueError, IndexError):
        print("  ❌ Invalid input.")
        return

    if not to_delete:
        print("  ❌ No valid users selected.")
        return

    print(f"\n  About to delete {len(to_delete)} user(s):")
    for u in to_delete:
        print(f"    - {u['email']}  ({u['name']})")

    confirm = input("  Confirm? Type YES: ").strip()
    if confirm == 'YES':
        ids = [u['_id'] for u in to_delete]
        result = users_collection.delete_many({'_id': {'$in': ids}})
        print(f"\n  ✅ Deleted {result.deleted_count} user(s).")
    else:
        print("  Cancelled.")


def main():
    init_db()

    while True:
        print("\n" + "="*65)
        print("  🍕 FOOD BUDDY'S  —  User Management")
        print("="*65)
        print("  1. List all users")
        print("  2. Change admin email / password / name")
        print("  3. Delete test / unwanted users")
        print("  4. Exit")
        print("="*65)

        choice = input("  Choose [1-4]: ").strip()

        if choice == '1':
            list_all_users()
        elif choice == '2':
            change_admin_email_and_password()
        elif choice == '3':
            delete_test_users()
        elif choice == '4':
            print("\n  👋 Bye!\n")
            break
        else:
            print("  ❌ Invalid choice, try again.")


if __name__ == '__main__':
    main()
