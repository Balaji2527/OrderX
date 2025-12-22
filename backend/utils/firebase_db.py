"""
Firebase Database Wrapper with Local Fallback.
Handles all CRUD operations for products, users, orders, and more.
"""
import json
import os
import random
from datetime import datetime, timedelta

# Local imports
from utils.auth import generate_order_id
try:
    from firebase_config import get_db, get_auth
except ImportError:
    from backend.firebase_config import get_db, get_auth

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'database', 'local_db.json')

def save_db():
    """Save in-memory data to local JSON file."""
    data = {
        'users': DEMO_USERS,
        'products': DEMO_PRODUCTS,
        'carts': demo_carts,
        'wishlists': demo_wishlists,
        'orders': demo_orders,
        'reviews': demo_reviews,
        'search_history': demo_search_history,
        'chats': demo_chats
    }
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, default=str, indent=4)
    except Exception as e:
        print(f"Error saving data: {e}")

def load_db():
    """Load data from local JSON file."""
    global DEMO_USERS, DEMO_PRODUCTS, demo_carts, demo_wishlists, demo_orders, demo_reviews, demo_search_history, demo_chats
    if not os.path.exists(DATA_FILE):
        return
    
    try:
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
            # Update globals if keys exist
            if 'users' in data: DEMO_USERS.update(data['users'])
            if 'products' in data: 
                # Products is a list, so we replace it or append? replacing is safer for persistence
                # But we defined it as a list constant. We need to be careful.
                # Since DEMO_PRODUCTS is a list of dicts, let's replace it.
                global DEMO_PRODUCTS
                DEMO_PRODUCTS = data['products']
            if 'carts' in data: demo_carts.update(data['carts'])
            if 'wishlists' in data: demo_wishlists.update(data['wishlists'])
            if 'orders' in data: demo_orders.update(data['orders'])
            if 'reviews' in data: 
                global demo_reviews
                demo_reviews = data['reviews']
            if 'search_history' in data:
                global demo_search_history
                demo_search_history = data['search_history']
            if 'chats' in data: demo_chats.update(data['chats'])
    except Exception as e:
        print(f"Error loading data: {e}")

# Demo data for when Firebase is not configured
# Demo data with Real Content and Unsplash Images
DEMO_USERS = {
    'admin@orderx.com': {
        'user_id': 'admin001',
        'name': 'Admin User',
        'email': 'admin@orderx.com',
        'password': '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9',  # admin123
        'role': 'admin',
        'phone': '+91-9876543210',
        'address': {'street': '123 Admin St', 'city': 'Chennai', 'state': 'Tamil Nadu', 'pincode': '600001'},
        'is_plus': True
    },
    'seller@orderx.com': {
        'user_id': 'seller001',
        'name': 'Tech Store',
        'email': 'seller@orderx.com',
        'password': '2a76110d06bcc4fd437337b984131cfa82db9f792e3e2340acef9f3066b264e0',  # seller123
        'role': 'seller',
        'phone': '+91-9876543211',
        'address': {'street': '456 Seller Ave', 'city': 'Mumbai', 'state': 'Maharashtra', 'pincode': '400001'},
        'is_plus': False
    },
    'customer@orderx.com': {
        'user_id': 'customer001',
        'name': 'John Doe',
        'email': 'customer@orderx.com',
        'password': 'b041c0aeb35bb0fa4aa668ca5a920b590196fdaf9a00eb852c9b7f4d123cc6d6',  # customer123
        'role': 'customer',
        'phone': '+91-9876543212',
        'address': {'street': '789 Customer Blvd', 'city': 'Bangalore', 'state': 'Karnataka', 'pincode': '560001'},
        'is_plus': True
    }
}

DEMO_PRODUCTS = [
    # --- ELECTRONICS ---
    {
        'product_id': 'elec001',
        'name': 'Sony WH-1000XM5 Wireless Headphones',
        'description': 'Industry-leading noise cancellation, 30-hour battery life, and crystal clear hands-free calling. Integrated Processor V1 unlocks the full potential of our HD Noise Cancelling Processor QN1.',
        'price': 29990.00,
        'stock': 45,
        'category': 'Electronics',
        'brand': 'Sony',
        'images': ['https://images.unsplash.com/photo-1618366712010-f4ae9c647dcb?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Tech Store',
        'is_approved': True,
        'rating': 4.8,
        'review_count': 1250,
        'features': ['Noise Cancellation', '30h Battery', 'Alexa Built-in']
    },
    {
        'product_id': 'elec002',
        'name': 'Apple MacBook Air M2',
        'description': 'Stunningly thin and fast. The M2 chip starts the next generation of Apple silicon, with even more speed and power efficiency. 13.6-inch Liquid Retina display.',
        'price': 114900.00,
        'stock': 20,
        'category': 'Electronics',
        'brand': 'Apple',
        'images': ['https://images.unsplash.com/photo-1517336714731-489689fd1ca4?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Tech Store',
        'is_approved': True,
        'rating': 4.9,
        'review_count': 890,
        'features': ['M2 Chip', '13.6" Retina Display', '18h Battery']
    },
    {
        'product_id': 'elec003',
        'name': 'Samsung Galaxy S23 Ultra',
        'description': 'The ultimate smartphone experience. 200MP camera, S Pen included, and the fastest Snapdragon processor.',
        'price': 124999.00,
        'stock': 35,
        'category': 'Electronics',
        'brand': 'Samsung',
        'images': ['https://images.unsplash.com/photo-1610945265078-d8674a37b9cb?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Tech Store',
        'is_approved': True,
        'rating': 4.7,
        'review_count': 3200,
        'features': ['200MP Camera', 'S Pen', 'Snapdragon 8 Gen 2']
    },
    {
        'product_id': 'elec004',
        'name': 'Canon EOS R6 Mark II',
        'description': 'Full-frame mirrorless camera for photography and hybrid shooters. 24.2 megapixels, 4K 60p video, and advanced autofocus.',
        'price': 215995.00,
        'stock': 10,
        'category': 'Electronics',
        'brand': 'Canon',
        'images': ['https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Tech Store',
        'is_approved': True,
        'rating': 4.6,
        'review_count': 150,
        'features': ['24.2MP Full-Frame', '4K 60p', 'Subject Tracking']
    },
    
    # --- FASHION ---
    {
        'product_id': 'fash001',
        'name': 'Levi\'s Men\'s 501 Original Fit Jeans',
        'description': 'The original blue jean since 1873. Straight fit with a signature button fly. 100% Cotton.',
        'price': 3499.00,
        'stock': 120,
        'category': 'Fashion',
        'brand': 'Levis',
        'images': ['https://images.unsplash.com/photo-1542272617-08f08630329e?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Style Hub',
        'is_approved': True,
        'rating': 4.5,
        'review_count': 4500,
        'features': ['100% Cotton', 'Button Fly', 'Original Fit']
    },
    {
        'product_id': 'fash002',
        'name': 'Nike Air Zoom Pegasus 40',
        'description': 'A springy ride for every run. The Pegasus 40 features the same responsive foam as its predecessor, but with a new breathable mesh upper.',
        'price': 9695.00,
        'stock': 80,
        'category': 'Fashion',
        'brand': 'Nike',
        'images': ['https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Style Hub',
        'is_approved': True,
        'rating': 4.7,
        'review_count': 2100,
        'features': ['React Foam', 'Zoom Air Units', 'Breathable Mesh']
    },
    {
        'product_id': 'fash003',
        'name': 'Ray-Ban Aviator Classic',
        'description': 'Currently one of the most iconic sunglass models in the world. Originally designed for U.S. Aviators in 1937.',
        'price': 8990.00,
        'stock': 50,
        'category': 'Fashion',
        'brand': 'Ray-Ban',
        'images': ['https://images.unsplash.com/photo-1572635196237-14b3f281503f?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Style Hub',
        'is_approved': True,
        'rating': 4.6,
        'review_count': 890,
        'features': ['UV Protection', 'Metal Frame', 'Iconic Design']
    },

    # --- HOME & KITCHEN ---
    {
        'product_id': 'home001',
        'name': 'Philips Air Fryer HD9200',
        'description': 'Great tasting fries with up to 90% less fat. Rapid Air Technology for healthy frying.',
        'price': 6999.00,
        'stock': 60,
        'category': 'Home & Kitchen',
        'brand': 'Philips',
        'images': ['https://images.unsplash.com/photo-1632766345914-7af466986e1e?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Home Comforts',
        'is_approved': True,
        'rating': 4.4,
        'review_count': 1200,
        'features': ['4.1L Capacity', 'Rapid Air Tech', 'Easy Clean']
    },
    {
        'product_id': 'home002',
        'name': 'Dyson V12 Detect Slim Total Clean',
        'description': 'Lightweight cordless vacuum with laser illumination. Reveals microscopic dust. Adapts suction power automatically.',
        'price': 52900.00,
        'stock': 15,
        'category': 'Home & Kitchen',
        'brand': 'Dyson',
        'images': ['https://images.unsplash.com/photo-1558317374-a35498f3cc56?auto=format&fit=crop&q=80&w=800'], # Placeholder for vacuum
        'seller_id': 'seller001',
        'seller_name': 'Home Comforts',
        'is_approved': True,
        'rating': 4.8,
        'review_count': 350,
        'features': ['Laser Detect', '60min Runtime', 'LCD Screen']
    },
    {
        'product_id': 'home003',
        'name': 'Nescafe Dolce Gusto Coffee Machine',
        'description': 'Professional quality coffee at home. Create professional quality coffees with a thick velvety crema.',
        'price': 14999.00,
        'stock': 40,
        'category': 'Home & Kitchen',
        'brand': 'Nescafe',
        'images': ['https://images.unsplash.com/photo-1517701604599-bb29b5c7dd90?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Home Comforts',
        'is_approved': True,
        'rating': 4.5,
        'review_count': 560,
        'features': ['15 Bar Pressure', 'Hot & Cold', 'Energy Saving']
    },

    # --- BOOKS ---
    {
        'product_id': 'book001',
        'name': 'Atomic Habits',
        'description': 'No matter your goals, Atomic Habits offers a proven framework for improving--every day.',
        'price': 499.00,
        'stock': 200,
        'category': 'Books',
        'brand': 'Penguin',
        'images': ['https://images.unsplash.com/photo-1589829085413-56de8ae18c73?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Book Haven',
        'is_approved': True,
        'rating': 4.9,
        'review_count': 15000,
        'features': ['Best Seller', 'Self Help', 'Hardcover']
    },
    {
        'product_id': 'book002',
        'name': 'The Psychology of Money',
        'description': 'Timeless lessons on wealth, greed, and happiness. Doing well with money isn\'t necessarily about what you know. It\'s about how you behave.',
        'price': 350.00,
        'stock': 150,
        'category': 'Books',
        'brand': 'Morgan Housel',
        'images': ['https://images.unsplash.com/photo-1592496431122-2349e0fbc666?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Book Haven',
        'is_approved': True,
        'rating': 4.8,
        'review_count': 8500,
        'features': ['Finance', 'Psychology', 'Paperback']
    },
    
    # --- TRENDING INDIA ---
    {
        'product_id': 'elec005',
        'name': 'OnePlus 12 (Flowy Emerald, 16GB RAM, 512GB Storage)',
        'description': 'Smooth Beyond Belief. Snapdragon 8 Gen 3, 4th Gen Hasselblad Camera System, 5400 mAh Battery.',
        'price': 69999.00,
        'stock': 25,
        'category': 'Electronics',
        'brand': 'OnePlus',
        'images': ['https://images.unsplash.com/photo-1627582236528-66236b284897?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Tech Store',
        'is_approved': True,
        'rating': 4.5,
        'review_count': 4200,
        'features': ['Snapdragon 8 Gen 3', 'Hasselblad Camera', '100W Charging']
    },
    {
        'product_id': 'elec006',
        'name': 'boAt Rockerz 450 Bluetooth On Ear Headphones',
        'description': 'Luscious Black, 15 Hours Playback, 40MM Drivers, Padded Ear Cushions.',
        'price': 1499.00,
        'stock': 200,
        'category': 'Electronics',
        'brand': 'boAt',
        'images': ['https://images.unsplash.com/photo-1546435770-a3e426bf472b?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Audio Hub',
        'is_approved': True,
        'rating': 4.1,
        'review_count': 150000,
        'features': ['15H Playback', 'Bass Boost', 'Lightweight']
    },
    {
        'product_id': 'home004',
        'name': 'Prestige Iris 750 Watt Mixer Grinder',
        'description': '3 Stainless Steel Jars + 1 Juicer Jar. Powerful motor for heavy duty grinding.',
        'price': 3299.00,
        'stock': 45,
        'category': 'Home & Kitchen',
        'brand': 'Prestige',
        'images': ['https://images.unsplash.com/photo-1579623697967-33a776a392cb?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Home Comforts',
        'is_approved': True,
        'rating': 4.0,
        'review_count': 45000,
        'features': ['750W Motor', '4 Jars', '2 Year Warranty']
    },
    {
        'product_id': 'fash004',
        'name': 'Fastrack Analog Watch for Men',
        'description': 'Stylish analog watch with leather strap. Water resistant.',
        'price': 1895.00,
        'stock': 60,
        'category': 'Fashion',
        'brand': 'Fastrack',
        'images': ['https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Style Hub',
        'is_approved': True,
        'rating': 4.3,
        'review_count': 8900,
        'features': ['Quartz', 'Water Resistant', '1 Year Warranty']
    },
    {
        'product_id': 'fash005',
        'name': 'FabIndia Men Cotton Slim Fit Kurta',
        'description': 'Traditional cotton kurta suitable for festive occasions.',
        'price': 1499.00,
        'stock': 30,
        'category': 'Fashion',
        'brand': 'FabIndia',
        'images': ['https://images.unsplash.com/photo-1597983073493-88cd35cf93b0?auto=format&fit=crop&q=80&w=800'],
        'seller_id': 'seller001',
        'seller_name': 'Ethnic Vibes',
        'is_approved': True,
        'rating': 4.2,
        'review_count': 120,
        'features': ['100% Cotton', 'Hand Wash', 'Festive Wear']
    }
]

# In-memory storage for demo mode
demo_carts = {}
demo_wishlists = {}
demo_orders = {}
demo_reviews = []
demo_search_history = []
demo_chats = {}

# Load persisted data
load_db()

class FirebaseDB:
    """Database operations wrapper with demo mode fallback."""
    
    def __init__(self):
        self.db = get_db()
        self.demo_mode = self.db is None
        if self.demo_mode:
            print("📦 Running in demo mode with mock data")
            save_db()
    
    # ============== USER OPERATIONS ==============
    
    def get_user_by_email(self, email):
        """Get user by email."""
        if self.demo_mode:
            return DEMO_USERS.get(email)
        
        users_ref = self.db.collection('users')
        query = users_ref.where('email', '==', email).limit(1).get()
        for doc in query:
            user = doc.to_dict()
            user['user_id'] = doc.id
            return user
        return None
    
    def get_user_by_id(self, user_id):
        """Get user by ID."""
        if self.demo_mode:
            for user in DEMO_USERS.values():
                if user['user_id'] == user_id:
                    return user
            return None
        
        doc = self.db.collection('users').document(user_id).get()
        if doc.exists:
            user = doc.to_dict()
            user['user_id'] = doc.id
            return user
        return None
    
    def create_user(self, user_data):
        """Create a new user."""
        if self.demo_mode:
            user_id = f"user_{len(DEMO_USERS) + 1:03d}"
            user_data['user_id'] = user_id
            DEMO_USERS[user_data['email']] = user_data
            save_db()
            return user_id
        
        doc_ref = self.db.collection('users').document()
        user_data['created_at'] = datetime.now()
        doc_ref.set(user_data)
        return doc_ref.id

    def update_user_role(self, user_id, new_role):
        """Update a user's role."""
        if self.demo_mode:
            for email, user in DEMO_USERS.items():
                if user.get('user_id') == user_id:
                    user['role'] = new_role
                    save_db()
                    return True
            return False
        
        try:
            self.db.collection('users').document(user_id).update({'role': new_role})
            return True
        except Exception as e:
            print(f"Error updating user role: {e}")
            return False
    
    def get_all_users(self, role=None):
        """Get all users, optionally filtered by role."""
        if self.demo_mode:
            users = list(DEMO_USERS.values())
            if role:
                users = [u for u in users if u['role'] == role]
            return users
        
        users_ref = self.db.collection('users')
        if role:
            query = users_ref.where('role', '==', role).get()
        else:
            query = users_ref.get()
        
        results = []
        for doc in query:
            data = doc.to_dict()
            data['user_id'] = doc.id
            results.append(data)
        
        return results
    
    # ============== PRODUCT OPERATIONS ==============
    
    def get_all_products(self, category=None, approved_only=True):
        """Get all products, optionally filtered by category."""
        if self.demo_mode:
            products = DEMO_PRODUCTS.copy()
            if category:
                products = [p for p in products if p['category'] == category]
            if approved_only:
                products = [p for p in products if p['is_approved']]
            return products
        
        products_ref = self.db.collection('products')
        if approved_only:
            query = products_ref.where('is_approved', '==', True)
        else:
            query = products_ref
        
        if category:
            query = query.where('category', '==', category)
        
        results = []
        for doc in query.get():
            data = doc.to_dict()
            data['product_id'] = doc.id
            results.append(data)
        return results
    
    def get_product_by_id(self, product_id):
        """Get product by ID."""
        if self.demo_mode:
            for product in DEMO_PRODUCTS:
                if product['product_id'] == product_id:
                    return product
            return None
        
        doc = self.db.collection('products').document(product_id).get()
        if doc.exists:
            product = doc.to_dict()
            product['product_id'] = doc.id
            return product
        return None
    
    def create_product(self, product_data):
        """Create a new product."""
        if self.demo_mode:
            product_id = f"prod{len(DEMO_PRODUCTS) + 1:03d}"
            product_data['product_id'] = product_id
            product_data['is_approved'] = False
            product_data['rating'] = 0
            product_data['review_count'] = 0
            DEMO_PRODUCTS.append(product_data)
            return product_id
        
        doc_ref = self.db.collection('products').document()
        product_data['created_at'] = datetime.now()
        product_data['is_approved'] = False
        product_data['rating'] = 0
        product_data['review_count'] = 0
        doc_ref.set(product_data)
        return doc_ref.id
    
    def update_product(self, product_id, update_data):
        """Update a product."""
        if self.demo_mode:
            for i, prod in enumerate(DEMO_PRODUCTS):
                if prod['product_id'] == product_id:
                    DEMO_PRODUCTS[i].update(update_data)
                    return True
            return False
        
        self.db.collection('products').document(product_id).update(update_data)
        return True
    
    def get_products_by_seller(self, seller_id):
        """Get products by seller ID."""
        if self.demo_mode:
            return [p for p in DEMO_PRODUCTS if p['seller_id'] == seller_id]
        
        query = self.db.collection('products').where('seller_id', '==', seller_id).get()
        results = []
        for doc in query:
            data = doc.to_dict()
            data['product_id'] = doc.id
            results.append(data)
        return results
    
    def search_products(self, query_text):
        """Search products by name or description."""
        if self.demo_mode:
            query_lower = query_text.lower()
            return [p for p in DEMO_PRODUCTS 
                    if query_lower in p['name'].lower() or query_lower in p['description'].lower()]
        
        # Firestore doesn't support full-text search, so we do client-side filtering
        products = self.get_all_products()
        query_lower = query_text.lower()
        return [p for p in products 
                if query_lower in p['name'].lower() or query_lower in p['description'].lower()]
    
    def get_categories(self):
        """Get all unique categories."""
        if self.demo_mode:
            return list(set(p['category'] for p in DEMO_PRODUCTS))
        
        products = self.get_all_products()
        return list(set(p['category'] for p in products))
    
    # ============== CART OPERATIONS ==============
    
    def get_cart(self, user_id):
        """Get user's cart."""
        if self.demo_mode:
            return demo_carts.get(user_id, {'items': []})
        
        doc = self.db.collection('carts').document(user_id).get()
        if doc.exists:
            return doc.to_dict()
        return {'items': []}
    
    def add_to_cart(self, user_id, product_id, quantity=1):
        """Add product to cart."""
        product = self.get_product_by_id(product_id)
        if not product:
            return False
        
        if self.demo_mode:
            if user_id not in demo_carts:
                demo_carts[user_id] = {'items': []}
            
            cart = demo_carts[user_id]
            # Check if product already in cart
            for item in cart['items']:
                if item['product_id'] == product_id:
                    item['quantity'] += quantity
                    save_db()
                    return True
            
            # Add new item
            cart['items'].append({
                'product_id': product_id,
                'name': product['name'],
                'price': product['price'],
                'quantity': quantity,
                'image': product['images'][0] if product['images'] else ''
            })
            save_db()
            return True
        
        cart_ref = self.db.collection('carts').document(user_id)
        cart = self.get_cart(user_id)
        
        # Check if product already in cart
        for item in cart['items']:
            if item['product_id'] == product_id:
                item['quantity'] += quantity
                cart_ref.set(cart)
                return True
        
        # Add new item
        cart['items'].append({
            'product_id': product_id,
            'name': product['name'],
            'price': product['price'],
            'quantity': quantity,
            'image': product['images'][0] if product['images'] else ''
        })
        cart_ref.set(cart)
        return True
    
    def update_cart_quantity(self, user_id, product_id, quantity):
        """Update cart item quantity."""
        if self.demo_mode:
            if user_id in demo_carts:
                for item in demo_carts[user_id]['items']:
                    if item['product_id'] == product_id:
                        if quantity <= 0:
                            demo_carts[user_id]['items'].remove(item)
                        else:
                            item['quantity'] = quantity
                        save_db()
                        return True
            return False
        
        cart = self.get_cart(user_id)
        for item in cart['items']:
            if item['product_id'] == product_id:
                if quantity <= 0:
                    cart['items'].remove(item)
                else:
                    item['quantity'] = quantity
                self.db.collection('carts').document(user_id).set(cart)
                return True
        return False
    
    def clear_cart(self, user_id):
        """Clear user's cart."""
        if self.demo_mode:
            demo_carts[user_id] = {'items': []}
            save_db()
            return True
        
        self.db.collection('carts').document(user_id).set({'items': []})
        return True
    
    # ============== WISHLIST OPERATIONS ==============
    
    def get_wishlist(self, user_id):
        """Get user's wishlist."""
        if self.demo_mode:
            wishlist = demo_wishlists.get(user_id, {'products': []})
            # Return full product details
            products = []
            for pid in wishlist['products']:
                product = self.get_product_by_id(pid)
                if product:
                    products.append(product)
            return products
        
        doc = self.db.collection('wishlists').document(user_id).get()
        if doc.exists:
            wishlist = doc.to_dict()
            products = []
            for pid in wishlist.get('products', []):
                product = self.get_product_by_id(pid)
                if product:
                    products.append(product)
            return products
        return []
    
    def add_to_wishlist(self, user_id, product_id):
        """Add product to wishlist."""
        if self.demo_mode:
            if user_id not in demo_wishlists:
                demo_wishlists[user_id] = {'products': []}
            if product_id not in demo_wishlists[user_id]['products']:
                demo_wishlists[user_id]['products'].append(product_id)
            save_db()
            return True
        
        wishlist_ref = self.db.collection('wishlists').document(user_id)
        doc = wishlist_ref.get()
        if doc.exists:
            wishlist = doc.to_dict()
            if product_id not in wishlist['products']:
                wishlist['products'].append(product_id)
                wishlist_ref.set(wishlist)
        else:
            wishlist_ref.set({'products': [product_id]})
        return True
    
    def remove_from_wishlist(self, user_id, product_id):
        """Remove product from wishlist."""
        if self.demo_mode:
            if user_id in demo_wishlists:
                if product_id in demo_wishlists[user_id]['products']:
                    demo_wishlists[user_id]['products'].remove(product_id)
            save_db()
            return True
        
        wishlist_ref = self.db.collection('wishlists').document(user_id)
        doc = wishlist_ref.get()
        if doc.exists:
            wishlist = doc.to_dict()
            if product_id in wishlist['products']:
                wishlist['products'].remove(product_id)
                wishlist_ref.set(wishlist)
        return True
    
    # ============== ORDER OPERATIONS ==============
    
    def create_order(self, order_data):
        """Create a new order."""
        
        order_id = generate_order_id()
        order_data['order_id'] = order_id
        order_data['order_date'] = datetime.now()
        order_data['expected_delivery'] = datetime.now() + timedelta(days=random.randint(3, 7))
        order_data['delivery_partner'] = random.choice(['BlueDart', 'Delhivery', 'DTDC', 'FedEx'])
        order_data['tracking'] = [
            {
                'status': 'placed',
                'timestamp': datetime.now().isoformat(),
                'location': 'Order Center',
                'notes': 'Order has been placed successfully'
            }
        ]
        
        if self.demo_mode:
            demo_orders[order_id] = order_data
            save_db()
            return order_id
        
        self.db.collection('orders').document(order_id).set(order_data)
        return order_id
    
    def get_order_by_id(self, order_id):
        """Get order by ID."""
        if self.demo_mode:
            return demo_orders.get(order_id)
        
        doc = self.db.collection('orders').document(order_id).get()
        if doc.exists:
            order = doc.to_dict()
            order['order_id'] = doc.id
            return order
        return None
    
    def get_orders_by_user(self, user_id):
        """Get all orders for a user."""
        if self.demo_mode:
            return [o for o in demo_orders.values() if o['user_id'] == user_id]
        
        # Fetch without order_by to avoid index requirement
        query = self.db.collection('orders').where('user_id', '==', user_id).get()
        results = []
        for doc in query:
            data = doc.to_dict()
            data['order_id'] = doc.id
            results.append(data)
        
        # Sort in Python
        results.sort(key=lambda x: x.get('order_date', ''), reverse=True)
        return results
    
    def get_all_orders(self):
        """Get all orders (for admin)."""
        if self.demo_mode:
            return list(demo_orders.values())
        
        # Fetch all orders without ordering
        query = self.db.collection('orders').get()
        results = []
        for doc in query:
            data = doc.to_dict()
            data['order_id'] = doc.id
            results.append(data)
        
        # Sort in Python
        results.sort(key=lambda x: x.get('order_date', ''), reverse=True)
        return results
    
    def update_order_status(self, order_id, new_status, location='', notes=''):
        """Update order status and add to tracking."""
        order = self.get_order_by_id(order_id)
        if not order:
            return False
        
        order['status'] = new_status
        timestamp = datetime.now()
        
        # Set specific status dates for easy access
        if new_status == 'shipped':
            order['shipped_date'] = timestamp
        elif new_status == 'out_for_delivery':
            order['out_for_delivery_date'] = timestamp
        elif new_status == 'delivered':
            order['delivered_date'] = timestamp
            
        order['tracking'].append({
            'status': new_status,
            'timestamp': timestamp.isoformat(),
            'location': location,
            'notes': notes
        })
        
        if self.demo_mode:
            demo_orders[order_id] = order
            save_db()
            return True
        
        self.db.collection('orders').document(order_id).set(order)
        return True
    
    def get_orders_by_seller(self, seller_id):
        """Get orders containing products from a specific seller."""
        if self.demo_mode:
            seller_products = [p['product_id'] for p in DEMO_PRODUCTS if p['seller_id'] == seller_id]
            seller_orders = []
            for order in demo_orders.values():
                for item in order['items']:
                    if item['product_id'] in seller_products:
                        seller_orders.append(order)
                        break
            return seller_orders
        
        # For Firebase, we need to get all orders and filter
        all_orders = self.get_all_orders()
        seller_products = [p['product_id'] for p in self.get_products_by_seller(seller_id)]
        
        seller_orders = []
        for order in all_orders:
            for item in order['items']:
                if item['product_id'] in seller_products:
                    seller_orders.append(order)
                    break
        return seller_orders
    
    # ============== REVIEW OPERATIONS ==============
    
    def get_reviews_by_product(self, product_id):
        """Get all reviews for a product."""
        if self.demo_mode:
            return [r for r in demo_reviews if r['product_id'] == product_id]
        
        # Fetch without order_by to avoid index requirement
        query = self.db.collection('reviews').where('product_id', '==', product_id).get()
        results = [{'review_id': doc.id, **doc.to_dict()} for doc in query]
        
        # Sort in Python
        results.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        return results
    
    def create_review(self, review_data):
        """Create a new review."""
        review_data['created_at'] = datetime.now().isoformat()
        review_data['is_flagged'] = False
        
        # Check for fake review (same user reviewing same product)
        existing = self.get_reviews_by_product(review_data['product_id'])
        for r in existing:
            if r['user_id'] == review_data['user_id']:
                review_data['is_flagged'] = True
                break
        
        if self.demo_mode:
            review_data['review_id'] = f"rev{len(demo_reviews) + 1:03d}"
            demo_reviews.append(review_data)
            save_db()
            return review_data['review_id']
        
        doc_ref = self.db.collection('reviews').document()
        doc_ref.set(review_data)
        return doc_ref.id
    
    # ============== SEARCH HISTORY (for recommendations) ==============
    
    def add_search_history(self, user_id, query):
        """Add search query to history."""
        entry = {
            'user_id': user_id,
            'query': query,
            'searched_at': datetime.now().isoformat()
        }
        
        if self.demo_mode:
            demo_search_history.append(entry)
            save_db()
            return True
        
        self.db.collection('search_history').add(entry)
        return True
    
    def get_search_history(self, user_id, limit=10):
        """Get user's search history."""
        if self.demo_mode:
            history = [h for h in demo_search_history if h['user_id'] == user_id]
            return history[-limit:]
        
        # Fetch without order_by to avoid index requirement
        query = self.db.collection('search_history').where('user_id', '==', user_id).get()
        results = [doc.to_dict() for doc in query]
        
        # Sort in Python instead of Firestore
        results.sort(key=lambda x: x.get('searched_at', ''), reverse=True)
        return results[:limit]
    
    # ============== CHAT OPERATIONS ==============

    def add_chat_message(self, user_id, message, sender):
        """Add message to chat history."""
        msg_data = {
            'text': message,
            'sender': sender,
            'timestamp': datetime.now().isoformat()
        }
        
        if self.demo_mode:
            if user_id not in demo_chats:
                demo_chats[user_id] = []
            demo_chats[user_id].append(msg_data)
            save_db()
            return True
        
        # Firestore implementation
        chat_ref = self.db.collection('chats').document(user_id)
        doc = chat_ref.get()
        if doc.exists:
            chat_data = doc.to_dict()
            chat_data['messages'].append(msg_data)
            chat_ref.set(chat_data)
        else:
            chat_ref.set({'messages': [msg_data]})
        return True

    def verify_google_token(self, id_token):
        """Verify Google ID token and return user."""
        try:
            auth = get_auth()
            decoded_token = auth.verify_id_token(id_token)
            
            email = decoded_token.get('email')
            if not email:
                return None
                
            name = decoded_token.get('name', email.split('@')[0])
            
            # Check if user exists
            user = self.get_user_by_email(email)
            if not user:
                # Create new social user
                from utils.auth import hash_password
                dummy_pwd = hash_password("GOOGLE_LOGIN_" + email)
                user_data = {
                    'name': name,
                    'email': email,
                    'password': dummy_pwd,
                    'role': 'customer',
                    'phone': '',
                    'address': {}
                }
                self.create_user(user_data)
                user = self.get_user_by_email(email)
                
            return user
        except Exception as e:
            print(f"Token verification failed: {e}")
            return None

    def get_chat_history(self, user_id):
        """Get chat history for a user."""
        if self.demo_mode:
            return demo_chats.get(user_id, [])
        
        doc = self.db.collection('chats').document(user_id).get()
        if doc.exists:
            return doc.to_dict().get('messages', [])
        return []


# Global database instance
db_instance = None

def get_database():
    """Get database instance."""
    global db_instance
    if db_instance is None:
        db_instance = FirebaseDB()
    return db_instance
