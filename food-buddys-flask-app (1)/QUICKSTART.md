# 🍕 FOOD BUDDY'S - QUICK START GUIDE

## ✨ EASIEST WAY (Copy-Paste These Commands)

### For Windows (Command Prompt or PowerShell):
```bash
pip install flask
python app.py
```

### For Mac/Linux (Terminal):
```bash
pip3 install flask
python3 app.py
```

Then open your browser to: **http://127.0.0.1:5000**

---

## 📁 What's in Your Project?

```
Food-Buddys/
│
├── app.py                  ← Python server (run this!)
├── setup.py                ← Auto-setup script (already done)
├── README.md               ← Full documentation
├── QUICKSTART.md           ← This file
│
├── templates/              ← All HTML pages
│   ├── splash.html
│   ├── signup.html
│   ├── login.html
│   ├── home.html
│   ├── cart.html
│   ├── checkout.html
│   ├── order-success.html
│   └── contact.html
│
└── static/                 ← CSS & JavaScript
    ├── styles.css
    └── data.js
```

---

## 🚀 How to Run

**Step 1:** Open VS Code terminal (Ctrl + ` or View → Terminal)

**Step 2:** Install Flask (one time only):
```bash
pip install flask
```

**Step 3:** Start the server:
```bash
python app.py
```

**Step 4:** You'll see this:
```
============================================================
🍕 FOOD BUDDY'S - Server Starting...
============================================================

📱 Open your browser and go to:
   👉 http://127.0.0.1:5000

🛑 Press CTRL+C to stop the server
============================================================
```

**Step 5:** Open your browser and go to:
- http://127.0.0.1:5000
- or http://localhost:5000

---

## 🎯 The Website Flow

1. **Splash Screen** → Auto-loads with animation
2. **Sign Up** → Create an account
3. **Login** → Or login if you have an account
4. **Home/Menu** → Browse food items by category
5. **Cart** → Review your order
6. **Checkout** → Enter delivery address & payment
7. **Success** → Order confirmed!

---

## 🛠️ Common Issues

### ❌ "Flask is not installed"
**Fix:** Run this first:
```bash
pip install flask
```

### ❌ "Port 5000 is already in use"
**Fix:** Edit `app.py`, change the last line to:
```python
app.run(debug=True, host='0.0.0.0', port=8080)
```
Then use: http://127.0.0.1:8080

### ❌ "Template not found"
**Fix:** Make sure you're running `python app.py` from the main folder (not from inside templates or static)

---

## 🎨 Cool Features

✅ Animated splash screen
✅ Beautiful dark theme design
✅ Category filters (Pizza, Burger, Indian, etc.)
✅ Add to cart functionality
✅ Cart with quantity controls
✅ Checkout with COD/UPI options
✅ Order success animation
✅ Contact page with WhatsApp link
✅ Fully responsive design

---

## 🛑 How to Stop the Server

Press **CTRL + C** in the terminal

---

## 💡 Pro Tips

- **Auto-reload:** The server auto-reloads when you edit files (because `debug=True`)
- **Mobile testing:** Find your computer's IP and access from phone: `http://YOUR_IP:5000`
- **Data persistence:** Cart data is saved in browser's localStorage
- **No database needed:** This is a demo/learning project

---

**Happy Coding! 🍕🍔🍟**

For detailed documentation, see `README.md`
