const API_BASE = '/api';

function getToken() {
    return localStorage.getItem('token');
}

function setToken(token) {
    localStorage.setItem('token', token);
}

function clearToken() {
    localStorage.removeItem('token');
}

async function apiCall(endpoint, method = 'GET', data = null, requiresAuth = false) {
    const headers = { 'Content-Type': 'application/json' };
    
    if (requiresAuth) {
        const token = getToken();
        if (token) headers['Authorization'] = `Bearer ${token}`;
    }
    
    const options = { method, headers };
    if (data) options.body = JSON.stringify(data);
    
    const response = await fetch(`${API_BASE}${endpoint}`, options);
    return response.json();
}

// Auth APIs
async function register(email, password, name, phone) {
    return apiCall('/auth/register', 'POST', { email, password, name, phone });
}

async function login(email, password) {
    return apiCall('/auth/login', 'POST', { email, password });
}

async function getProfile() {
    return apiCall('/users/profile', 'GET', null, true);
}

// Product APIs
async function getProducts(category = null) {
    const url = category ? `/products/?category=${category}` : '/products/';
    return apiCall(url);
}

async function searchProducts(query) {
    return apiCall(`/products/search?q=${query}`);
}

// Cart APIs
async function getCart() {
    return apiCall('/cart/', 'GET', null, true);
}

async function addToCart(productId, quantity = 1) {
    return apiCall('/cart/add', 'POST', { product_id: productId, quantity }, true);
}

async function updateCart(productId, quantity) {
    return apiCall('/cart/update', 'PUT', { product_id: productId, quantity }, true);
}

async function removeFromCart(productId) {
    return apiCall('/cart/remove?product_id=' + productId, 'DELETE', null, true);
}

// Order APIs
async function createOrder(deliveryAddress, paymentMethod = 'cod') {
    return apiCall('/orders/', 'POST', { delivery_address: deliveryAddress, payment_method: paymentMethod }, true);
}

async function getOrders() {
    return apiCall('/orders/', 'GET', null, true);
}

// OTP APIs
async function sendOTP(phoneOrEmail) {
    // Use email if it contains @, otherwise phone
    const payload = phoneOrEmail.includes('@')
        ? { email: phoneOrEmail }
        : { phone: phoneOrEmail };
    return apiCall('/otp/send', 'POST', payload);
}

async function verifyOTPCode(identifier, otp) {
    return apiCall('/otp/verify', 'POST', { identifier, otp });
}

async function resendOTP(identifier) {
    return apiCall('/otp/resend', 'POST', { identifier });
}