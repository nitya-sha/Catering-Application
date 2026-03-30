import { ref } from 'vue'
import initialData from '../data/data.json'

const MENU_KEY = 'sricaterers_menu'

function loadMenu() {
  try {
    const saved = localStorage.getItem(MENU_KEY)
    if (saved) return JSON.parse(saved)
  } catch {}
  return initialData.menuData
}

function saveMenu(data) {
  try { localStorage.setItem(MENU_KEY, JSON.stringify(data)) } catch {}
}

const menuData = ref(loadMenu())

export function useMenu() {

  function updateItemPrice(meal, section, id, price) {
    const items = menuData.value[meal]?.[section]
    if (!items) return
    const item = items.find(i => i.id === id)
    if (item) item.pricePerPlate = price
    saveMenu(menuData.value)
  }

  function addMenuItem(meal, section, name, price) {
    const items = menuData.value[meal]?.[section]
    if (!items) return
    // Generate a unique id
    const newId = `${meal[0].toLowerCase()}${section[0]}${Date.now()}`
    items.push({ id: newId, name, pricePerPlate: price })
    saveMenu(menuData.value)
  }

  function removeMenuItem(meal, section, id) {
    if (!menuData.value[meal]?.[section]) return
    menuData.value[meal][section] = menuData.value[meal][section].filter(i => i.id !== id)
    saveMenu(menuData.value)
  }

  return { menuData, updateItemPrice, addMenuItem, removeMenuItem }
}