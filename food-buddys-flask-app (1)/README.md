# 🍕 FOOD BUDDY'S - Python Flask Setup Guide

## 📋 Quick Start (3 Steps)

### Step 1: Install Flask
Open your terminal in VS Code and run:
```bash
pip install flask
```

### Step 2: Organize Your Files

Your project structure should look like this:
```
your-project-folder/
│
├── app.py              # Main Flask application
├── templates/          # HTML files go here
│   ├── splash.html
│   ├── signup.html
│   ├── login.html
│   ├── home.html
│   ├── cart.html
│   ├── checkout.html
│   ├── order-success.html
│   └── contact.html
│
└── static/            # CSS & JS files go here
    ├── styles.css
    └── data.js
```

**Manual Setup:**
1. Create two folders: `templates` and `static`
2. Move all `.html` files into the `templates` folder
3. Move `styles.css` and `data.js` into the `static` folder
4. Make sure `app.py` is in the main project folder

### Step 3: Run the Server
In your terminal, run:
```bash
python app.py
```

You should see:
```
============================================================
🍕 FOOD BUDDY'S - Server Starting...
============================================================

📱 Open your browser and go to:
   👉 http://127.0.0.1:5000

🛑 Press CTRL+C to stop the server
============================================================
```

## 🌐 Open in Browser

Once the server is running, open your web browser and go to:
- **http://127.0.0.1:5000** or
- **http://localhost:5000**

## 🎯 Page Routes

- `/` or `/splash` - Splash screen (auto-redirects to signup)
- `/signup` - Sign up page
- `/login` - Login page
- `/home` - Main menu page
- `/cart` - Shopping cart
- `/checkout` - Checkout page
- `/order-success` - Order confirmation
- `/contact` - Contact page

## 🛠️ Troubleshooting

### Issue: "Module not found: flask"
**Solution:** Install Flask first
```bash
pip install flask
```

### Issue: "Template not found"
**Solution:** Make sure all HTML files are in the `templates` folder

### Issue: CSS/JS not loading
**Solution:** Make sure `styles.css` and `data.js` are in the `static` folder

### Issue: Port 5000 already in use
**Solution:** Edit `app.py` and change the port:
```python
app.run(debug=True, host='0.0.0.0', port=8080)  # Change 5000 to 8080
```

## 🎨 How It Works

1. **Flask** is a lightweight Python web framework
2. **app.py** is your server - it routes URLs to HTML pages
3. **templates/** folder contains all your HTML pages
4. **static/** folder contains CSS and JavaScript files
5. Flask automatically serves these files when requested

## 🔥 Features

✅ Beautiful splash screen with loading animation
✅ User signup and login pages
✅ Dynamic product menu with categories
✅ Shopping cart with add/remove functionality
✅ Checkout with address form and payment options
✅ Order success confirmation
✅ Contact page with email and WhatsApp

## 📝 Notes

- The website uses **localStorage** to store cart data (client-side)
- No database is required for this demo version
- All product data is stored in `data.js`
- Press **CTRL+C** in the terminal to stop the server

## 🚀 Going Live (Optional)

To make your website accessible to others on the same network:
1. Find your computer's IP address
2. Others can access via: `http://YOUR_IP:5000`

Example: `http://192.168.1.100:5000`

---

**Enjoy your Food Buddy's website! 🍕🍔🍟**
