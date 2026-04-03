<template>
  <div class="min-h-screen bg-[#f5f0e8]">
    <div class="max-w-7xl mx-auto px-6 py-8">

      <AnalyticsPanel v-if="activeTab === 'analytics'" @back="activeTab = 'orders'" />
      <InvoicePanel   v-else-if="activeTab === 'invoice'" @back="activeTab = 'orders'" />
      <MenuPanel      v-else-if="activeTab === 'menu'" @back="activeTab = 'orders'" />

      <template v-else>
        <!-- Header -->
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

        <!-- Tabs -->
        <div class="flex gap-2 mb-6 flex-wrap">
          <button v-for="tab in actionTabs" :key="tab.key" @click="activeTab = tab.key"
            :class="activeTab === tab.key ? 'bg-[#7a1c2e] text-white' : 'bg-white text-[#555] border border-[#ddd] hover:border-[#bbb]'"
            class="px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200">
            {{ tab.label }}
          </button>
        </div>

        <!-- Orders Table -->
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
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">ID</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Customer</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Type</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Items</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Amount</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Date</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Status</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Action</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-[#f5ede4]">
                <tr v-for="req in filteredRequests" :key="req.id" class="hover:bg-[#fdf9f5] transition-colors">
                  <td class="px-4 py-4 font-medium text-[#333]">{{ req.id }}</td>
                  <td class="px-4 py-4">
                    <p class="font-medium text-[#333]">{{ req.customer }}</p>
                    <p class="text-xs text-[#999] mt-0.5">{{ req.phone }}</p>
                  </td>
                  <td class="px-4 py-4">
                    <span :class="req.type === 'Catering' ? 'bg-[#7a1c2e]/10 text-[#7a1c2e]' : 'bg-[#1a1a1a]/10 text-[#333]'"
                      class="px-2.5 py-1 rounded-md text-xs font-semibold">{{ req.type }}</span>
                  </td>
                  <td class="px-4 py-4 text-[#555] max-w-[160px] truncate text-xs">{{ req.items }}</td>
                  <td class="px-4 py-4 font-semibold text-[#333]">₹{{ req.amount.toLocaleString('en-IN') }}</td>
                  <td class="px-4 py-4 text-[#777]">{{ req.date }}</td>
                  <td class="px-4 py-4">
                    <span :class="{
                      'bg-gray-100 text-gray-600':       req.status === 'draft',
                      'bg-amber-100 text-amber-700':     req.status === 'pending',
                      'bg-blue-100 text-blue-700':       req.status === 'confirmed',
                      'bg-emerald-100 text-emerald-700': req.status === 'completed',
                      'bg-red-100 text-red-700':         req.status === 'cancelled',
                    }" class="px-2.5 py-1 rounded-full text-xs font-semibold capitalize">
                      {{ req.status }}
                    </span>
                  </td>
                  <td class="px-4 py-4">
                    <div class="flex items-center gap-2">
                      <!-- Status dropdown -->
                      <select :value="req.status" @change="updateOrderStatus(req.id, $event.target.value)"
                        class="text-xs px-2 py-1.5 rounded-lg border border-[#ddd] bg-white text-[#555]
                               focus:outline-none focus:border-[#7a1c2e] cursor-pointer">
                        <option value="draft">Draft</option>
                        <option value="pending">Pending</option>
                        <option value="confirmed">Confirmed</option>
                        <option value="completed">Completed</option>
                        <option value="cancelled">Cancelled</option>
                      </select>
                      <!-- Edit button — only for catering orders -->
                      <RouterLink v-if="req.type === 'Catering'" :to="`/estimate?edit=${req.id}`"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#7a1c2e]
                               border border-[#7a1c2e]/30 rounded-lg hover:bg-[#7a1c2e]/5 transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                        </svg>
                        Edit
                      </RouterLink>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div v-if="filteredRequests.length === 0" class="text-center py-12 text-[#aaa] text-sm">No service requests found.</div>
        </div>

      </template>
    </div>

    <!-- ══════════════════════════════════════════════
         EDIT ORDER MODAL
    ══════════════════════════════════════════════ -->
    <div v-if="editingOrder" class="fixed inset-0 bg-black/60 z-50 flex items-start justify-center px-4 py-8 overflow-y-auto">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-2xl my-auto">

        <!-- Modal Header -->
        <div class="flex items-center justify-between px-6 py-4 border-b border-[#f0e8de]">
          <div>
            <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
              Edit Order — {{ editingOrder.id }}
            </h3>
            <p class="text-xs text-[#999] mt-0.5">{{ editingOrder.customer }} · {{ editingOrder.functionType }}</p>
          </div>
          <button @click="editingOrder = null" class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8] transition-colors">
            <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <div class="p-6 space-y-6">

          <!-- Basic Info -->
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">Function Type</label>
              <select v-model="editForm.functionType"
                class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                       focus:outline-none focus:border-[#7a1c2e]">
                <option v-for="fn in menuData.functionTypes" :key="fn" :value="fn">{{ fn }}</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">Status</label>
              <select v-model="editForm.status"
                class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                       focus:outline-none focus:border-[#7a1c2e]">
                <option value="draft">Draft</option>
                <option value="pending">Pending</option>
                <option value="confirmed">Confirmed</option>
                <option value="completed">Completed</option>
                <option value="cancelled">Cancelled</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">Start Date</label>
              <input v-model="editForm.startDate" type="date"
                class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                       focus:outline-none focus:border-[#7a1c2e]" />
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">End Date</label>
              <input v-model="editForm.endDate" type="date"
                class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                       focus:outline-none focus:border-[#7a1c2e]" />
            </div>
          </div>

          <!-- Day-wise Menu Editor -->
          <div v-if="editForm.days && editForm.days.length > 0">
            <p class="text-xs font-semibold text-[#555] uppercase tracking-wide mb-3">Day-wise Menu</p>

            <!-- Day tabs -->
            <div class="flex gap-1 mb-4 bg-[#f5f0e8] p-1 rounded-lg overflow-x-auto">
              <button v-for="(day, i) in editForm.days" :key="i"
                @click="editActiveDay = i"
                :class="editActiveDay === i ? 'bg-white text-[#7a1c2e] shadow-sm font-semibold' : 'text-[#888] hover:text-[#555]'"
                class="flex-shrink-0 px-3 py-1.5 rounded-md text-sm font-medium transition-all whitespace-nowrap">
                {{ day.name || `Day ${i + 1}` }}
              </button>
            </div>

            <!-- Day name + guests -->
            <div class="grid grid-cols-2 gap-3 mb-4 bg-[#f9f5f0] border border-[#e8ddd0] rounded-xl p-4">
              <div>
                <label class="block text-xs font-medium text-[#555] mb-1">Day Name <span class="text-[#aaa]">(optional)</span></label>
                <input v-model="editForm.days[editActiveDay].name" type="text" placeholder="e.g. Haldi, Sangeet"
                  class="w-full px-3 py-2 rounded-lg border border-[#ddd] bg-white text-sm focus:outline-none focus:border-[#7a1c2e]" />
              </div>
              <div>
                <label class="block text-xs font-medium text-[#555] mb-1">Guests for this day</label>
                <input v-model.number="editForm.days[editActiveDay].guests" type="number" placeholder="e.g. 100" min="1"
                  class="w-full px-3 py-2 rounded-lg border border-[#ddd] bg-white text-sm focus:outline-none focus:border-[#7a1c2e]" />
              </div>
            </div>

            <!-- Meal tabs -->
            <div class="flex gap-1 mb-4 bg-[#f5f0e8] p-1 rounded-lg">
              <button v-for="meal in meals" :key="meal"
                @click="editActiveMeal = meal"
                :class="editActiveMeal === meal ? 'bg-white text-[#7a1c2e] shadow-sm font-semibold' : 'text-[#888] hover:text-[#555]'"
                class="flex-1 py-1.5 rounded-md text-sm font-medium transition-all">
                {{ meal }}
              </button>
            </div>

            <!-- Menu checkboxes -->
            <div class="space-y-4">
              <div>
                <p class="text-xs font-semibold text-[#777] uppercase tracking-wide mb-2">Main Items</p>
                <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
                  <label v-for="item in currentEditMealData.mainItems" :key="item.id"
                    :class="isEditSelected(item.id) ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e0d8d0] bg-white'"
                    class="flex items-center gap-2 px-3 py-2 rounded-lg border cursor-pointer hover:border-[#7a1c2e]/50 transition-all">
                    <input type="checkbox" :value="item.id"
                      v-model="editForm.days[editActiveDay].selectedItems[editActiveMeal]"
                      class="accent-[#7a1c2e] w-3.5 h-3.5 flex-shrink-0" />
                    <span class="text-[#333] text-xs leading-tight">{{ item.name }}</span>
                    <span class="text-[10px] text-[#aaa] ml-auto">₹{{ item.pricePerPlate }}</span>
                  </label>
                </div>
              </div>
              <div>
                <p class="text-xs font-semibold text-[#777] uppercase tracking-wide mb-2">Accompaniments</p>
                <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
                  <label v-for="item in currentEditMealData.accompaniments" :key="item.id"
                    :class="isEditSelected(item.id) ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e0d8d0] bg-white'"
                    class="flex items-center gap-2 px-3 py-2 rounded-lg border cursor-pointer hover:border-[#7a1c2e]/50 transition-all">
                    <input type="checkbox" :value="item.id"
                      v-model="editForm.days[editActiveDay].selectedItems[editActiveMeal]"
                      class="accent-[#7a1c2e] w-3.5 h-3.5 flex-shrink-0" />
                    <span class="text-[#333] text-xs leading-tight">{{ item.name }}</span>
                    <span class="text-[10px] text-[#aaa] ml-auto">₹{{ item.pricePerPlate }}</span>
                  </label>
                </div>
              </div>
            </div>
          </div>

          <!-- Recalculated total -->
          <div class="bg-[#f9f5f0] border border-[#e8ddd0] rounded-xl p-4 flex items-center justify-between">
            <div>
              <p class="text-xs text-[#999] mb-0.5">Recalculated Total</p>
              <p class="text-2xl font-bold text-[#7a1c2e]" style="font-family: 'Georgia', serif;">
                ₹{{ editGrandTotal.toLocaleString('en-IN') }}
              </p>
            </div>
            <div class="text-right text-xs text-[#aaa]">
              <p>Advance (20%): ₹{{ Math.round(editGrandTotal * 0.2).toLocaleString('en-IN') }}</p>
              <p>Remaining (80%): ₹{{ Math.round(editGrandTotal * 0.8).toLocaleString('en-IN') }}</p>
            </div>
          </div>

        </div>

        <!-- Modal Footer -->
        <div class="flex gap-3 px-6 pb-6">
          <button @click="saveEdit"
            class="flex-1 py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                   rounded-lg text-sm hover:shadow-md transition-all flex items-center justify-center gap-2">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
            </svg>
            Save Changes
          </button>
          <button @click="editingOrder = null"
            class="px-5 py-3 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0] transition-colors">
            Cancel
          </button>
        </div>

      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useOrders } from '../composables/useOrders'
import { useAuth } from '../composables/useAuth'
import AnalyticsPanel from '../components/AnalyticsPanel.vue'
import InvoicePanel from '../components/InvoicePanel.vue'
import MenuPanel from '../components/MenuPanel.vue'

const API_BASE = 'http://127.0.0.1:8000'

const router = useRouter()
const { orders, updateOrderStatus } = useOrders()
const { logout } = useAuth()

const activeFilter   = ref('All')
const activeTab      = ref('orders')
const backendOrders  = ref([])
const loading        = ref(false)

const actionTabs = [
  { key: 'orders',    label: '📋 Orders'    },
  { key: 'analytics', label: '📊 Analytics' },
  { key: 'invoice',   label: '🧾 Invoice'   },
  { key: 'menu',      label: '🍽️ Menu'      },
]

// ── Fetch all leads from backend ───────────────────────────
onMounted(async () => {
  loading.value = true
  try {
    const res = await fetch(`${API_BASE}/api/catering/admin/leads`, {
      headers: { 'Authorization': `Bearer ${localStorage.getItem('jwt_token')}` }
    })
    const data = await res.json()
    if (res.ok && data.data) {
      backendOrders.value = data.data.map(o => ({
        id:           o.id || o.lead_id,
        customer:     o.customer_name  || o.name || '',
        phone:        o.phone_number   || o.phone || '',
        type:         'Catering',
        functionType: o.function_name  || o.function_type || '',
        items:        o.items          || o.function_name || '',
        amount:       o.total_bill_amount || 0,
        date:         o.created_at?.split('T')[0] || o.start_date || '',
        startDate:    o.start_date     || o.dates_of_function?.[0] || '',
        endDate:      o.end_date       || o.dates_of_function?.at(-1) || '',
        status:       o.status?.toLowerCase() || 'pending',
        days:         o.days || [],
        guests:       o.guests || 0,
      }))
    }
  } catch (e) {
    console.warn('Backend unavailable, using localStorage orders')
  } finally {
    loading.value = false
  }
})

// ── Use backend orders if available, else localStorage ─────
const allOrders = computed(() =>
  backendOrders.value.length > 0 ? backendOrders.value : orders.value
)

// ── Stats ──────────────────────────────────────────────────
const completedRevenue = computed(() =>
  allOrders.value.filter(o => o.status === 'completed').reduce((sum, o) => sum + (o.amount || 0), 0)
)
const pendingCount    = computed(() => allOrders.value.filter(o => o.status === 'pending').length)
const uniqueCustomers = computed(() => new Set(allOrders.value.map(o => o.phone)).size)

// ── Filtered table ─────────────────────────────────────────
const filteredRequests = computed(() => {
  if (activeFilter.value === 'All')      return allOrders.value
  if (activeFilter.value === 'Catering') return allOrders.value.filter(o => o.type === 'Catering')
  return allOrders.value.filter(o => o.type === 'Snack')
})

const handleLogout = () => { logout(); router.push('/login') }
</script>