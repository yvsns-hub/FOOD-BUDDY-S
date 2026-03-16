/* ============================================================
   FOOD BUDDY'S – Shared Data & Cart Helpers
   Include this BEFORE any page script:
     <script src="data.js"></script>
   ============================================================ */

// ===== PRODUCT DATA =====
const PRODUCTS = [
  /* ── PIZZAS ── */
  { id:1,  cat:"Pizza",    name:"Margherita Pizza",      price:199, img:"images/pizza1.png", desc:"Classic tomato sauce, mozzarella & fresh basil." },
  { id:2,  cat:"Pizza",    name:"Pepperoni Pizza",       price:249, img:"images/pizza2.png", desc:"Loaded with juicy pepperoni & melted cheese." },
  { id:3,  cat:"Pizza",    name:"Veggie Supreme Pizza",  price:229, img:"images/pizza3.png", desc:"Bell peppers, onions, olives & tomatoes." },

  /* ── BURGERS ── */
  { id:4,  cat:"Burger",   name:"Classic Cheeseburger",  price:149, img:"images/burger1.png", desc:"Juicy beef patty with cheddar & lettuce." },
  { id:5,  cat:"Burger",   name:"Chicken Burger",        price:169, img:"images/burger2.png", desc:"Crispy chicken, coleslaw & special sauce." },
  { id:6,  cat:"Burger",   name:"Veggie Burger",         price:129, img:"images/burger3.png", desc:"Fresh veggie patty with avocado spread." },

  /* ── INDIAN ── */
  { id:7,  cat:"Indian",   name:"Chicken Biryani",       price:189, img:"images/biryani.png", desc:"Aromatic basmati rice with spiced chicken." },
  { id:8,  cat:"Indian",   name:"Paneer Tikka Masala",   price:179, img:"images/panner.png", desc:"Creamy tomato-based curry with paneer." },
  { id:9,  cat:"Indian",   name:"Dal Makhani",           price:139, img:"images/dalmakan.png", desc:"Slow-cooked black lentils, butter & cream." },
  { id:10, cat:"Indian",   name:"Tandoori Chicken",      price:219, img:"images/tandoori.png", desc:"Marinated chicken roasted in a clay oven." },

  /* ── SNACKS ── */
  { id:11, cat:"Snacks",   name:"Crispy French Fries",   price:89,  img:"images/frenchfries.png", desc:"Golden fried potatoes with seasoning salt." },
  { id:12, cat:"Snacks",   name:"Mozzarella Sticks",     price:119, img:"images/mozzarella.png", desc:"Breaded & fried with marinara dip." },
  { id:13, cat:"Snacks",   name:"Samosa (2 pcs)",        price:59,  img:"images/samosa.png", desc:"Crispy potato-filled samosa with chutney." },

  /* ── DRINKS ── */
  { id:14, cat:"Drinks",   name:"Mango Lassi",           price:69,  img:"images/mangolassi.png", desc:"Chilled yoghurt drink with ripe mango." },
  { id:15, cat:"Drinks",   name:"Cold Coffee",           price:79,  img:"images/coffee.png", desc:"Creamy iced coffee topped with whipped cream." },
  { id:16, cat:"Drinks",   name:"Fresh Lemonade",        price:49,  img:"images/lemonade.png", desc:"Freshly squeezed lemon with a hint of mint." },

  /* ── DESSERTS ── */
  { id:17, cat:"Dessert",  name:"Gulab Jamun (4 pcs)",   price:59,  img:"images/julabjamun.png", desc:"Soft milk-solid dumplings in rose syrup." },
  { id:18, cat:"Dessert",  name:"Chocolate Cake Slice",  price:99,  img:"images/chocolatecake.png", desc:"Rich dark chocolate cake with ganache." },
];

// ===== CATEGORIES (order matters for tabs) =====
const CATEGORIES = ["All", "Pizza", "Burger", "Indian", "Snacks", "Drinks", "Dessert"];

// ============================================================
//  CART HELPERS  (localStorage key: "fb_cart")
// ============================================================
function getCart() {
  try { return JSON.parse(localStorage.getItem('fb_cart')) || []; }
  catch(e) { return []; }
}

function saveCart(cart) {
  localStorage.setItem('fb_cart', JSON.stringify(cart));
}

function addToCart(productId) {
  const cart = getCart();
  const idx  = cart.findIndex(i => i.id === productId);
  if (idx !== -1) {
    cart[idx].qty++;
  } else {
    const product = PRODUCTS.find(p => p.id === productId);
    if (product) cart.push({ ...product, qty: 1 });
  }
  saveCart(cart);
  return cart;
}

function removeFromCart(productId) {
  let cart = getCart();
  cart = cart.filter(i => i.id !== productId);
  saveCart(cart);
  return cart;
}

function changeQty(productId, delta) {
  const cart = getCart();
  const idx  = cart.findIndex(i => i.id === productId);
  if (idx === -1) return cart;
  cart[idx].qty += delta;
  if (cart[idx].qty <= 0) cart.splice(idx, 1);
  saveCart(cart);
  return cart;
}

function getCartCount() {
  return getCart().reduce((s, i) => s + i.qty, 0);
}

function getCartTotal() {
  return getCart().reduce((s, i) => s + i.price * i.qty, 0);
}

// ===== TOAST (works on every page – needs <div class="toast" id="toast"></div>) =====
function showToast(msg) {
  const t = document.getElementById('toast');
  if (!t) return;
  t.textContent = msg;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 2200);
}

// ===== UPDATE NAVBAR CART BADGE =====
function updateNavBadge() {
  const el = document.getElementById('navBadge');
  if (el) el.textContent = getCartCount();
}