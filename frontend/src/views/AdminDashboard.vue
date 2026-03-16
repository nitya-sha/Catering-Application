<template>
  <div class="min-h-screen bg-[#f5f0e8]">
    <div class="max-w-7xl mx-auto px-6 py-8">

      <!-- Page Header -->
      <div class="flex items-start justify-between mb-8">
        <div>
          <h1 class="text-3xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Admin Dashboard</h1>
          <p class="text-[#888] text-sm mt-1">Manage orders, analytics &amp; invoices</p>
        </div>
        <button @click="handleLogout"
          class="flex items-center gap-2 px-4 py-2 bg-white border border-[#ddd] rounded-lg text-sm
                 text-[#555] hover:bg-[#f8f8f8] transition-all shadow-sm">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
          </svg>
          Logout
        </button>
      </div>

      <!-- Stat Cards -->
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <div class="bg-white rounded-xl border border-[#e8ddd0] p-5 shadow-sm">
          <div class="flex items-center gap-4">
            <div class="w-12 h-12 rounded-xl bg-[#7a1c2e] flex items-center justify-center flex-shrink-0">
              <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M9 8h6m-5 0a3 3 0 110 6H9l3 3m-3-6h6m6 1a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <div>
              <p class="text-xs text-[#999] font-medium uppercase tracking-wide">Revenue</p>
              <p class="text-xl font-bold text-[#1a1a1a] mt-0.5">₹{{ completedRevenue.toLocaleString('en-IN') }}</p>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl border border-[#e8ddd0] p-5 shadow-sm">
          <div class="flex items-center gap-4">
            <div class="w-12 h-12 rounded-xl bg-[#2d5a27] flex items-center justify-center flex-shrink-0">
              <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            </div>
            <div>
              <p class="text-xs text-[#999] font-medium uppercase tracking-wide">Total Requests</p>
              <p class="text-xl font-bold text-[#1a1a1a] mt-0.5">{{ orders.length }}</p>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl border border-[#e8ddd0] p-5 shadow-sm">
          <div class="flex items-center gap-4">
            <div class="w-12 h-12 rounded-xl bg-[#c47a1e] flex items-center justify-center flex-shrink-0">
              <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <div>
              <p class="text-xs text-[#999] font-medium uppercase tracking-wide">Pending</p>
              <p class="text-xl font-bold text-[#1a1a1a] mt-0.5">{{ pendingCount }}</p>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl border border-[#e8ddd0] p-5 shadow-sm">
          <div class="flex items-center gap-4">
            <div class="w-12 h-12 rounded-xl bg-[#3a5a8a] flex items-center justify-center flex-shrink-0">
              <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
            </div>
            <div>
              <p class="text-xs text-[#999] font-medium uppercase tracking-wide">Customers</p>
              <p class="text-xl font-bold text-[#1a1a1a] mt-0.5">{{ uniqueCustomers }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Action Tabs -->
      <div class="flex gap-2 mb-6 flex-wrap">
        <button v-for="tab in actionTabs" :key="tab.key" @click="activeTab = tab.key"
          :class="activeTab === tab.key ? 'bg-[#7a1c2e] text-white' : 'bg-white text-[#555] border border-[#ddd] hover:border-[#bbb]'"
          class="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200">
          {{ tab.label }}
        </button>
      </div>

      <!-- Analytics Panel -->
      <div v-if="activeTab === 'analytics'" class="bg-white rounded-xl border border-[#e8ddd0] p-6 shadow-sm mb-6">
        <h2 class="text-lg font-semibold text-[#1a1a1a] mb-4" style="font-family: 'Georgia', serif;">Revenue Overview</h2>
        <div class="grid grid-cols-3 gap-6">
          <div class="text-center p-4 bg-[#f9f5f0] rounded-lg">
            <p class="text-xs text-[#999] uppercase tracking-wide mb-1">Completed Revenue</p>
            <p class="text-2xl font-bold text-[#7a1c2e]">₹{{ completedRevenue.toLocaleString('en-IN') }}</p>
          </div>
          <div class="text-center p-4 bg-[#f9f5f0] rounded-lg">
            <p class="text-xs text-[#999] uppercase tracking-wide mb-1">Catering Orders</p>
            <p class="text-2xl font-bold text-[#2d5a27]">{{ cateringCount }}</p>
          </div>
          <div class="text-center p-4 bg-[#f9f5f0] rounded-lg">
            <p class="text-xs text-[#999] uppercase tracking-wide mb-1">Snack Orders</p>
            <p class="text-2xl font-bold text-[#c47a1e]">{{ snackCount }}</p>
          </div>
        </div>
      </div>

      <!-- Invoice Panel -->
      <div v-if="activeTab === 'invoice'" class="bg-white rounded-xl border border-[#e8ddd0] p-6 shadow-sm mb-6">
        <h2 class="text-lg font-semibold text-[#1a1a1a] mb-4" style="font-family: 'Georgia', serif;">Invoices</h2>
        <div class="space-y-3">
          <div v-for="order in completedOrders" :key="order.id"
            class="flex items-center justify-between p-4 bg-[#f9f5f0] rounded-lg border border-[#e8ddd0]">
            <div>
              <p class="font-medium text-[#333] text-sm">{{ order.id }} — {{ order.customer }}</p>
              <p class="text-xs text-[#888] mt-0.5 max-w-xs truncate">{{ order.items }}</p>
              <p class="text-xs text-[#aaa]">{{ order.date }}</p>
            </div>
            <div class="flex items-center gap-3">
              <span class="font-semibold text-[#1a1a1a] text-sm">₹{{ order.amount.toLocaleString('en-IN') }}</span>
              <button class="px-3 py-1.5 bg-[#2d5a27] text-white text-xs font-medium rounded-lg hover:bg-[#3a7033] transition-colors">
                Download
              </button>
            </div>
          </div>
          <p v-if="completedOrders.length === 0" class="text-[#aaa] text-sm text-center py-6">No completed orders yet.</p>
        </div>
      </div>

      <!-- Service Requests Table -->
      <div v-if="activeTab === 'orders'" class="bg-white rounded-xl border border-[#e8ddd0] shadow-sm overflow-hidden">
        <div class="px-6 py-4 border-b border-[#f0e8de] flex items-center justify-between">
          <h2 class="text-lg font-semibold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">All Service Requests</h2>
          <div class="flex gap-2">
            <button v-for="filter in ['All', 'Catering', 'Snacks']" :key="filter"
              @click="activeFilter = filter"
              :class="activeFilter === filter ? 'bg-[#f5f0e8] text-[#7a1c2e] font-semibold border border-[#ddd]' : 'text-[#888] hover:text-[#555]'"
              class="px-3 py-1.5 rounded-lg text-sm transition-all duration-150">
              {{ filter }}
            </button>
          </div>
        </div>

        <div class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="bg-[#faf6f0] border-b border-[#f0e8de]">
                <th class="text-left px-6 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">ID</th>
                <th class="text-left px-6 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Customer</th>
                <th class="text-left px-6 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Type</th>
                <th class="text-left px-6 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Items</th>
                <th class="text-left px-6 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Amount</th>
                <th class="text-left px-6 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Date</th>
                <th class="text-left px-6 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Status</th>
                <th class="text-left px-6 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Action</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#f5ede4]">
              <tr v-for="req in filteredRequests" :key="req.id" class="hover:bg-[#fdf9f5] transition-colors">
                <td class="px-6 py-4 font-medium text-[#333]">{{ req.id }}</td>
                <td class="px-6 py-4">
                  <p class="font-medium text-[#333]">{{ req.customer }}</p>
                  <p class="text-xs text-[#999] mt-0.5">{{ req.phone }}</p>
                </td>
                <td class="px-6 py-4">
                  <span :class="req.type === 'Catering' ? 'bg-[#7a1c2e]/10 text-[#7a1c2e]' : 'bg-[#1a1a1a]/10 text-[#333]'"
                    class="px-2.5 py-1 rounded-md text-xs font-semibold">{{ req.type }}</span>
                </td>
                <td class="px-6 py-4 text-[#555] max-w-[180px] truncate text-xs">{{ req.items }}</td>
                <td class="px-6 py-4 font-semibold text-[#333]">₹{{ req.amount.toLocaleString('en-IN') }}</td>
                <td class="px-6 py-4 text-[#777]">{{ req.date }}</td>
                <td class="px-6 py-4">
                  <span :class="{
                    'bg-amber-100 text-amber-700': req.status === 'pending',
                    'bg-blue-100 text-blue-700': req.status === 'confirmed',
                    'bg-emerald-100 text-emerald-700': req.status === 'completed',
                    'bg-red-100 text-red-700': req.status === 'cancelled',
                  }" class="px-2.5 py-1 rounded-full text-xs font-semibold capitalize">
                    {{ req.status }}
                  </span>
                </td>
                <td class="px-6 py-4">
                  <select :value="req.status" @change="updateOrderStatus(req.id, $event.target.value)"
                    class="text-xs px-2 py-1.5 rounded-lg border border-[#ddd] bg-white text-[#555] focus:outline-none focus:border-[#7a1c2e] cursor-pointer">
                    <option value="pending">Pending</option>
                    <option value="confirmed">Confirmed</option>
                    <option value="completed">Completed</option>
                    <option value="cancelled">Cancelled</option>
                  </select>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-if="filteredRequests.length === 0" class="text-center py-12 text-[#aaa] text-sm">No service requests found.</div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useOrders } from '../composables/useOrders'

const router = useRouter()
const { orders, updateOrderStatus } = useOrders()

const activeFilter = ref('All')
const activeTab = ref('orders')

const actionTabs = [
  { key: 'orders', label: '📋 Orders' },
  { key: 'analytics', label: '📊 Analytics' },
  { key: 'invoice', label: '🧾 Invoice' },
]

const completedRevenue = computed(() =>
  orders.value.filter(o => o.status === 'completed').reduce((sum, o) => sum + o.amount, 0)
)
const pendingCount = computed(() => orders.value.filter(o => o.status === 'pending').length)
const uniqueCustomers = computed(() => new Set(orders.value.map(o => o.phone)).size)
const cateringCount = computed(() => orders.value.filter(o => o.type === 'Catering').length)
const snackCount = computed(() => orders.value.filter(o => o.type === 'Snack').length)
const completedOrders = computed(() => orders.value.filter(o => o.status === 'completed'))

const filteredRequests = computed(() => {
  if (activeFilter.value === 'All') return orders.value
  if (activeFilter.value === 'Catering') return orders.value.filter(o => o.type === 'Catering')
  return orders.value.filter(o => o.type === 'Snack')
})

const handleLogout = () => {
  localStorage.removeItem('adminAuth')
  router.push('/admin/login')
}
</script>