// ShopDemo ortak kodu (v1)
const PRODUCTS = [
  { id: 1, name: 'Kablosuz Kulaklık', price: 1200 },
  { id: 2, name: 'Akıllı Saat', price: 2500 },
  { id: 3, name: 'Powerbank', price: 600 },
];
const fmt = (n) => `${n.toLocaleString('tr-TR')} TL`;
const product = (id) => PRODUCTS.find((p) => p.id === id);

function getCart() {
  try { return JSON.parse(localStorage.getItem('cart') || '[]'); } catch (e) { return []; }
}
function saveCart(cart) { localStorage.setItem('cart', JSON.stringify(cart)); renderCount(); }
function renderCount() {
  const el = document.querySelector('[data-testid="cart-count"]');
  if (el) el.textContent = String(getCart().reduce((s, i) => s + i.qty, 0));
}
function addToCart(id, qty) {
  const cart = getCart();
  const item = cart.find((i) => i.id === id);
  if (item) item.qty += qty; else cart.push({ id, qty });
  saveCart(cart);
}
function subtotal(cart) { return cart.reduce((s, i) => s + product(i.id).price * i.qty, 0); }
// INDIRIM10: sepet ara toplamının %10'u
function discountFor(cart, code) {
  return code === 'INDIRIM10' ? Math.round(subtotal(cart) * 0.10) : 0;
}
renderCount();
