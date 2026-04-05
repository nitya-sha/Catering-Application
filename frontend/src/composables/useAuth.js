import { ref } from 'vue'

const API_BASE    = 'http://127.0.0.1:8000'
const SESSION_KEY = 'sricaterers_session'
const TOKEN_KEY   = 'jwt_token'

// ── Shared state ───────────────────────────────────────────
const session = ref(JSON.parse(localStorage.getItem(SESSION_KEY) || 'null'))

export function useAuth() {

  const currentUser = session

  // ── Get stored JWT token ───────────────────────────────
  function getToken() {
    return localStorage.getItem(TOKEN_KEY)
  }

  // ── Auth headers helper ────────────────────────────────
  function authHeaders() {
    const token = getToken()
    return {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': `Bearer ${token}` } : {})
    }
  }

  // ── Auth fetch helper — auto logout on 401 ─────────────
  async function authFetch(url, options = {}) {
    const token = getToken()
    const res = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
        ...(options.headers || {})
      }
    })

    // Token expired or invalid — log out and redirect to login
    if (res.status === 401) {
      session.value = null
      localStorage.removeItem(SESSION_KEY)
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem('adminAuth')
      window.location.href = '/login'
      return null
    }

    return res
  }

  // ── Login ──────────────────────────────────────────────
  async function login(phone, password) {
    try {
      const res  = await fetch(`${API_BASE}/api/auth/login`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ phone_number: phone, password }),
      })
      const data = await res.json()
      console.log('Login response:', data)
      console.log('res.ok:', res.ok, 'res.status:', res.status)
      if (!res.ok) return { success: false, message: data.detail || 'Login failed.' }
      

      // Try to get name from localStorage (saved during signup)
      const savedUsers = JSON.parse(localStorage.getItem('sricaterers_users') || '[]')
      const savedUser  = savedUsers.find(u => u.phone === phone)
      const adminNames = {
        '8950474501': 'Nitya Sharma',
        '9176563575': 'Prasanna',
        '9027435408': 'Ritwik',
        '9940148697': 'Vijayakumar',
      }
      const name = savedUser?.name || adminNames[phone] || data.name || ''

      localStorage.setItem(TOKEN_KEY, data.access_token)
      const s = { role: data.role, name, phone, email: '' }
      session.value = s
      localStorage.setItem(SESSION_KEY, JSON.stringify(s))
      return { success: true, role: data.role?.toLowerCase() }
    } catch (e) {
      console.log('Login error:', e)
      return { success: false, message: 'Could not connect to server.' }
    }
  }

  // ── Signup ─────────────────────────────────────────────
  async function signup(name, phone, password) {
    try {
      const res  = await fetch(`${API_BASE}/api/auth/signup`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ name, phone_number: phone, password }),
      })
      const data = await res.json()
      if (!res.ok) return { success: false, message: data.detail || 'Signup failed.' }

      // Save name to localStorage so login can retrieve it later
      const savedUsers = JSON.parse(localStorage.getItem('sricaterers_users') || '[]')
      if (!savedUsers.find(u => u.phone === phone)) {
        savedUsers.push({ name, phone })
        localStorage.setItem('sricaterers_users', JSON.stringify(savedUsers))
      }

      localStorage.setItem(TOKEN_KEY, data.access_token)
      const s = { role: data.role, name, phone, email: '' }
      session.value = s
      localStorage.setItem(SESSION_KEY, JSON.stringify(s))
      return { success: true, role: data.role?.toLowerCase() }
    } catch {
      return { success: false, message: 'Could not connect to server.' }
    }
  }

  // ── Logout ─────────────────────────────────────────────
  function logout() {
    session.value = null
    localStorage.removeItem(SESSION_KEY)
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem('adminAuth')
  }

  // ── Check if logged in ─────────────────────────────────
  function isLoggedIn() {
    return !!session.value && !!getToken()
  }

  function isAdmin() {
    return session.value?.role?.toLowerCase() === 'admin'
  }

  return { currentUser, login, signup, logout, getToken, authHeaders, authFetch, isLoggedIn, isAdmin }
}