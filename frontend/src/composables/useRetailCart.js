// src/composables/useRetailCart.js
// Manages the retail (sweets & savouries) cart in LocalStorage.
// No backend calls happen here — only on checkout.

import { ref, computed } from 'vue'

const CART_KEY = 'sricaterers_retail_cart'

function loadCart() {
  try {
    const saved = localStorage.getItem(CART_KEY)
    return saved ? JSON.parse(saved) : []
  } catch {
    return []
  }
}

function saveCart(items) {
  try {
    localStorage.setItem(CART_KEY, JSON.stringify(items))
  } catch {}
}

// Shared reactive state across all components
const cartLines = ref(loadCart())

export function useRetailCart() {
  // ── Derived state ────────────────────────────────────────
  const cartItems = computed(() => cartLines.value)

  const totalItems = computed(() =>
    cartLines.value.reduce((sum, l) => sum + l.quantity, 0)
  )

  const subtotal = computed(() =>
    cartLines.value.reduce((sum, l) => sum + l.quantity * l.price, 0)
  )

  // ── Mutations ────────────────────────────────────────────
  function getQty(itemId) {
    return cartLines.value.find(l => l.catalog_item_id === itemId)?.quantity || 0
  }

  function addItem(item) {
    // item: { catalog_item_id, item_name, price, unit_measure, category }
    const existing = cartLines.value.find(l => l.catalog_item_id === item.catalog_item_id)
    if (existing) {
      existing.quantity++
    } else {
      cartLines.value.push({ ...item, quantity: 1 })
    }
    saveCart(cartLines.value)
  }

  function removeItem(itemId) {
    cartLines.value = cartLines.value.filter(l => l.catalog_item_id !== itemId)
    saveCart(cartLines.value)
  }

  function increaseQty(itemId) {
    const line = cartLines.value.find(l => l.catalog_item_id === itemId)
    if (line) {
      line.quantity++
      saveCart(cartLines.value)
    }
  }

  function decreaseQty(itemId) {
    const line = cartLines.value.find(l => l.catalog_item_id === itemId)
    if (!line) return
    if (line.quantity <= 1) {
      removeItem(itemId)
    } else {
      line.quantity--
      saveCart(cartLines.value)
    }
  }

  function clearCart() {
    cartLines.value = []
    saveCart([])
  }

  return {
    cartItems,
    totalItems,
    subtotal,
    getQty,
    addItem,
    removeItem,
    increaseQty,
    decreaseQty,
    clearCart,
  }
}
