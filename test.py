#!/usr/bin/env python3
"""Test script to verify Flask app is working correctly"""

import os
import sys

def test_structure():
    print("🔍 Testing project structure...")
    
    checks = [
        ('app.py', 'Main Flask application'),
        ('templates', 'Templates folder'),
        ('static', 'Static files folder'),
        ('templates/home.html', 'Home page'),
        ('templates/cart.html', 'Cart page'),
        ('static/styles.css', 'CSS stylesheet'),
        ('static/data.js', 'JavaScript data file'),
    ]
    
    all_good = True
    for path, description in checks:
        if os.path.exists(path):
            print(f"   ✅ {description}: Found")
        else:
            print(f"   ❌ {description}: Missing!")
            all_good = False
    
    return all_good

def test_imports():
    print("\n🔍 Testing Python imports...")
    try:
        import flask
        print(f"   ✅ Flask version {flask.__version__} installed")
        return True
    except ImportError:
        print("   ❌ Flask not installed!")
        print("   Run: pip install flask")
        return False

def main():
    print("="*60)
    print("🍕 FOOD BUDDY'S - System Check")
    print("="*60)
    print()
    
    structure_ok = test_structure()
    imports_ok = test_imports()
    
    print("\n" + "="*60)
    if structure_ok and imports_ok:
        print("✅ ALL CHECKS PASSED!")
        print("="*60)
        print("\nYou're ready to run the server:")
        print("   python app.py")
        print("\nThen open: http://127.0.0.1:5000")
    else:
        print("⚠️  SOME CHECKS FAILED")
        print("="*60)
        print("\nPlease fix the issues above and try again.")
    print()

if __name__ == '__main__':
    main()
