<template>
  <div>
    <!-- Header -->
    <div class="mb-2">
      <button @click="$emit('back')"
        class="flex items-center gap-1.5 text-sm text-[#555] hover:text-[#7a1c2e] transition-colors mb-4">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
        </svg>
        Back to Dashboard
      </button>
      <h2 class="text-2xl font-bold text-[#1a1a1a] flex items-center gap-2" style="font-family: 'Georgia', serif;">
        <span class="text-[#7a1c2e]">↗</span> Analytics
      </h2>
      <p class="text-[#888] text-sm mt-1">Revenue trends and enquiry insights</p>
    </div>

    <!-- Summary Cards -->
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 my-6">
      <div v-for="card in summaryCards" :key="card.label"
        class="bg-white rounded-xl border border-[#e8ddd0] p-4 shadow-sm">
        <p class="text-xs text-[#999] uppercase tracking-wide mb-1">{{ card.label }}</p>
        <p class="text-xl font-bold" :class="card.color">{{ card.value }}</p>
        <p class="text-xs text-[#aaa] mt-1">{{ card.sub }}</p>
      </div>
    </div>

    <!-- Row 1: Bar + Line -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-5 mb-5">
      <div class="bg-white rounded-xl border border-[#e8ddd0] p-6 shadow-sm">
        <h3 class="font-semibold text-[#1a1a1a] mb-4 text-sm">Monthly Revenue</h3>
        <div class="relative h-56">
          <canvas ref="revenueChartRef"></canvas>
        </div>
      </div>
      <div class="bg-white rounded-xl border border-[#e8ddd0] p-6 shadow-sm">
        <h3 class="font-semibold text-[#1a1a1a] mb-4 text-sm">Enquiry Trend</h3>
        <div class="relative h-56">
          <canvas ref="enquiryChartRef"></canvas>
        </div>
      </div>
    </div>

    <!-- Row 2: Donut charts -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-5 mb-5">
      <div class="bg-white rounded-xl border border-[#e8ddd0] p-6 shadow-sm">
        <h3 class="font-semibold text-[#1a1a1a] mb-4 text-sm">Requests by Type</h3>
        <div class="flex items-center justify-center gap-8">
          <div class="relative h-44 w-44 flex-shrink-0">
            <canvas ref="typeChartRef"></canvas>
          </div>
          <div class="space-y-3">
            <div class="flex items-center gap-2 text-sm">
              <div class="w-3 h-3 rounded-full bg-[#c47a1e]"></div>
              <span class="text-[#555]">Catering</span>
              <span class="font-bold text-[#333]">{{ cateringPct }}%</span>
            </div>
            <div class="flex items-center gap-2 text-sm">
              <div class="w-3 h-3 rounded-full bg-[#2d5a27]"></div>
              <span class="text-[#555]">Snacks</span>
              <span class="font-bold text-[#333]">{{ snackPct }}%</span>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white rounded-xl border border-[#e8ddd0] p-6 shadow-sm">
        <h3 class="font-semibold text-[#1a1a1a] mb-4 text-sm">Requests by Status</h3>
        <div class="flex items-center justify-center gap-8">
          <div class="relative h-44 w-44 flex-shrink-0">
            <canvas ref="statusChartRef"></canvas>
          </div>
          <div class="space-y-3">
            <div v-for="s in statusBreakdown" :key="s.label" class="flex items-center gap-2 text-sm">
              <div class="w-3 h-3 rounded-full" :style="`background:${s.color}`"></div>
              <span class="text-[#555]">{{ s.label }}</span>
              <span class="font-bold text-[#333]">{{ s.pct }}%</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Top Customers -->
    <div class="bg-white rounded-xl border border-[#e8ddd0] p-6 shadow-sm mb-5">
      <h3 class="font-semibold text-[#1a1a1a] mb-4 text-sm">Top Customers by Order Value</h3>
      <table class="w-full text-sm">
        <thead>
          <tr class="border-b border-[#f0e8de]">
            <th class="text-left py-2 text-xs text-[#999] uppercase tracking-wide font-semibold">Customer</th>
            <th class="text-left py-2 text-xs text-[#999] uppercase tracking-wide font-semibold">Orders</th>
            <th class="text-left py-2 text-xs text-[#999] uppercase tracking-wide font-semibold">Total Value</th>
            <th class="text-left py-2 text-xs text-[#999] uppercase tracking-wide font-semibold">Last Status</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-[#f5ede4]">
          <tr v-for="c in topCustomers" :key="c.phone" class="hover:bg-[#fdf9f5]">
            <td class="py-3">
              <p class="font-medium text-[#333]">{{ c.name }}</p>
              <p class="text-xs text-[#999]">{{ c.phone }}</p>
            </td>
            <td class="py-3 text-[#555]">{{ c.count }}</td>
            <td class="py-3 font-semibold text-[#333]">₹{{ c.total.toLocaleString('en-IN') }}</td>
            <td class="py-3">
              <span :class="{
                'bg-amber-100 text-amber-700': c.lastStatus === 'pending',
                'bg-blue-100 text-blue-700': c.lastStatus === 'confirmed',
                'bg-emerald-100 text-emerald-700': c.lastStatus === 'completed',
                'bg-red-100 text-red-700': c.lastStatus === 'cancelled',
              }" class="px-2 py-0.5 rounded-full text-xs font-semibold capitalize">
                {{ c.lastStatus }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Revenue by Function Type -->
    <div class="bg-white rounded-xl border border-[#e8ddd0] p-6 shadow-sm">
      <h3 class="font-semibold text-[#1a1a1a] mb-4 text-sm">Revenue by Function Type</h3>
      <div class="space-y-4">
        <div v-for="f in revenueByFunction" :key="f.type">
          <div class="flex justify-between text-sm mb-1.5">
            <span class="text-[#555]">{{ f.type }}</span>
            <span class="font-semibold text-[#333]">₹{{ f.amount.toLocaleString('en-IN') }}</span>
          </div>
          <div class="h-2 bg-[#f0e8de] rounded-full overflow-hidden">
            <div class="h-full bg-[#7a1c2e] rounded-full transition-all duration-700"
              :style="`width: ${f.pct}%`"></div>
          </div>
        </div>
        <p v-if="revenueByFunction.length === 0" class="text-[#aaa] text-sm text-center py-4">
          No catering orders yet.
        </p>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useOrders } from '../composables/useOrders'
import { useAuth } from '../composables/useAuth'
import Chart from 'chart.js/auto'

const API_BASE = 'http://127.0.0.1:8000'
const { authFetch } = useAuth()

defineEmits(['back'])
const props = defineProps({ orders: { type: Array, default: () => [] } })
const { orders: localOrders } = useOrders()
const orders = computed(() => props.orders.length > 0 ? props.orders : localOrders.value)
const revenueChartRef = ref(null)
const enquiryChartRef = ref(null)
const typeChartRef = ref(null)
const statusChartRef = ref(null)

let charts = []

const analyticsMonths   = ref([])
const analyticsRevenue  = ref([])
const analyticsEnquiries = ref([])

const totalRevenue = computed(() => orders.value.reduce((s, o) => s + o.amount, 0))
const completedRevenue = computed(() => orders.value.filter(o => o.status === 'completed').reduce((s, o) => s + o.amount, 0))
const avgOrderValue = computed(() => orders.value.length ? Math.round(totalRevenue.value / orders.value.length) : 0)
const conversionRate = computed(() => orders.value.length
  ? Math.round((orders.value.filter(o => o.status === 'completed').length / orders.value.length) * 100) : 0)

const summaryCards = computed(() => [
  { label: 'Total Revenue', value: `₹${totalRevenue.value.toLocaleString('en-IN')}`, color: 'text-[#7a1c2e]', sub: 'All orders combined' },
  { label: 'Completed Revenue', value: `₹${completedRevenue.value.toLocaleString('en-IN')}`, color: 'text-[#2d5a27]', sub: 'Completed orders only' },
  { label: 'Avg Order Value', value: `₹${avgOrderValue.value.toLocaleString('en-IN')}`, color: 'text-[#c47a1e]', sub: 'Per order average' },
  { label: 'Conversion Rate', value: `${conversionRate.value}%`, color: 'text-[#3a5a8a]', sub: 'Completed vs total' },
])

const cateringCount = computed(() => orders.value.filter(o => o.type === 'Catering').length)
const snackCount = computed(() => orders.value.filter(o => o.type === 'Snack').length)
const total = computed(() => orders.value.length || 1)
const cateringPct = computed(() => Math.round((cateringCount.value / total.value) * 100))
const snackPct = computed(() => 100 - cateringPct.value)

const statusBreakdown = computed(() => {
  const colors = { pending: '#f59e0b', confirmed: '#3b82f6', completed: '#10b981', cancelled: '#ef4444' }
  return ['pending', 'confirmed', 'completed', 'cancelled']
    .map(s => ({
      label: s.charAt(0).toUpperCase() + s.slice(1),
      count: orders.value.filter(o => o.status === s).length,
      pct: Math.round((orders.value.filter(o => o.status === s).length / total.value) * 100),
      color: colors[s]
    }))
    .filter(s => s.count > 0)
})

const topCustomers = computed(() => {
  const map = {}
  orders.value.forEach(o => {
    const key = o.phone || o.customer
    if (!map[key]) map[key] = { name: o.customer, phone: o.phone, count: 0, total: 0, lastStatus: o.status }
    map[key].count++
    map[key].total += o.amount
    map[key].lastStatus = o.status
  })
  return Object.values(map).sort((a, b) => b.total - a.total).slice(0, 5)
})

const revenueByFunction = computed(() => {
  const map = {}
  orders.value.filter(o => o.functionType).forEach(o => {
    if (!map[o.functionType]) map[o.functionType] = 0
    map[o.functionType] += o.amount
  })
  const max = Math.max(...Object.values(map), 1)
  return Object.entries(map)
    .map(([type, amount]) => ({ type, amount, pct: Math.round((amount / max) * 100) }))
    .sort((a, b) => b.amount - a.amount)
})

function buildCharts() {
  destroyCharts()

  // Use real API data if available, else empty
  const months = analyticsMonths.value.length > 0 ? analyticsMonths.value : ['No data']
  const rv = analyticsRevenue.value.length > 0 ? analyticsRevenue.value : [0]
  const ev = analyticsEnquiries.value.length > 0 ? analyticsEnquiries.value : [0]
  charts.push(new Chart(revenueChartRef.value, {
    type: 'bar',
    data: {
      labels: months,
      datasets: [{ data: rv, backgroundColor: '#c47a1e', borderRadius: 6, borderSkipped: false }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false }, ticks: { color: '#888', font: { size: 11 } } },
        y: { grid: { color: '#f5ede4' }, ticks: { color: '#888', font: { size: 11 },
          callback: v => v >= 1000000 ? `${v/1000000}M` : v >= 1000 ? `${v/1000}k` : v } }
      }
    }
  }))

  charts.push(new Chart(enquiryChartRef.value, {
    type: 'line',
    data: {
      labels: months,
      datasets: [{ data: ev, borderColor: '#2d5a27', backgroundColor: 'rgba(45,90,39,0.08)',
        pointBackgroundColor: '#2d5a27', pointRadius: 4, tension: 0.4, fill: true }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false }, ticks: { color: '#888', font: { size: 11 } } },
        y: { grid: { color: '#f5ede4' }, ticks: { color: '#888', font: { size: 11 } }, beginAtZero: true }
      }
    }
  }))

  charts.push(new Chart(typeChartRef.value, {
    type: 'doughnut',
    data: {
      labels: ['Catering', 'Snacks'],
      datasets: [{ data: [cateringCount.value || 1, snackCount.value || 1],
        backgroundColor: ['#c47a1e', '#2d5a27'], borderWidth: 0, hoverOffset: 4 }]
    },
    options: { responsive: true, maintainAspectRatio: false, cutout: '65%', plugins: { legend: { display: false } } }
  }))

  const sColors = statusBreakdown.value.map(s => s.color)
  const sData = statusBreakdown.value.map(s => s.count)
  charts.push(new Chart(statusChartRef.value, {
    type: 'doughnut',
    data: {
      labels: statusBreakdown.value.map(s => s.label),
      datasets: [{ data: sData.length ? sData : [1],
        backgroundColor: sColors.length ? sColors : ['#eee'], borderWidth: 0, hoverOffset: 4 }]
    },
    options: { responsive: true, maintainAspectRatio: false, cutout: '65%', plugins: { legend: { display: false } } }
  }))
}

function destroyCharts() {
  charts.forEach(c => c.destroy())
  charts = []
}

onMounted(async () => {
  try {
    const res = await authFetch(`${API_BASE}/api/catering/analytics`)
    const data = await res.json()
    if (res.ok) {
      // Build months list from both revenue and enquiries
      const allMonths = new Set([
        ...(data.monthly_revenue || []).map(d => d.month),
        ...(data.monthly_enquiries || []).map(d => d.month),
      ])
      analyticsMonths.value = [...allMonths].sort()
      analyticsRevenue.value = analyticsMonths.value.map(m => {
        const found = (data.monthly_revenue || []).find(d => d.month === m)
        return found?.amount || 0
      })
      analyticsEnquiries.value = analyticsMonths.value.map(m => {
        const found = (data.monthly_enquiries || []).find(d => d.month === m)
        return found?.count || 0
      })
    }
  } catch (e) { console.warn('Analytics API unavailable', e) }
  setTimeout(buildCharts, 150)
})
onUnmounted(() => destroyCharts())
watch(orders, () => { destroyCharts(); setTimeout(buildCharts, 150) })
</script>