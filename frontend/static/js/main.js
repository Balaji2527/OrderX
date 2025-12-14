/**
 * OrderX E-commerce Portal - Main JavaScript
 * Handles cart operations, AJAX requests, form validation, and dynamic UI
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize components
    initSearchAutocomplete();
    initQuantityControls();
    initFormValidation();
    initAlertDismiss();
    initAnimations();
});

/**
 * Search Autocomplete
 */
function initSearchAutocomplete() {
    const searchInput = document.querySelector('.search-box input');
    if (!searchInput) return;

    let timeout = null;
    const resultsContainer = document.createElement('div');
    resultsContainer.className = 'search-results';
    resultsContainer.style.cssText = `
        position: absolute;
        top: 100%;
        left: 0;
        right: 0;
        background: white;
        border-radius: 0.5rem;
        box-shadow: 0 10px 25px rgba(0,0,0,0.15);
        z-index: 1000;
        max-height: 300px;
        overflow-y: auto;
        display: none;
    `;
    searchInput.parentElement.appendChild(resultsContainer);

    searchInput.addEventListener('input', function() {
        clearTimeout(timeout);
        const query = this.value.trim();
        
        if (query.length < 2) {
            resultsContainer.style.display = 'none';
            return;
        }

        timeout = setTimeout(async () => {
            try {
                const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
                const results = await response.json();
                
                if (results.length > 0) {
                    resultsContainer.innerHTML = results.map(item => `
                        <a href="/product/${item.id}" class="search-result-item" style="
                            display: flex;
                            align-items: center;
                            justify-content: space-between;
                            padding: 0.75rem 1rem;
                            border-bottom: 1px solid #f1f5f9;
                            text-decoration: none;
                            color: #334155;
                            transition: background 0.15s;
                        ">
                            <span>${item.name}</span>
                            <span style="color: #FF6B00; font-weight: 600;">₹${item.price.toFixed(2)}</span>
                        </a>
                    `).join('');
                    resultsContainer.style.display = 'block';
                    
                    // Add hover effects
                    resultsContainer.querySelectorAll('.search-result-item').forEach(item => {
                        item.addEventListener('mouseenter', () => item.style.background = '#f8fafc');
                        item.addEventListener('mouseleave', () => item.style.background = 'white');
                    });
                } else {
                    resultsContainer.style.display = 'none';
                }
            } catch (error) {
                console.error('Search error:', error);
            }
        }, 300);
    });

    // Hide results when clicking outside
    document.addEventListener('click', function(e) {
        if (!searchInput.parentElement.contains(e.target)) {
            resultsContainer.style.display = 'none';
        }
    });
}

/**
 * Quantity Controls
 */
function initQuantityControls() {
    document.querySelectorAll('.quantity-control').forEach(control => {
        const input = control.querySelector('input');
        const decreaseBtn = control.querySelector('button:first-child');
        const increaseBtn = control.querySelector('button:last-child');

        if (decreaseBtn && !decreaseBtn.hasAttribute('data-init')) {
            decreaseBtn.setAttribute('data-init', 'true');
            decreaseBtn.addEventListener('click', () => {
                const currentValue = parseInt(input.value) || 1;
                if (currentValue > 1) {
                    input.value = currentValue - 1;
                    input.dispatchEvent(new Event('change', { bubbles: true }));
                }
            });
        }

        if (increaseBtn && !increaseBtn.hasAttribute('data-init')) {
            increaseBtn.setAttribute('data-init', 'true');
            increaseBtn.addEventListener('click', () => {
                const currentValue = parseInt(input.value) || 1;
                const max = parseInt(input.max) || 99;
                if (currentValue < max) {
                    input.value = currentValue + 1;
                    input.dispatchEvent(new Event('change', { bubbles: true }));
                }
            });
        }
    });
}

/**
 * Form Validation
 */
function initFormValidation() {
    // Password confirmation
    const confirmPassword = document.getElementById('confirm_password');
    const password = document.getElementById('password');
    
    if (confirmPassword && password) {
        confirmPassword.addEventListener('input', function() {
            if (this.value !== password.value) {
                this.setCustomValidity('Passwords do not match');
            } else {
                this.setCustomValidity('');
            }
        });
    }

    // PIN code validation
    const pincode = document.getElementById('pincode');
    if (pincode) {
        pincode.addEventListener('input', function() {
            this.value = this.value.replace(/[^0-9]/g, '').slice(0, 6);
        });
    }

    // Phone number validation
    const phone = document.getElementById('phone');
    if (phone) {
        phone.addEventListener('input', function() {
            this.value = this.value.replace(/[^0-9+\-\s]/g, '');
        });
    }
}

/**
 * Alert Auto-dismiss
 */
function initAlertDismiss() {
    document.querySelectorAll('.alert').forEach(alert => {
        setTimeout(() => {
            if (alert.classList.contains('show')) {
                alert.classList.remove('show');
                setTimeout(() => alert.remove(), 150);
            }
        }, 5000);
    });
}

/**
 * Scroll Animations
 */
function initAnimations() {
    const animatedElements = document.querySelectorAll('.fade-in, .slide-in-left, .slide-in-right');
    
    if ('IntersectionObserver' in window) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.animationPlayState = 'running';
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1 });

        animatedElements.forEach(el => {
            el.style.animationPlayState = 'paused';
            observer.observe(el);
        });
    }
}

/**
 * Add to Cart via AJAX
 */
async function addToCart(productId, quantity = 1) {
    try {
        const response = await fetch('/api/cart/add', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ product_id: productId, quantity: quantity })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Update cart badge
            const cartBadge = document.querySelector('.cart-badge .badge');
            if (cartBadge) {
                cartBadge.textContent = data.cart_count;
            } else {
                const cartLink = document.querySelector('.cart-badge');
                if (cartLink) {
                    const badge = document.createElement('span');
                    badge.className = 'badge';
                    badge.textContent = data.cart_count;
                    cartLink.appendChild(badge);
                }
            }
            
            // Show success toast
            showToast('Product added to cart!', 'success');
        } else {
            showToast('Failed to add product', 'error');
        }
    } catch (error) {
        console.error('Add to cart error:', error);
        showToast('Something went wrong', 'error');
    }
}

/**
 * Toast Notification
 */
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'success' ? '#10B981' : type === 'error' ? '#EF4444' : '#3B82F6'};
        color: white;
        border-radius: 0.5rem;
        box-shadow: 0 10px 25px rgba(0,0,0,0.2);
        z-index: 9999;
        animation: slideIn 0.3s ease;
    `;
    toast.textContent = message;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease forwards';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Add CSS animations for toast
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

/**
 * Update demo passwords to hashed values
 * (This is just for reference - actual hashing happens server-side)
 */
console.log('🚀 OrderX E-commerce Portal loaded!');
console.log('📧 Demo accounts available - check login page for credentials');
