# 🔧 TROUBLESHOOTING GUIDE

## Error: "Not Found - The requested URL was not found on the server"

This means Flask is running but can't find your HTML files. Here's how to fix it:

### Solution 1: Check Your File Structure

Your folder should look EXACTLY like this:

```
your-project-folder/
│
├── app.py              ← Must be here
├── templates/          ← Must have this folder
│   ├── home.html
│   ├── cart.html
│   ├── checkout.html
│   ├── contact.html
│   ├── login.html
│   ├── order-success.html
│   ├── signup.html
│   └── splash.html
│
└── static/            ← Must have this folder
    ├── styles.css
    └── data.js
```

### Solution 2: Run from the Correct Location

**IMPORTANT:** You must run `python app.py` from the MAIN folder (where app.py is), NOT from inside templates or static!

Open terminal in VS Code and make sure you're in the right folder:

```bash
# Check where you are
pwd    # (Mac/Linux)
cd     # (Windows)

# You should see app.py in the current folder
ls     # (Mac/Linux)
dir    # (Windows)
```

If you see app.py listed, you're in the right place!

### Solution 3: Re-run Setup

If files are missing or in wrong places:

```bash
python setup.py
```

This will reorganize everything for you.

---

## Error: "No module named 'flask'"

Flask is not installed.

### Solution:

```bash
pip install flask
```

Or try:
```bash
pip3 install flask
```

---

## Error: "Address already in use" or "Port 5000 is already in use"

Another program is using port 5000.

### Solution:

Edit `app.py` and change the port number at the bottom:

```python
# Change this line:
app.run(debug=True, host='0.0.0.0', port=5000)

# To this:
app.run(debug=True, host='0.0.0.0', port=8080)
```

Then use: http://127.0.0.1:8080

---

## Error: CSS/Styles Not Loading

The page loads but looks broken (no colors, ugly layout).

### Solution:

1. Make sure `styles.css` is in the `static/` folder
2. Make sure `data.js` is in the `static/` folder
3. Hard refresh your browser: **Ctrl + Shift + R** (Windows) or **Cmd + Shift + R** (Mac)

---

## Error: Products Not Showing on Home Page

You see the page but no food items.

### Solution:

1. Open browser console (F12)
2. Look for JavaScript errors
3. Make sure `data.js` is in the `static/` folder
4. Check that `data.js` has the Flask template syntax:
   ```html
   <script src="{{ url_for('static', filename='data.js') }}"></script>
   ```

---

## Error: "Template not found: home.html"

Flask can't find your HTML files.

### Solution:

1. Make sure ALL `.html` files are in the `templates/` folder
2. Check spelling - file must be named exactly `home.html` (lowercase)
3. Make sure you're running from the correct folder (where app.py is)

---

## The Website Works But Pages Don't Link Together

### Solution:

Your HTML files need Flask's `url_for` syntax. Run this to fix them:

```bash
python setup.py
```

This will automatically update all your HTML files with the correct Flask paths.

---

## Quick Test

Run this to check if everything is set up correctly:

```bash
python test.py
```

You should see all green checkmarks ✅

---

## Still Having Issues?

1. **Delete everything** except the original ZIP file
2. **Unzip again** to a fresh folder
3. **Open that folder** in VS Code
4. **Run:**
   ```bash
   pip install flask
   python app.py
   ```

---

## Emergency Fresh Start

If nothing works:

1. Download the ZIP file again
2. Extract to a NEW folder
3. Open terminal in that folder
4. Run:
   ```bash
   pip install flask
   python test.py
   python app.py
   ```

---

**Pro Tip:** Always make sure you're in the correct folder when running commands. The folder should contain `app.py`, `templates/`, and `static/`.
