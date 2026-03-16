#!/usr/bin/env python3
"""
FOOD BUDDY'S - Automated Setup Script
This script organizes your files into the correct folder structure for Flask
"""

import os
import shutil

def setup_project():
    print("="*60)
    print("🍕 FOOD BUDDY'S - Automated Setup")
    print("="*60)
    print()
    
    # Create directories
    print("📁 Creating directory structure...")
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    print("   ✅ Created 'templates' folder")
    print("   ✅ Created 'static' folder")
    print()
    
    # HTML files to move to templates
    html_files = [
        'splash.html', 'signup.html', 'login.html', 'home.html',
        'cart.html', 'checkout.html', 'order-success.html', 'contact.html'
    ]
    
    # Move HTML files from uploads
    print("📄 Moving HTML files to templates folder...")
    moved_html = 0
    for html_file in html_files:
        source = f'/mnt/user-data/uploads/{html_file}'
        dest = f'templates/{html_file}'
        if os.path.exists(source):
            shutil.copy2(source, dest)
            print(f"   ✅ Copied {html_file}")
            moved_html += 1
    
    if moved_html == 0:
        print("   ⚠️  No HTML files found in uploads. Make sure files are in the current directory.")
    print()
    
    # Move CSS and JS to static
    print("🎨 Moving CSS and JS files to static folder...")
    static_files = {'styles.css': 'styles.css', 'data.js': 'data.js'}
    moved_static = 0
    
    for filename in static_files:
        source = f'/mnt/user-data/uploads/{filename}'
        dest = f'static/{filename}'
        if os.path.exists(source):
            shutil.copy2(source, dest)
            print(f"   ✅ Copied {filename}")
            moved_static += 1
    
    if moved_static == 0:
        print("   ⚠️  No CSS/JS files found in uploads.")
    print()
    
    # Update HTML files to use Flask paths
    print("🔧 Updating HTML files for Flask...")
    for html_file in os.listdir('templates'):
        if html_file.endswith('.html'):
            filepath = os.path.join('templates', html_file)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Update paths
            content = content.replace('href="styles.css"', "href=\"{{ url_for('static', filename='styles.css') }}\"")
            content = content.replace('src="data.js"', "src=\"{{ url_for('static', filename='data.js') }}\"")
            
            # Update navigation links
            replacements = {
                'href="home.html"': "href=\"{{ url_for('home') }}\"",
                'href="cart.html"': "href=\"{{ url_for('cart') }}\"",
                'href="checkout.html"': "href=\"{{ url_for('checkout') }}\"",
                'href="contact.html"': "href=\"{{ url_for('contact') }}\"",
                'href="signup.html"': "href=\"{{ url_for('signup') }}\"",
                'href="login.html"': "href=\"{{ url_for('login') }}\"",
                'href="order-success.html"': "href=\"{{ url_for('order_success') }}\"",
                "location.href='home.html'": "location.href=\"{{ url_for('home') }}\"",
                "location.href='cart.html'": "location.href=\"{{ url_for('cart') }}\"",
                "location.href='checkout.html'": "location.href=\"{{ url_for('checkout') }}\"",
                "location.href='signup.html'": "location.href=\"{{ url_for('signup') }}\"",
                "location.href='login.html'": "location.href=\"{{ url_for('login') }}\"",
                "location.href='order-success.html'": "location.href=\"{{ url_for('order_success') }}\"",
                "window.location.href = 'home.html'": "window.location.href = \"{{ url_for('home') }}\"",
                "window.location.href = 'signup.html'": "window.location.href = \"{{ url_for('signup') }}\"",
                "window.location.href = 'order-success.html'": "window.location.href = \"{{ url_for('order_success') }}\"",
            }
            
            for old, new in replacements.items():
                content = content.replace(old, new)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"   ✅ Updated {html_file}")
    print()
    
    print("="*60)
    print("✅ Setup Complete!")
    print("="*60)
    print()
    print("📋 Next Steps:")
    print("1. Install Flask:")
    print("   pip install flask")
    print()
    print("2. Run the server:")
    print("   python app.py")
    print()
    print("3. Open browser to:")
    print("   http://127.0.0.1:5000")
    print()
    print("="*60)

if __name__ == '__main__':
    setup_project()
