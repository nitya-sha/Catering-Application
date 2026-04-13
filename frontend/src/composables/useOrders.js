// src/composables/useOrders.js
import { ref } from 'vue'
import initialData from '../data/data.json'

const STORAGE_KEY = 'sricaterers_orders'

function loadOrders() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) return JSON.parse(saved)
  } catch {}
  return initialData.orders
}

function saveOrders(orders) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(orders))
  } catch {}
}

const orders = ref(loadOrders())

export function useOrders() {
  function addOrder(order) {
    const lastId = orders.value.length > 0
      ? parseInt(orders.value[orders.value.length - 1].id.replace('SR', ''))
      : 0
    const newId = `SR${String(lastId + 1).padStart(3, '0')}`

    const newOrder = {
      id: newId,
      ...order,
      type: order.type || 'Catering',
      date: order.startDate,
      status: order.status || 'pending'
    }

    orders.value = [...orders.value, newOrder]
    saveOrders(orders.value)
    return newId
  }

  function updateOrderStatus(id, status) {
    orders.value = orders.value.map(o =>
      o.id === id ? { ...o, status } : o
    )
    saveOrders(orders.value)
  }

  function updateOrder(id, payload) {
    orders.value = orders.value.map(o =>
      o.id === id
        ? { ...o, ...payload, id: o.id, date: o.date }  // preserve original id & date
        : o
    )
    saveOrders(orders.value)
  }

  return { orders, addOrder, updateOrderStatus, updateOrder }
}