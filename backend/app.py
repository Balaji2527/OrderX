"""
OrderX E-commerce Portal - Main Flask Application
Handles all web routes, API endpoints, and context processors.
"""
import os
import io
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_file
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from config import Config
from utils.auth import hash_password, verify_password, login_required, role_required
from utils.firebase_db import get_database
from utils.recommendations import get_recommendations, get_similar_products, check_delivery_delay
from utils.chatbot import detect_intent_texts

# Calculate paths relative to this file (backend/app.py)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'frontend', 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'frontend', 'static')

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
app.config.from_object(Config)

# Initialize database
db = get_database()

# ============== CONTEXT PROCESSORS ==============

@app.context_processor
def inject_globals():
    """Inject global variables into all templates."""
    cart_count = 0
    if 'user_id' in session:
        cart = db.get_cart(session['user_id'])
        cart_count = sum(item['quantity'] for item in cart.get('items', []))
    
    return {
        'cart_count': cart_count,
        'current_user': session.get('name'),
        'current_role': session.get('role'),
        'categories': db.get_categories(),
        'firebase_config': app.config['FIREBASE_CONFIG']
    }

# ============== HOME & GENERAL ROUTES ==============

@app.route('/')
def index():
    """Home page with featured products and recommendations."""
    products = db.get_all_products()[:8]
    recommendations = get_recommendations(session.get('user_id'), limit=8)
    categories = db.get_categories()
    
    return render_template('index.html', 
                         products=products, 
                         recommendations=recommendations,
                         categories=categories)

@app.route('/search')
def search():
    """Search products."""
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    sort = request.args.get('sort', 'relevance')
    
    if query and 'user_id' in session:
        db.add_search_history(session['user_id'], query)
    
    if query:
        products = db.search_products(query)
    elif category:
        products = db.get_all_products(category=category)
    else:
        products = db.get_all_products()
    
    # Apply price filters
    if min_price is not None:
        products = [p for p in products if p['price'] >= min_price]
    if max_price is not None:
        products = [p for p in products if p['price'] <= max_price]
    
    # Sort products
    if sort == 'price_low':
        products.sort(key=lambda x: x['price'])
    elif sort == 'price_high':
        products.sort(key=lambda x: x['price'], reverse=True)
    elif sort == 'rating':
        products.sort(key=lambda x: x.get('rating', 0), reverse=True)
    elif sort == 'newest':
        products.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    
    return render_template('customer/products.html', 
                         products=products, 
                         query=query,
                         category=category,
                         min_price=min_price,
                         max_price=max_price,
                         sort=sort)

@app.route('/chat')
@login_required
def customer_chat():
    """AI Chat Assistant."""
    history = db.get_chat_history(session['user_id'])
    return render_template('customer/chat.html', history=history)

@app.route('/api/chat/history')
@login_required
def chat_history_api():
    """Get chat history json."""
    history = db.get_chat_history(session['user_id'])
    return jsonify({'history': history})

@app.route('/api/chat', methods=['POST'])
@login_required
def chat_api():
    """Handle chat messages."""
    data = request.json
    message = data.get('message', '').strip()
    if not message:
        return jsonify({'error': 'Empty message'}), 400
        
    user_id = session['user_id']
    
    # Save user message
    db.add_chat_message(user_id, message, 'user')
    
    # Generate Bot Response
    response = None
    
    # 1. Try Dialogflow
    df_response = detect_intent_texts(
        app.config.get('DIALOGFLOW_PROJECT_ID'),
        user_id, # Use user_id as session_id
        message,
        'en-US'
    )
    
    if df_response:
        response = df_response
    
    # 2. Fallback to Local Logic (if Dialogflow not configured or failed)
    if not response:
        # Default fallback (if no keywords match)
        response = "I can help you with tracking orders, returns, and Plus membership. Please try asking about those topics! 😊"
        msg_lower = message.lower()
        
        # Keyword Matching
        if 'order' in msg_lower or 'tracking' in msg_lower or 'status' in msg_lower:
            orders = db.get_orders_by_user(user_id)
            if orders:
                latest = orders[0]
                response = f"Your latest order #{latest['order_id']} is currently placed on {latest['order_date'].split('T')[0]}. Status: {latest['status'].replace('_', ' ').title()}."
            else:
                response = "I couldn't find any recent orders for you. Start shopping to place one!"
        
        elif 'return' in msg_lower or 'refund' in msg_lower:
            response = "You can return products within 7 days of delivery. Go to 'My Orders' > 'View Details' to initiate a return."
            
        elif 'plus' in msg_lower or 'membership' in msg_lower:
            response = "OrderX Plus gives you Free Delivery on all orders and Early Access to sales. Join for just ₹999/year!"
            
        elif 'hello' in msg_lower or 'hi' in msg_lower or 'hey' in msg_lower:
            response = "Hello there! 👋 I'm your OrderX Assistant. Ask me about your orders or returns!"
            
        elif 'shipping' in msg_lower or 'delivery' in msg_lower:
            response = "We typically deliver within 3-5 business days. OrderX Plus members get faster delivery!"
            
        elif 'payment' in msg_lower or 'pay' in msg_lower:
            response = "We accept Credit/Debit Cards, UPI, and Cash on Delivery (COD)."
            
        elif 'contact' in msg_lower or 'support' in msg_lower or 'help' in msg_lower:
            response = "You can reach our human support team at support@orderx.com or call +91-9876543210 (9 AM - 6 PM)."
            
    # Save bot response
    db.add_chat_message(user_id, response, 'bot')
    
    return jsonify({'response': response, 'status': 'success'})

@app.route('/plus')
def orderx_plus():
    """OrderX Plus Membership Page."""
    return render_template('plus.html')

@app.route('/help')
def help_center():
    """Help Center Page."""
    return render_template('help.html')

# ============== AUTHENTICATION ROUTES ==============

@app.route('/login')
def login():
    """Role selector landing page."""
    return render_template('auth/login.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login."""
    if request.method == 'POST':
        email = request.form.get('email', '').lower()
        password = request.form.get('password', '')
        
        user = db.get_user_by_email(email)
        
        if user and user['role'] == 'admin' and verify_password(password, user['password']):
            session['user_id'] = user['user_id']
            session['name'] = user['name']
            session['email'] = user['email']
            session['role'] = user['role']
            
            flash(f'Welcome back, {user["name"]}!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid admin credentials.', 'danger')
    
    return render_template('auth/admin_login.html')

@app.route('/seller/login', methods=['GET', 'POST'])
def seller_login():
    """Seller login."""
    if request.method == 'POST':
        email = request.form.get('email', '').lower()
        password = request.form.get('password', '')
        
        user = db.get_user_by_email(email)
        
        if user and user['role'] == 'seller' and verify_password(password, user['password']):
            session['user_id'] = user['user_id']
            session['name'] = user['name']
            session['email'] = user['email']
            session['role'] = user['role']
            
            flash(f'Welcome back, {user["name"]}!', 'success')
            return redirect(url_for('seller_dashboard'))
        else:
            flash('Invalid seller credentials.', 'danger')
    
    return render_template('auth/seller_login.html')

@app.route('/customer/login', methods=['GET', 'POST'])
def customer_login():
    """Customer login."""
    if request.method == 'POST':
        email = request.form.get('email', '').lower()
        password = request.form.get('password', '')
        
        user = db.get_user_by_email(email)
        
        if user and user['role'] == 'customer' and verify_password(password, user['password']):
            session['user_id'] = user['user_id']
            session['name'] = user['name']
            session['email'] = user['email']
            session['role'] = user['role']
            
            flash(f'Welcome back, {user["name"]}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid customer credentials.', 'danger')
    
    return render_template('auth/customer_login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Redirect to role selector."""
    return redirect(url_for('login'))

@app.route('/seller/register', methods=['GET', 'POST'])
def seller_register():
    """Seller registration."""
    if request.method == 'POST':
        name = request.form.get('name', '')
        email = request.form.get('email', '').lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        phone = request.form.get('phone', '')
        
        # Validation
        if not name or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('auth/seller_register.html')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/seller_register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('auth/seller_register.html')
        
        # Check if email exists
        if db.get_user_by_email(email):
            flash('Email already registered.', 'danger')
            return render_template('auth/seller_register.html')
        
        # Create seller
        user_data = {
            'name': name,
            'email': email,
            'password': hash_password(password),
            'role': 'seller',
            'phone': phone,
            'address': {}
        }
        
        user_id = db.create_user(user_data)
        
        # Auto login
        session['user_id'] = user_id
        session['name'] = name
        session['email'] = email
        session['role'] = 'seller'
        
        flash('Registration successful! Welcome to OrderX Seller Portal.', 'success')
        return redirect(url_for('seller_dashboard'))
    
    return render_template('auth/seller_register.html')

@app.route('/customer/register', methods=['GET', 'POST'])
def customer_register():
    """Customer registration."""
    if request.method == 'POST':
        name = request.form.get('name', '')
        email = request.form.get('email', '').lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        phone = request.form.get('phone', '')
        
        # Validation
        if not name or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('auth/customer_register.html')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/customer_register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('auth/customer_register.html')
        
        # Check if email exists
        if db.get_user_by_email(email):
            flash('Email already registered.', 'danger')
            return render_template('auth/customer_register.html')
        
        # Create customer
        user_data = {
            'name': name,
            'email': email,
            'password': hash_password(password),
            'role': 'customer',
            'phone': phone,
            'address': {}
        }
        
        user_id = db.create_user(user_data)
        
        # Auto login
        session['user_id'] = user_id
        session['name'] = name
        session['email'] = email
        session['role'] = 'customer'
        
        flash('Registration successful! Welcome to OrderX.', 'success')
        return redirect(url_for('index'))
    
    return render_template('auth/customer_register.html')

@app.route('/logout')
def logout():
    """User logout."""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/api/auth/google', methods=['POST'])
def google_auth():
    """Handle Google Sign-In."""
    token = request.json.get('token')
    role = request.json.get('role', 'customer')  # Get role from request
    
    if not token:
        return jsonify({'success': False, 'error': 'No token provided'}), 400
    
    user = db.verify_google_token(token)
    if user:
        # Switch role based on the login portal used
        # This allows users to switch between Admin, Seller, and Customer using the same Google account
        current_role = user.get('role')
        
        if current_role != role and role in ['customer', 'seller', 'admin']:
            if db.update_user_role(user['user_id'], role):
                user['role'] = role # Update local object
        
        # Create user session
        session['user_id'] = user['user_id']
        session['role'] = user.get('role', 'customer')
        session['name'] = user.get('name', 'User')
        session.permanent = True
        
        # Redirect based on role
        if user['role'] == 'admin':
            redirect_url = url_for('admin_dashboard')
        elif user['role'] == 'seller':
            redirect_url = url_for('seller_dashboard')
        else:
            redirect_url = url_for('index')
            
        return jsonify({'success': True, 'redirect': redirect_url})
    
    return jsonify({'success': False, 'error': 'Invalid token or verification failed'}), 401

# ============== PRODUCT ROUTES ==============

@app.route('/products')
def products():
    """All products page."""
    category = request.args.get('category', '')
    
    if category:
        products = db.get_all_products(category=category)
    else:
        products = db.get_all_products()
    
    return render_template('customer/products.html', products=products, category=category)

@app.route('/product/<product_id>')
def product_detail(product_id):
    """Product detail page."""
    product = db.get_product_by_id(product_id)
    
    if not product:
        flash('Product not found.', 'danger')
        return redirect(url_for('products'))
    
    reviews = db.get_reviews_by_product(product_id)
    similar_products = get_similar_products(product_id, limit=4)
    
    return render_template('customer/product_detail.html', 
                         product=product, 
                         reviews=reviews,
                         similar_products=similar_products)

# ============== CART ROUTES ==============

@app.route('/cart')
@login_required
def cart():
    """Shopping cart page."""
    cart_data = db.get_cart(session['user_id'])
    items = cart_data.get('items', [])
    
    # Calculate totals
    subtotal = sum(item['price'] * item['quantity'] for item in items)
    shipping = 0 if subtotal >= 500 else 50
    total = subtotal + shipping
    
    return render_template('customer/cart.html', 
                         items=items, 
                         subtotal=subtotal,
                         shipping=shipping,
                         total=total)

@app.route('/cart/add/<product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    """Add product to cart."""
    quantity = request.form.get('quantity', 1, type=int)
    
    if db.add_to_cart(session['user_id'], product_id, quantity):
        if request.form.get('buy_now'):
            return redirect(url_for('cart'))
        flash('Product added to cart!', 'success')
    else:
        flash('Failed to add product to cart.', 'danger')
    
    # Return to referring page or product page
    return redirect(request.referrer or url_for('product_detail', product_id=product_id))

@app.route('/cart/update/<product_id>', methods=['POST'])
@login_required
def update_cart(product_id):
    """Update cart item quantity."""
    quantity = request.form.get('quantity', 1, type=int)
    
    db.update_cart_quantity(session['user_id'], product_id, quantity)
    flash('Cart updated.', 'success')
    return redirect(url_for('cart'))

@app.route('/cart/remove/<product_id>', methods=['POST'])
@login_required
def remove_from_cart(product_id):
    """Remove product from cart."""
    db.update_cart_quantity(session['user_id'], product_id, 0)
    flash('Product removed from cart.', 'success')
    return redirect(url_for('cart'))

# ============== WISHLIST ROUTES ==============

@app.route('/wishlist')
@login_required
def wishlist():
    """Wishlist page."""
    products = db.get_wishlist(session['user_id'])
    return render_template('customer/wishlist.html', products=products)

@app.route('/wishlist/add/<product_id>', methods=['POST'])
@login_required
def add_to_wishlist(product_id):
    """Add product to wishlist."""
    db.add_to_wishlist(session['user_id'], product_id)
    flash('Product added to wishlist!', 'success')
    return redirect(request.referrer or url_for('product_detail', product_id=product_id))

@app.route('/wishlist/remove/<product_id>', methods=['POST'])
@login_required
def remove_from_wishlist(product_id):
    """Remove product from wishlist."""
    db.remove_from_wishlist(session['user_id'], product_id)
    flash('Product removed from wishlist.', 'success')
    return redirect(url_for('wishlist'))

# ============== CHECKOUT & ORDER ROUTES ==============

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Checkout page."""
    cart_data = db.get_cart(session['user_id'])
    items = cart_data.get('items', [])
    
    if not items:
        flash('Your cart is empty.', 'warning')
        return redirect(url_for('cart'))
    
    subtotal = sum(item['price'] * item['quantity'] for item in items)
    shipping = 0 if subtotal >= 500 else 50
    total = subtotal + shipping
    
    if request.method == 'POST':
        # Get shipping address
        address = {
            'street': request.form.get('street', ''),
            'city': request.form.get('city', ''),
            'state': request.form.get('state', ''),
            'pincode': request.form.get('pincode', '')
        }
        
        payment_method = request.form.get('payment_method', 'cod')
        
        # Create order
        order_data = {
            'user_id': session['user_id'],
            'user_name': session['name'],
            'items': items,
            'total_price': total,
            'status': 'placed',
            'payment_method': payment_method,
            'shipping_address': address
        }
        
        order_id = db.create_order(order_data)
        
        # Clear cart
        db.clear_cart(session['user_id'])
        
        # Update stock (in a real app)
        for item in items:
            product = db.get_product_by_id(item['product_id'])
            if product:
                new_stock = max(0, product['stock'] - item['quantity'])
                db.update_product(item['product_id'], {'stock': new_stock})
        
        flash(f'Order placed successfully! Order ID: {order_id}', 'success')
        return redirect(url_for('order_detail', order_id=order_id))
    
    user = db.get_user_by_id(session['user_id'])
    
    return render_template('customer/checkout.html', 
                         items=items, 
                         subtotal=subtotal,
                         shipping=shipping,
                         total=total,
                         user=user)

@app.route('/orders')
@login_required
def orders():
    """Order history page."""
    user_orders = db.get_orders_by_user(session['user_id'])
    return render_template('customer/orders.html', orders=user_orders)

@app.route('/order/<order_id>')
@login_required
def order_detail(order_id):
    """Order detail page with tracking."""
    order = db.get_order_by_id(order_id)
    
    if not order:
        flash('Order not found.', 'danger')
        return redirect(url_for('orders'))
    
    # Check if user owns this order (or is admin)
    if order['user_id'] != session['user_id'] and session.get('role') != 'admin':
        flash('You do not have permission to view this order.', 'danger')
        return redirect(url_for('orders'))
    
    # Check for delay
    delay_info = check_delivery_delay(order)
    
    return render_template('customer/order_tracking.html', 
                         order=order,
                         delay_info=delay_info)

@app.route('/order/<order_id>/invoice')
@login_required
def download_invoice(order_id):
    """Download order invoice as PDF."""
    order = db.get_order_by_id(order_id)
    
    if not order:
        flash('Order not found.', 'danger')
        return redirect(url_for('orders'))
    
    # Check if user owns this order (or is admin)
    if order['user_id'] != session['user_id'] and session.get('role') != 'admin':
        flash('You do not have permission to download this invoice.', 'danger')
        return redirect(url_for('orders'))
    
    # Generate PDF
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Header
    p.setFont("Helvetica-Bold", 20)
    p.drawCentredString(width/2, height - 50, "ORDERX - INVOICE")
    
    p.setFont("Helvetica", 10)
    p.drawString(50, height - 80, f"Order ID: {order['order_id']}")
    
    # Handle both datetime and string dates
    order_date = order.get('order_date')
    if isinstance(order_date, datetime):
        date_str = order_date.strftime('%d %b %Y %H:%M')
    else:
        date_str = str(order_date)[:16]
        
    p.drawString(50, height - 95, f"Date: {date_str}")
    p.drawString(50, height - 110, f"Customer: {order.get('user_name', 'N/A')}")
    
    # Shipping Address
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, height - 140, "Shipping Address:")
    p.setFont("Helvetica", 10)
    addr = order.get('shipping_address', {})
    p.drawString(50, height - 155, f"{addr.get('street', '')}")
    p.drawString(50, height - 170, f"{addr.get('city', '')}, {addr.get('state', '')} - {addr.get('pincode', '')}")
    
    # Items Table Header
    p.line(50, height - 190, width - 50, height - 190)
    p.setFont("Helvetica-Bold", 10)
    p.drawString(50, height - 205, "Product Name")
    p.drawString(350, height - 205, "Qty")
    p.drawString(400, height - 205, "Unit Price")
    p.drawString(480, height - 205, "Total")
    p.line(50, height - 210, width - 50, height - 210)
    
    # Items
    y = height - 230
    p.setFont("Helvetica", 10)
    for item in order.get('items', []):
        # Truncate long names
        name = item.get('name', 'Product')
        if len(name) > 45:
            name = name[:42] + "..."
            
        p.drawString(50, y, name)
        p.drawString(350, y, str(item.get('quantity', 1)))
        p.drawString(400, y, f"Rs {item.get('price', 0):.2f}")
        p.drawString(480, y, f"Rs {(item.get('price', 0) * item.get('quantity', 1)):.2f}")
        y -= 20
        
        # New page if content exceeds height
        if y < 100:
            p.showPage()
            y = height - 50
            p.setFont("Helvetica", 10)
            
    # Totals
    y -= 10
    p.line(50, y+15, width - 50, y+15)
    p.setFont("Helvetica-Bold", 12)
    p.drawString(350, y - 5, "Grand Total:")
    p.drawString(480, y - 5, f"Rs {order.get('total_price', 0):.2f}")
    
    # Footer
    p.setFont("Helvetica-Oblique", 8)
    p.drawCentredString(width/2, 30, "Thank you for shopping with OrderX!")
    
    p.showPage()
    p.save()
    
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"Invoice_{order_id}.pdf", mimetype='application/pdf')

@app.route('/order/<order_id>/reorder', methods=['POST'])
@login_required
def reorder(order_id):
    """One-click reorder - add all items from a past order to cart."""
    order = db.get_order_by_id(order_id)
    
    if not order or order['user_id'] != session['user_id']:
        flash('Order not found.', 'danger')
        return redirect(url_for('orders'))
    
    added_count = 0
    out_of_stock = []
    
    for item in order['items']:
        product = db.get_product_by_id(item['product_id'])
        if product and product['stock'] > 0:
            quantity = min(item['quantity'], product['stock'])
            db.add_to_cart(session['user_id'], item['product_id'], quantity)
            added_count += 1
        else:
            out_of_stock.append(item['name'])
    
    if added_count > 0:
        flash(f'{added_count} item(s) added to cart!', 'success')
    
    if out_of_stock:
        flash(f'Some items are out of stock: {", ".join(out_of_stock)}', 'warning')
    
    return redirect(url_for('cart'))

@app.route('/order/<order_id>/cancel', methods=['POST'])
@login_required
def cancel_order(order_id):
    """Cancel an order (only if not shipped yet)."""
    order = db.get_order_by_id(order_id)
    
    if not order or order['user_id'] != session['user_id']:
        flash('Order not found.', 'danger')
        return redirect(url_for('orders'))
    
    if order['status'] in ['shipped', 'out_for_delivery', 'delivered']:
        flash('Cannot cancel order after shipping.', 'danger')
        return redirect(url_for('order_detail', order_id=order_id))
    
    db.update_order_status(order_id, 'cancelled', notes='Cancelled by customer')
    flash('Order cancelled successfully.', 'success')
    return redirect(url_for('orders'))

# ============== REVIEW ROUTES ==============

@app.route('/product/<product_id>/review', methods=['POST'])
@login_required
def add_review(product_id):
    """Add a product review."""
    rating = request.form.get('rating', type=int)
    comment = request.form.get('comment', '')
    
    if not rating or rating < 1 or rating > 5:
        flash('Please provide a valid rating (1-5).', 'danger')
        return redirect(url_for('product_detail', product_id=product_id))
    
    review_data = {
        'product_id': product_id,
        'user_id': session['user_id'],
        'user_name': session['name'],
        'rating': rating,
        'comment': comment
    }
    
    db.create_review(review_data)
    flash('Review submitted successfully!', 'success')
    return redirect(url_for('product_detail', product_id=product_id))

# ============== SELLER ROUTES ==============

@app.route('/seller')
@login_required
@role_required('seller')
def seller_dashboard():
    """Seller dashboard."""
    products = db.get_products_by_seller(session['user_id'])
    orders = db.get_orders_by_seller(session['user_id'])
    
    # Calculate stats
    total_products = len(products)
    total_orders = len(orders)
    total_revenue = sum(order['total_price'] for order in orders)
    pending_orders = len([o for o in orders if o['status'] in ['placed', 'packed']])
    
    return render_template('seller/dashboard.html',
                         products=products,
                         orders=orders[:5],
                         stats={
                             'total_products': total_products,
                             'total_orders': total_orders,
                             'total_revenue': total_revenue,
                             'pending_orders': pending_orders
                         })

@app.route('/seller/products')
@login_required
@role_required('seller')
def seller_products():
    """Seller products page."""
    products = db.get_products_by_seller(session['user_id'])
    return render_template('seller/products.html', products=products)

@app.route('/seller/products/add', methods=['GET', 'POST'])
@login_required
@role_required('seller')
def add_product():
    """Add new product."""
    if request.method == 'POST':
        product_data = {
            'name': request.form.get('name', ''),
            'description': request.form.get('description', ''),
            'price': float(request.form.get('price', 0)),
            'stock': int(request.form.get('stock', 0)),
            'category': request.form.get('category', ''),
            'brand': request.form.get('brand', ''),
            'images': [request.form.get('image_url', '/static/images/products/default.jpg')],
            'seller_id': session['user_id'],
            'seller_name': session['name']
        }
        
        product_id = db.create_product(product_data)
        flash('Product added successfully! Waiting for admin approval.', 'success')
        return redirect(url_for('seller_products'))
    
    return render_template('seller/add_product.html')

@app.route('/seller/orders')
@login_required
@role_required('seller')
def seller_orders():
    """Seller orders page."""
    orders = db.get_orders_by_seller(session['user_id'])
    return render_template('seller/orders.html', orders=orders)

@app.route('/seller/order/<order_id>/update', methods=['POST'])
@login_required
@role_required('seller')
def update_order_status_seller(order_id):
    """Update order status (seller)."""
    new_status = request.form.get('status', '')
    location = request.form.get('location', 'Warehouse')
    notes = request.form.get('notes', '')
    
    if new_status in ['packed', 'shipped']:
        db.update_order_status(order_id, new_status, location, notes)
        flash(f'Order status updated to {new_status}.', 'success')
    else:
        flash('Invalid status update.', 'danger')
    
    return redirect(url_for('seller_orders'))

@app.route('/seller/analytics')
@login_required
@role_required('seller')
def seller_analytics():
    """Seller analytics page."""
    products = db.get_products_by_seller(session['user_id'])
    orders = db.get_orders_by_seller(session['user_id'])
    
    # Calculate analytics
    product_sales = {}
    for order in orders:
        for item in order['items']:
            pid = item['product_id']
            if pid not in product_sales:
                product_sales[pid] = {'name': item['name'], 'quantity': 0, 'revenue': 0}
            product_sales[pid]['quantity'] += item['quantity']
            product_sales[pid]['revenue'] += item['price'] * item['quantity']
    
    return render_template('seller/analytics.html',
                         products=products,
                         orders=orders,
                         product_sales=product_sales)

# ============== ADMIN ROUTES ==============

@app.route('/admin')
@login_required
@role_required('admin')
def admin_dashboard():
    """Admin dashboard."""
    users = db.get_all_users()
    products = db.get_all_products(approved_only=False)
    orders = db.get_all_orders()
    
    stats = {
        'total_users': len(users),
        'total_customers': len([u for u in users if u['role'] == 'customer']),
        'total_sellers': len([u for u in users if u['role'] == 'seller']),
        'total_products': len(products),
        'pending_approval': len([p for p in products if not p['is_approved']]),
        'total_orders': len(orders),
        'total_revenue': sum(o['total_price'] for o in orders)
    }
    
    return render_template('admin/dashboard.html',
                         users=users[:10],
                         products=products[:10],
                         orders=orders[:10],
                         stats=stats)

@app.route('/admin/users')
@login_required
@role_required('admin')
def admin_users():
    """Admin users management."""
    users = db.get_all_users()
    return render_template('admin/users.html', users=users)

@app.route('/admin/products')
@login_required
@role_required('admin')
def admin_products():
    """Admin products management."""
    products = db.get_all_products(approved_only=False)
    return render_template('admin/products.html', products=products)

@app.route('/admin/product/<product_id>/approve', methods=['POST'])
@login_required
@role_required('admin')
def approve_product(product_id):
    """Approve a product."""
    db.update_product(product_id, {'is_approved': True})
    flash('Product approved!', 'success')
    return redirect(url_for('admin_products'))

@app.route('/admin/product/<product_id>/reject', methods=['POST'])
@login_required
@role_required('admin')
def reject_product(product_id):
    """Reject a product."""
    db.update_product(product_id, {'is_approved': False})
    flash('Product rejected.', 'warning')
    return redirect(url_for('admin_products'))

@app.route('/admin/orders')
@login_required
@role_required('admin')
def admin_orders():
    """Admin orders management."""
    orders = db.get_all_orders()
    return render_template('admin/orders.html', orders=orders)

@app.route('/admin/order/<order_id>/update', methods=['POST'])
@login_required
@role_required('admin')
def update_order_status_admin(order_id):
    """Update order status (admin)."""
    new_status = request.form.get('status', '')
    location = request.form.get('location', '')
    notes = request.form.get('notes', '')
    
    if new_status:
        db.update_order_status(order_id, new_status, location, notes)
        flash(f'Order status updated to {new_status}.', 'success')
    
    return redirect(url_for('admin_orders'))

@app.route('/admin/reports')
@login_required
@role_required('admin')
def admin_reports():
    """Admin reports page."""
    users = db.get_all_users()
    products = db.get_all_products(approved_only=False)
    orders = db.get_all_orders()
    
    # Generate report data
    report = {
        'users': {
            'total': len(users),
            'by_role': {
                'customer': len([u for u in users if u['role'] == 'customer']),
                'seller': len([u for u in users if u['role'] == 'seller']),
                'admin': len([u for u in users if u['role'] == 'admin'])
            }
        },
        'products': {
            'total': len(products),
            'approved': len([p for p in products if p['is_approved']]),
            'pending': len([p for p in products if not p['is_approved']]),
            'by_category': {}
        },
        'orders': {
            'total': len(orders),
            'revenue': sum(o['total_price'] for o in orders),
            'by_status': {}
        }
    }
    
    # Products by category
    for p in products:
        cat = p.get('category', 'Other')
        report['products']['by_category'][cat] = report['products']['by_category'].get(cat, 0) + 1
    
    # Orders by status
    for o in orders:
        status = o.get('status', 'unknown')
        report['orders']['by_status'][status] = report['orders']['by_status'].get(status, 0) + 1
    
    return render_template('admin/reports.html', report=report)

# ============== API ROUTES (for AJAX) ==============

@app.route('/api/cart/add', methods=['POST'])
@login_required
def api_add_to_cart():
    """API endpoint to add to cart."""
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = data.get('quantity', 1)
    
    if db.add_to_cart(session['user_id'], product_id, quantity):
        cart = db.get_cart(session['user_id'])
        cart_count = sum(item['quantity'] for item in cart.get('items', []))
        return jsonify({'success': True, 'cart_count': cart_count})
    
    return jsonify({'success': False}), 400

@app.route('/api/search')
def api_search():
    """API endpoint for search suggestions."""
    query = request.args.get('q', '')
    if len(query) < 2:
        return jsonify([])
    
    products = db.search_products(query)
    results = [{'id': p['product_id'], 'name': p['name'], 'price': p['price']} for p in products[:5]]
    return jsonify(results)

# ============== ERROR HANDLERS ==============

@app.errorhandler(404)
def page_not_found(_):
    """404 error handler."""
    return render_template('error.html', error_code=404, message='Page not found'), 404

@app.errorhandler(500)
def internal_error(_):
    """500 error handler."""
    return render_template('error.html', error_code=500, message='Something went wrong'), 500

# ============== RUN APP ==============

if __name__ == '__main__':
    print("🚀 Starting OrderX E-commerce Portal...")
    print("📦 Demo mode: Firebase credentials not required for testing")
    print("🌐 Visit: http://127.0.0.1:5000")
    print("\n📧 Demo Accounts:")
    print("   Admin: admin@orderx.com / admin123")
    print("   Seller: seller@orderx.com / seller123")
    print("   Customer: customer@orderx.com / customer123")
    
    # Only enable debug mode for local development
    is_production = os.environ.get('VERCEL_ENV') == 'production'
    app.run(debug=not is_production, port=5000)

# Vercel serverless function handler
# This allows Vercel to import and use the Flask app
app = app
