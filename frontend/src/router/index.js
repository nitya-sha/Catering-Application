import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import GetEstimate from '../views/GetEstimate.vue'
import Menu from '../views/Menu.vue'
import Snacks from '../views/Snacks.vue'

const routes = [
  { path: '/chat', component: () => import('../views/ChatView.vue') },
  { path: '/', component: Home },
  { path: '/login', component: Login },
  { path: '/register', component: Register },
  { path: '/estimate', component: GetEstimate },
  { path: '/menu', component: Menu },
  { path: '/customize-menu', redirect: '/menu' },
  { path: '/snacks', component: Snacks },
  {
    path: '/admin/dashboard',
    component: AdminDashboard,
    beforeEnter: () => {
      const session = localStorage.getItem('sricaterers_session')
      if (!session) return '/login'
      const user = JSON.parse(session)
      // Fix: case-insensitive role check
      if (user.role?.toLowerCase() !== 'admin') return '/'
    }
  },
  {
    path: '/my-orders',
    component: () => import('../views/MyOrders.vue'),
    beforeEnter: () => {
      if (!localStorage.getItem('sricaterers_session')) return '/login'
    }
  },
  { path: '/admin/login', redirect: '/login' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router