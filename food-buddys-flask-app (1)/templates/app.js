// ==================== CONFIGURATION ====================
const API_URL = 'http://localhost:5000/api';

// ==================== GLOBAL STATE ====================
let currentUser = null;
let cart = [];
let products = [];
let categories = [];
let allProducts = [];

// ==================== INITIALIZATION ====================
window.addEventListener('DOMContentLoaded', () => {
  console.log('🚀 Food Buddy\'s App Initializing...');
  initializeApp();
  loadFromServer();
  updateAuthUI();
  loadCart();
  updateNavBadge();
});

async function initializeApp() {
  const saved = localStorage.getItem('user');
  if (saved) {
    try {
      currentUser = JSON.parse(saved);
      console.log('✅ User logged in:', currentUser.email);
    } catch (e) {
      localStorage.removeItem('user');
    }
  }
}

async function apiCall(endpoint, method = 'GET', data = null) {
  const options = {
    method,
    headers: { 'Content-Type': 'application/json' }
  };

  if (currentUser?.token) {
    options.headers['Authorization'] = `Bearer ${currentUser.token}`;
  }

  if (data) {
    options.body = JSON.stringify(data);
  }

  try {
    console.log(`📤 ${method} ${endpoint}`);
    const response = await fetch(`${API_URL}${endpoint}`, options);
    const json = await response.json();
    if (!response.ok) throw new Error(json.message || 'API Error');
    console.log('✅ API Success');
    return json;
  } catch (error) {
    console.error('❌ API Error:', error.message);
    showToast('❌ ' + error.message);
    throw error;
  }
}

async function loadFromServer() {
  try {
    await loadProducts();
    await loadCategories();
    console.log('✅ Data loaded');
  } catch (error) {
    console.error('Error loading data');
  }
}

async function loadProducts() {
  try {
    const data = await apiCall('/products/');
    products = data.products || [];
    allProducts = [...products];
    console.log(`✅ Loaded ${products.length} products`);
    if (typeof renderProducts === 'function') renderProducts();
    if (typeof renderCategories === 'function') renderCategories();
  } catch (error) {
    console.log('Could not load products');
  }
}

async function loadCategories() {
  try {
    const data = await apiCall('/products/categories');
    categories = data.categories || [];
  } catch (error) {
    categories = [];
  }
}

// ==================== AUTHENTICATION ====================
async function handleLogin() {
  const email = document.getElementById('loginEmail')?.value?.trim();
  const password = document.getElementById('loginPass')?.value;

  if (!email || !password) {
    showToast('❌ Please enter email and password');
    return;
  }

  try {
    const data = await apiCall('/auth/login', 'POST', { email, password });
    currentUser = { ...data.user, token: data.token };
    localStorage.setItem('user', JSON.stringify(currentUser));
    showToast('✅ Login successful!');
    setTimeout(() => window.location.href = 'home.html', 1000);
  } catch (error) {
    showToast('❌ Login failed');
  }
}

async function handleSignup() {
  const name = document.getElementById('signupName')?.value?.trim();
  const email = document.getElementById('signupEmail')?.value?.trim();
  const phone = document.getElementById('signupPhone')?.value?.trim();
  const password = document.getElementById('signupPass')?.value;
  const confirmPass = document.getElementById('signupPassConfirm')?.value;

  if (!name || !email || !phone || !password || !confirmPass) {
    showToast('❌ Please fill all fields');
    return;
  }

  if (password !== confirmPass) {
    showToast('❌ Passwords do not match');
    return;
  }

  try {
    const data = await apiCall('/auth/register', 'POST', {
      name, email, password, is_admin: false
    });
    currentUser = { ...data.user, token: data.token };
    localStorage.setItem('user', JSON.stringify(currentUser));
    showToast('✅ Account created!');
    setTimeout(() => window.location.href = 'home.html', 1000);
  } catch (error) {
    showToast('❌ Registration failed');
  }
}

function handleLogout() {
  if (confirm('Logout?')) {
    currentUser = null;
    cart = [];
    localStorage.removeItem('user');
    localStorage.removeItem('cart');
    showToast('✅ Logged out');
    setTimeout(() => window.location.href = 'home.html', 1000);
  }
}

function updateAuthUI() {
  const authBtn = document.getElementById('authNav');
  const adminBtn = document.getElementById('adminNav');

  if (!authBtn) return;

  if (currentUser) {
    authBtn.textContent = '🚪 Logout';
    authBtn.onclick = handleLogout;
    if (currentUser.is_admin && adminBtn) adminBtn.style.display = 'block';
  } else {
    authBtn.textContent = '🔐 Login';
    authBtn.onclick = () => window.location.href = 'login.html';
    if (adminBtn) adminBtn.style.display = 'none';
  }
}

// ==================== CART ====================
function addToCart(id, name, price, image) {
  const item = cart.find(i => i.id === id);
  if (item) {
    item.qty += 1;
  } else {
    cart.push({ id, name, price, image: image || '🍕', qty: 1 });
  }
  saveCart();
  showToast(`✅ ${name} added to cart!`);
}

function removeFromCart(id) {
  cart = cart.filter(i => i.id !== id);
  saveCart();
  showToast('✅ Item removed');
  if (typeof renderCart === 'function') renderCart();
}

function updateQty(id, newQty) {
  const item = cart.find(i => i.id === id);
  if (item) {
    item.qty = Math.max(1, newQty);
    saveCart();
    if (typeof renderCart === 'function') renderCart();
  }
}

function saveCart() {
  localStorage.setItem('cart', JSON.stringify(cart));
  updateNavBadge();
}

function loadCart() {
  const saved = localStorage.getItem('cart');
  if (saved) {
    try {
      cart = JSON.parse(saved);
    } catch (e) {
      cart = [];
    }
  }
  updateNavBadge();
}

function updateNavBadge() {
  const badge = document.getElementById('navBadge');
  if (badge) {
    const count = cart.reduce((sum, item) => sum + item.qty, 0);
    badge.textContent = count;
  }
}

function getCart() {
  return cart;
}

function getCartTotal() {
  return cart.reduce((sum, item) => sum + (item.price * item.qty), 0);
}

function clearCart() {
  cart = [];
  saveCart();
}

// ==================== ADMIN ====================
async function addProduct(name, description, category, price) {
  if (!currentUser?.is_admin) {
    showToast('❌ Admin access required');
    return false;
  }

  try {
    const data = await apiCall('/products/', 'POST', {
      name, description, category, price: parseFloat(price), available: true
    });
    showToast(`✅ ${name} added!`);
    await loadProducts();
    return data.product;
  } catch (error) {
    showToast('❌ Failed to add product');
    return false;
  }
}

async function deleteProduct(id) {
  if (!currentUser?.is_admin) {
    showToast('❌ Admin access required');
    return false;
  }

  if (!confirm('Delete this product?')) return false;

  try {
    await apiCall(`/products/${id}`, 'DELETE');
    showToast('✅ Product deleted!');
    await loadProducts();
    return true;
  } catch (error) {
    showToast('❌ Failed to delete');
    return false;
  }
}

// ==================== SEARCH ====================
function searchProducts(query) {
  if (!query) {
    products = [...allProducts];
  } else {
    const q = query.toLowerCase();
    products = allProducts.filter(p =>
      p.name.toLowerCase().includes(q) ||
      p.description.toLowerCase().includes(q)
    );
  }
  if (typeof renderProducts === 'function') renderProducts();
}

function filterByCategory(category) {
  if (category === 'All') {
    products = [...allProducts];
  } else {
    products = allProducts.filter(p => p.category === category);
  }
  if (typeof renderProducts === 'function') renderProducts();
}

// ==================== UI ====================
function showToast(message) {
  const toast = document.getElementById('toast');
  if (!toast) return;
  toast.textContent = message;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 3000);
}

function goHome() { window.location.href = 'home.html'; }
function goCart() { window.location.href = 'cart.html'; }
function goCheckout() { 
  if (cart.length === 0) {
    showToast('❌ Cart is empty');
    return;
  }
  window.location.href = 'checkout.html'; 
}
function goAdmin() { 
  if (!currentUser?.is_admin) {
    showToast('❌ Admin access required');
    return;
  }
  window.location.href = 'admin.html'; 
}
function goContact() { window.location.href = 'contact.html'; }
function goProfile() { 
  if (!currentUser) {
    showToast('❌ Please login first');
    window.location.href = 'login.html';
    return;
  }
  window.location.href = 'profile.html'; 
}

function submitContact() {
  const name = document.getElementById('contactName')?.value?.trim();
  const email = document.getElementById('contactEmail')?.value?.trim();
  const msg = document.getElementById('contactMsg')?.value?.trim();

  if (!name || !email || !msg) {
    showToast('❌ Please fill all fields');
    return;
  }

  showToast('✅ Message sent! We\'ll get back to you soon.');
  document.getElementById('contactName').value = '';
  document.getElementById('contactEmail').value = '';
  document.getElementById('contactMsg').value = '';
}

console.log('✅ App.js loaded!');
console.log('🚀 Food Buddy\'s Ready!');