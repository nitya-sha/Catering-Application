import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import GetEstimate from '../views/GetEstimate.vue'

const routes = [
  { path: '/', component: Home },
  { path: '/login', component: Login },
  { path: '/register', component: Register },
  { path: '/estimate', component: GetEstimate },
  {
    path: '/admin/dashboard',
    component: AdminDashboard,
    beforeEnter: () => {
      const session = localStorage.getItem('sricaterers_session')
      if (!session) return '/login'
      const user = JSON.parse(session)
      if (user.role !== 'admin') return '/'
    }
  },
  {
    path: '/my-orders',
    component: () => import('../views/MyOrders.vue'),
    beforeEnter: () => {
      if (!localStorage.getItem('sricaterers_session')) return '/login'
    }
  },
  // Keep old admin login route redirecting to unified login
  { path: '/admin/login', redirect: '/login' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router