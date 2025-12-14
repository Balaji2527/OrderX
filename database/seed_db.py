import sys
import os

# Add backend directory to path to allow imports
# database/seed_db.py -> root -> backend
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
backend_dir = os.path.join(root_dir, 'backend')
sys.path.append(backend_dir)

from utils.firebase_db import get_db, DEMO_USERS, DEMO_PRODUCTS
import firebase_admin
from firebase_admin import firestore


def seed_database():
    print("Starting Database Seeding...")
    
    db = get_db()
    
    if db is None:
        print("Error: Could not connect to Firestore. Check if serviceAccountKey.json exists.")
        sys.exit(1)
        
    print("Connected to Firestore")
    
    # 1. Seed Users
    print("\nSeeding Users...")
    users_ref = db.collection('users')
    count = 0
    for email, user_data in DEMO_USERS.items():
        # Check if user exists
        existing = users_ref.where('email', '==', email).get()
        if not existing:
            # Create new user
            users_ref.add(user_data)
            print(f"   + Added user: {email}")
            count += 1
        else:
            print(f"   - User already exists: {email}")
            
    print(f"Processed {len(DEMO_USERS)} users")

    # 2. Seed Products
    print("\nSeeding Products...")
    products_ref = db.collection('products')
    count = 0
    for product in DEMO_PRODUCTS:
        # Check by product_id to avoid duplicates
        existing = products_ref.where('product_id', '==', product['product_id']).get()
        if not existing:
            products_ref.add(product)
            print(f"   + Added product: {product['name'][:30]}...")
            count += 1
        else:
            print(f"   - Product exists: {product['product_id']}")
            
    print(f"Processed {len(DEMO_PRODUCTS)} products")
    
    print("\nDatabase Seeding Completed!")
    print("   You can now run 'python app.py' and login.")

if __name__ == "__main__":
    seed_database()
