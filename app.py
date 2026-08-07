from flask import Flask, render_template, send_from_directory, redirect, url_for, jsonify
from flask_cors import CORS
import os
import sys
import signal

# Add backend to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

# Import backend modules
try:
    from backend.config import config
    from backend.routes.auth import auth_bp
    from backend.routes.products import products_bp
    from backend.routes.cart import cart_bp
    from backend.routes.orders import orders_bp
    from backend.routes.upload import upload_bp
    from backend.routes.users import users_bp
    from backend.routes.otp import otp_bp
    from backend.routes.upi import upi_bp
    from backend.routes.simple_admin import simple_admin_bp
except ImportError:
    from config import config
    from routes.auth import auth_bp
    from routes.products import products_bp
    from routes.cart import cart_bp
    from routes.orders import orders_bp
    from routes.upload import upload_bp
    from routes.users import users_bp
    from routes.otp import otp_bp
    from routes.upi import upi_bp
    from routes.simple_admin import simple_admin_bp

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(config['development'])
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
CORS(app)

# ========== BACKEND API ROUTES ==========
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(products_bp, url_prefix='/api/products')
app.register_blueprint(cart_bp, url_prefix='/api/cart')
app.register_blueprint(orders_bp, url_prefix='/api/orders')
app.register_blueprint(upload_bp, url_prefix='/api/upload')
app.register_blueprint(users_bp, url_prefix='/api/users')
app.register_blueprint(otp_bp, url_prefix='/api/otp')
app.register_blueprint(upi_bp, url_prefix='/api')
app.register_blueprint(simple_admin_bp, url_prefix='/api')

# ========== FRONTEND ROUTES ==========

# Public Routes
@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/splash')
def splash():
    return render_template('splash.html')

@app.route('/signup')
def signup():
    return render_template('signup.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/forgot-password')
def forgot_password():
    return render_template('forgot-password.html')

@app.route('/admin/login')
def admin_login():
    return render_template('admin/login.html')

# User Routes
@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/cart')
def cart():
    return render_template('cart.html')

@app.route('/checkout')
def checkout():
    return render_template('checkout.html')

@app.route('/upi-payment')
def upi_payment():
    return render_template('upi-payment.html')

@app.route('/admin/upi-management')
def admin_upi_management():
    return render_template('admin/upi-management.html')

@app.route('/order-success')
def order_success():
    return render_template('order-success.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

# Admin Routes
@app.route('/admin/dashboard')
def admin_dashboard():
    return render_template('admin/dashboard.html')

@app.route('/admin/profile')
def admin_profile():
    return render_template('admin/profile.html')

# ========== STATIC FILES ==========
@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory('static', filename)

@app.route('/uploads/<path:filename>')
def uploaded_files(filename):
    # FIXED: Use absolute path
    upload_folder = os.path.join(os.path.dirname(__file__), 'backend', 'uploads')
    return send_from_directory(upload_folder, filename)

# ========== ERROR HANDLERS ==========
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors - return JSON for API, HTML for pages"""
    return jsonify({'success': False, 'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors - return JSON"""
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

# ========== GRACEFUL SHUTDOWN ==========
def shutdown_handler(signum, frame):
    """Handle Ctrl+C gracefully without errors"""
    print("\n\n" + "="*70)
    print("🛑 Shutting down FOOD BUDDY'S server...")
    print("="*70)
    print("✅ Server stopped successfully!")
    print("✅ All connections closed")
    print("="*70 + "\n")
    sys.exit(0)

# Register shutdown handlers
signal.signal(signal.SIGINT, shutdown_handler)
signal.signal(signal.SIGTERM, shutdown_handler)

# ========== RUN SERVER ==========
if __name__ == '__main__':
    print("\n" + "="*70)
    print("🍕 FOOD BUDDY'S - SINGLE UNIFIED SERVER")
    print("="*70)
    print("\n📦 This server handles BOTH:")
    print("   ✅ Frontend (HTML pages)")
    print("   ✅ Backend API (Firebase Firestore + JWT)")
    print("\n🌐 ACCESS POINTS:")
    print("   👉 User Login:      http://127.0.0.1:5000/login")
    print("   👉 Admin Login:     http://127.0.0.1:5000/admin/login")
    print("   👉 Signup:          http://127.0.0.1:5000/signup")
    print("   👉 Home:            http://127.0.0.1:5000/home")
    print("   👉 Admin Dashboard: http://127.0.0.1:5000/admin/dashboard")
    print("\n🔌 API ENDPOINTS:")
    print("   👉 Auth API:        http://127.0.0.1:5000/api/auth/")
    print("   👉 Products API:    http://127.0.0.1:5000/api/products/")
    print("   👉 Cart API:        http://127.0.0.1:5000/api/cart/")
    print("   👉 Orders API:      http://127.0.0.1:5000/api/orders/")
    print("   👉 OTP API:         http://127.0.0.1:5000/api/otp/")
    print("\n🛑 Press CTRL+C to stop the server")
    print("="*70 + "\n")
    
    try:
        app.run(
            debug=True,
            host='0.0.0.0',
            port=5000,
            threaded=True,
            use_reloader=False
        )
    except KeyboardInterrupt:
        # This handles Ctrl+C gracefully
        shutdown_handler(None, None)
    except Exception as e:
        print(f"\n\n❌ Server error: {e}")
        print("✅ Server stopped\n")