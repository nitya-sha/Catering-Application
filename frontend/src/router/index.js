import { createRouter, createWebHistory } from 'vue-router'
import AdminLogin from '../views/AdminLogin.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import GetEstimate from '../views/GetEstimate.vue'

const routes = [
  {
    path: '/',
    redirect: '/estimate'
  },
  {
    path: '/estimate',
    component: GetEstimate
  },
  {
    path: '/admin/login',
    component: AdminLogin
  },
  {
    path: '/admin/dashboard',
    component: AdminDashboard,
    beforeEnter: () => {
      if (!localStorage.getItem('adminAuth')) return '/admin/login'
    }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router