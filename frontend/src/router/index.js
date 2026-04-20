import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import GetEstimate from '../views/GetEstimate.vue'
import Menu from '../views/Menu.vue'
import Retail from '../views/Retail.vue'

// ── Auth guard helpers ─────────────────────────────────────
function requireAuth() {
  if (!localStorage.getItem('sricaterers_session')) return '/login'
}

function requireAdmin() {
  const session = localStorage.getItem('sricaterers_session')
  if (!session) return '/login'
  const user = JSON.parse(session)
  if (user.role?.toLowerCase() !== 'admin') return '/'
}

// ── Routes ─────────────────────────────────────────────────
const routes = [
  { path: '/chat', component: () => import('../views/ChatView.vue'), beforeEnter: requireAdmin },
  { path: '/', component: Home },
  { path: '/login', component: Login },
  { path: '/register', component: Register },
  { path: '/menu', component: Menu },
  { path: '/customize-menu', redirect: '/menu' },

  // ── Catering estimate: walkin=true is admin-only; otherwise requires login ──
  {
    path: '/estimate',
    component: GetEstimate,
    beforeEnter: (to) => {
      const session = localStorage.getItem('sricaterers_session')
      if (!session) return '/login'
      if (to.query.walkin === 'true') {
        const user = JSON.parse(session)
        if (user.role?.toLowerCase() !== 'admin') return '/'
      }
    },
  },

  // ── Retail storefront — PUBLIC browsing, auth only at checkout ──
  { path: '/retail', component: Retail },

  // ── Retail: Phase 2 — customer auth required ─────────────
  {
    path: '/retail/checkout',
    component: () => import('../views/RetailCheckout.vue'),
    beforeEnter: requireAuth,
  },
  {
    path: '/retail/my-orders',
    redirect: '/my-orders?tab=retail',
  },
  {
    path: '/retail/my-orders/:id',
    component: () => import('../views/RetailOrderDetail.vue'),
    beforeEnter: requireAuth,
  },

  // ── Catering customer dashboard ──────────────────────────
  {
    path: '/my-orders',
    component: () => import('../views/MyOrders.vue'),
    beforeEnter: requireAuth,
  },

  // ── Admin: catering dashboard ────────────────────────────
  {
    path: '/admin/dashboard',
    component: AdminDashboard,
    beforeEnter: requireAdmin,
  },

  // ── Admin: retail backoffice — Phase 3 ───────────────────
  {
    path: '/admin/retail/catalog',
    component: () => import('../views/AdminRetailCatalog.vue'),
    beforeEnter: requireAdmin,
  },
  {
    path: '/admin/retail/orders',
    component: () => import('../views/AdminRetailOrders.vue'),
    beforeEnter: requireAdmin,
  },
  {
    path: '/admin/retail/production',
    component: () => import('../views/AdminRetailProduction.vue'),
    beforeEnter: requireAdmin,
  },

  // ── Redirects ────────────────────────────────────────────
  { path: '/admin/login', redirect: '/login' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
