// src/composables/useAuth.js
import { ref, computed } from 'vue'

const USERS_KEY = 'sricaterers_users'
const SESSION_KEY = 'sricaterers_session'

const ADMIN = {
  email: 'admin@vrgroup.in',
  password: 'admin123',
  role: 'admin',
  name: 'Admin'
}

function loadUsers() {
  try {
    const saved = localStorage.getItem(USERS_KEY)
    return saved ? JSON.parse(saved) : []
  } catch { return [] }
}

function saveUsers(users) {
  localStorage.setItem(USERS_KEY, JSON.stringify(users))
}

function loadSession() {
  try {
    const saved = localStorage.getItem(SESSION_KEY)
    return saved ? JSON.parse(saved) : null
  } catch { return null }
}

const session = ref(loadSession())

export function useAuth() {
  const isLoggedIn = computed(() => !!session.value)
  const isAdmin = computed(() => session.value?.role === 'admin')
  const currentUser = computed(() => session.value)

  function login(identifier, password) {
    const isEmail = identifier.includes('@')

    if (isEmail) {
      // Check admin first
      if (identifier === ADMIN.email && password === ADMIN.password) {
        const s = { role: 'admin', name: ADMIN.name, identifier }
        session.value = s
        localStorage.setItem(SESSION_KEY, JSON.stringify(s))
        localStorage.setItem('adminAuth', 'true')
        return { success: true, role: 'admin' }
      }

      // Try customer email login
      const users = loadUsers()
      const user = users.find(u => u.email?.toLowerCase() === identifier.toLowerCase())
      if (!user) {
        return { success: false, message: 'No account found with this email address.' }
      }
      if (user.password !== password) {
        return { success: false, message: 'Incorrect password.' }
      }
      const s = { role: 'customer', name: user.name, phone: user.phone, email: user.email }
      session.value = s
      localStorage.setItem(SESSION_KEY, JSON.stringify(s))
      return { success: true, role: 'customer' }
    }

    // Phone number login
    const users = loadUsers()
    const phone = identifier.replace(/\s+/g, '')
    const user = users.find(u => u.phone.replace(/\s+/g, '') === phone)

    if (!user) {
      return { success: false, message: 'No account found with this phone number. Please register first.' }
    }
    if (user.password !== password) {
      return { success: false, message: 'Incorrect password.' }
    }

    const s = { role: 'customer', name: user.name, phone: user.phone, email: user.email }
    session.value = s
    localStorage.setItem(SESSION_KEY, JSON.stringify(s))
    return { success: true, role: 'customer' }
  }

  function register(name, phone, email, password) {
    const users = loadUsers()
    const cleanPhone = phone.replace(/\s+/g, '')

    if (users.find(u => u.phone.replace(/\s+/g, '') === cleanPhone)) {
      return { success: false, message: 'An account with this phone number already exists.' }
    }
    if (users.find(u => u.email?.toLowerCase() === email.toLowerCase())) {
      return { success: false, message: 'An account with this email already exists.' }
    }

    const newUser = { name, phone: cleanPhone, email, password }
    users.push(newUser)
    saveUsers(users)

    const s = { role: 'customer', name, phone: cleanPhone, email }
    session.value = s
    localStorage.setItem(SESSION_KEY, JSON.stringify(s))
    return { success: true, role: 'customer' }
  }

  function logout() {
    session.value = null
    localStorage.removeItem(SESSION_KEY)
    localStorage.removeItem('adminAuth')
  }

  return { session, isLoggedIn, isAdmin, currentUser, login, register, logout }
}