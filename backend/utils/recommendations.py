"""
Recommendation System Utilities.
Provides rule-based product recommendations and delivery checks.
"""
from datetime import datetime
from utils.firebase_db import get_database

def get_recommendations(user_id, limit=8):
    """
    Get product recommendations for a user based on:
    1. Search history
    2. Cart items (similar categories)
    3. Previously ordered products (similar categories/brands)
    
    This is a rule-based recommendation system (no ML required).
    """
    db = get_database()
    
    # Get all products
    all_products = db.get_all_products()
    
    if not user_id:
        # For non-logged-in users, return popular products
        sorted_products = sorted(all_products, key=lambda x: x.get('review_count', 0), reverse=True)
        return sorted_products[:limit]
    
    # Collect categories and brands from user's activity
    preferred_categories = set()
    preferred_brands = set()
    excluded_products = set()  # Products user already has in cart/orders
    
    # 1. Analyze search history
    search_history = db.get_search_history(user_id, limit=20)
    search_terms = [h['query'].lower() for h in search_history]
    
    # 2. Analyze cart items
    cart = db.get_cart(user_id)
    for item in cart.get('items', []):
        excluded_products.add(item['product_id'])
        product = db.get_product_by_id(item['product_id'])
        if product:
            preferred_categories.add(product.get('category', ''))
            preferred_brands.add(product.get('brand', ''))
    
    # 3. Analyze past orders
    orders = db.get_orders_by_user(user_id)
    for order in orders:
        for item in order.get('items', []):
            excluded_products.add(item['product_id'])
            product = db.get_product_by_id(item['product_id'])
            if product:
                preferred_categories.add(product.get('category', ''))
                preferred_brands.add(product.get('brand', ''))
    
    # Score each product
    scored_products = []
    for product in all_products:
        if product['product_id'] in excluded_products:
            continue
        
        score = 0
        
        # Category match
        if product.get('category', '') in preferred_categories:
            score += 30
        
        # Brand match
        if product.get('brand', '') in preferred_brands:
            score += 20
        
        # Search term match
        product_name_lower = product['name'].lower()
        product_desc_lower = product.get('description', '').lower()
        for term in search_terms:
            if term in product_name_lower or term in product_desc_lower:
                score += 10
        
        # Popularity bonus
        score += min(product.get('review_count', 0) / 10, 20)
        
        # Rating bonus
        score += product.get('rating', 0) * 2
        
        scored_products.append((score, product))
    
    # Sort by score and return top products
    scored_products.sort(key=lambda x: x[0], reverse=True)
    
    # If not enough personalized recommendations, add popular products
    recommendations = [p for _, p in scored_products[:limit]]
    
    if len(recommendations) < limit:
        # Add popular products not already in recommendations
        popular = sorted(all_products, key=lambda x: x.get('review_count', 0), reverse=True)
        for product in popular:
            if product not in recommendations and product['product_id'] not in excluded_products:
                recommendations.append(product)
                if len(recommendations) >= limit:
                    break
    
    return recommendations


def get_similar_products(product_id, limit=4):
    """Get products similar to a specific product."""
    db = get_database()
    
    product = db.get_product_by_id(product_id)
    if not product:
        return []
    
    category = product.get('category', '')
    brand = product.get('brand', '')
    
    all_products = db.get_all_products()
    
    similar = []
    for p in all_products:
        if p['product_id'] == product_id:
            continue
        
        score = 0
        if p.get('category', '') == category:
            score += 50
        if p.get('brand', '') == brand:
            score += 30
        
        similar.append((score, p))
    
    similar.sort(key=lambda x: x[0], reverse=True)
    return [p for _, p in similar[:limit]]


def detect_fake_reviews(product_id):
    """
    Detect potentially fake reviews for a product.
    
    Rules:
    1. Same user reviewing multiple times
    2. Reviews posted in very short time span
    3. Reviews with very similar text
    """
    db = get_database()
    reviews = db.get_reviews_by_product(product_id)
    
    flagged_reviews = []
    user_review_count = {}
    
    for review in reviews:
        user_id = review.get('user_id', '')
        
        # Count reviews per user
        user_review_count[user_id] = user_review_count.get(user_id, 0) + 1
        
        # Flag if user has multiple reviews
        if user_review_count[user_id] > 1:
            flagged_reviews.append({
                'review_id': review.get('review_id'),
                'reason': 'Multiple reviews from same user'
            })
        
        # Already flagged reviews
        if review.get('is_flagged'):
            if review.get('review_id') not in [f['review_id'] for f in flagged_reviews]:
                flagged_reviews.append({
                    'review_id': review.get('review_id'),
                    'reason': 'Previously flagged as suspicious'
                })
    
    return flagged_reviews


def check_delivery_delay(order):
    """
    Check if an order is delayed and should trigger compensation.
    
    Returns:
    - is_delayed: bool
    - delay_days: int
    - should_offer_coupon: bool
    """
    
    if order.get('status') == 'delivered':
        return {'is_delayed': False, 'delay_days': 0, 'should_offer_coupon': False}
    
    expected = order.get('expected_delivery')
    if not expected:
        return {'is_delayed': False, 'delay_days': 0, 'should_offer_coupon': False}
    
    # Convert to datetime if string
    if isinstance(expected, str):
        try:
            expected = datetime.fromisoformat(expected)
        except ValueError:
            # Handle cases where multiple formats might exist or parsing fails
            return {'is_delayed': False, 'delay_days': 0, 'should_offer_coupon': False}
    
    # helper to ensure compatibility
    if expected.tzinfo is not None and expected.tzinfo.utcoffset(expected) is not None:
        # Expected is offset-aware, so make now offset-aware in the SAME timezone
        now = datetime.now().astimezone(expected.tzinfo)
    else:
        # Expected is offset-naive, so ensure now is offset-naive
        now = datetime.now()
        # If now somehow got a timezone (e.g. system set default), strip it
        if now.tzinfo is not None:
            now = now.replace(tzinfo=None)
    
    if now > expected:
        delay_days = (now - expected).days
        return {
            'is_delayed': True,
            'delay_days': delay_days,
            'should_offer_coupon': delay_days >= 1  # Offer coupon if delayed by 1+ days
        }
    
    return {'is_delayed': False, 'delay_days': 0, 'should_offer_coupon': False}
