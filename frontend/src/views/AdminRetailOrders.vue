<template>
    <div class="min-h-screen bg-[#f5f0e8]">
        <div class="max-w-screen-xl mx-auto px-6 py-8">

            <!-- Header -->
            <div class="flex items-start justify-between mb-6">
                <div>
                    <button @click="router.push('/admin/dashboard')"
                        class="flex items-center gap-1.5 text-sm text-[#555] hover:text-[#7a1c2e] transition-colors mb-2">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                        </svg>
                        Dashboard
                    </button>
                    <h1 class="text-2xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">All Orders</h1>
                    <p class="text-[#888] text-sm mt-0.5">Catering &amp; Sweets/Savouries orders in one view.</p>
                </div>
                <RouterLink to="/admin/retail/production"
                    class="flex items-center gap-2 px-4 py-2.5 bg-[#2d5a27] text-white text-sm font-semibold rounded-lg hover:bg-[#3a7033] transition-colors shadow-sm">
                    🧺 Production Batches
                </RouterLink>
            </div>

            <!-- Filters -->
            <div class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm p-5 mb-5">
                <!-- Order type filter -->
                <div class="flex gap-2 mb-4">
                    <button v-for="t in ['All', 'Catering', 'Snacks']" :key="t"
                        @click="orderType = t"
                        :class="orderType === t
                            ? 'bg-[#7a1c2e] text-white'
                            : 'bg-white text-[#555] border border-[#ddd] hover:border-[#7a1c2e]/40'"
                        class="px-4 py-1.5 rounded-lg text-sm font-medium transition-all">
                        {{ t }}
                    </button>
                </div>
                <div class="grid sm:grid-cols-3 gap-4">
                    <div>
                        <label class="block text-xs font-medium text-[#555] mb-1.5">Start Date</label>
                        <input v-model="filters.start_date" type="date"
                            class="w-full px-3 py-2 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
                    </div>
                    <div>
                        <label class="block text-xs font-medium text-[#555] mb-1.5">End Date</label>
                        <input v-model="filters.end_date" type="date"
                            class="w-full px-3 py-2 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
                    </div>
                    <div>
                        <label class="block text-xs font-medium text-[#555] mb-1.5">Status</label>
                        <div class="relative">
                            <select v-model="filters.status_filter"
                                class="w-full px-3 py-2 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e] appearance-none">
                                <option value="">All Statuses</option>
                                <option>Pending</option>
                                <option>Confirmed</option>
                                <option>In Preparation</option>
                                <option>Out for Delivery</option>
                                <option>Delivered</option>
                                <option>Completed</option>
                                <option>Cancelled</option>
                            </select>
                            <svg class="w-4 h-4 text-[#aaa] absolute right-2.5 top-1/2 -translate-y-1/2 pointer-events-none"
                                fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                            </svg>
                        </div>
                    </div>
                </div>
                <div class="flex gap-2 mt-4">
                    <button @click="applyFilters"
                        class="px-4 py-2 bg-[#7a1c2e] text-white text-sm font-semibold rounded-lg hover:bg-[#8f2035] transition-colors">
                        Apply Filters
                    </button>
                    <button @click="resetFilters"
                        class="px-4 py-2 border border-[#ddd] text-[#555] text-sm rounded-lg hover:bg-[#f9f5f0] transition-colors">
                        Reset
                    </button>
                </div>
            </div>

            <!-- Summary stats -->
            <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-5">
                <div v-for="stat in stats" :key="stat.label"
                    class="bg-white rounded-xl border border-[#e8ddd0] p-4 shadow-sm">
                    <p class="text-xs text-[#999] uppercase tracking-wide mb-1">{{ stat.label }}</p>
                    <p class="text-xl font-bold text-[#1a1a1a]">{{ stat.value }}</p>
                </div>
            </div>

            <!-- Loading -->
            <div v-if="loading" class="flex justify-center py-16">
                <svg class="w-7 h-7 animate-spin text-[#7a1c2e]" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
                </svg>
            </div>

            <!-- Orders table -->
            <div v-else class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm overflow-hidden">
                <div class="overflow-x-auto">
                    <table class="w-full text-sm">
                        <thead>
                            <tr class="bg-[#faf6f0] border-b border-[#f0e8de]">
                                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Order #</th>
                                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Type</th>
                                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Customer</th>
                                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Summary</th>
                                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Amount</th>
                                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Ordered</th>
                                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Delivery / Event</th>
                                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Status</th>
                                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Payment</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-[#f5ede4]">
                            <tr v-for="order in displayedOrders" :key="`${order.orderType}-${order.id}`"
                                class="hover:bg-[#fdf9f5] transition-colors">
                                <td class="px-5 py-4 font-medium text-[#333]">#{{ order.id }}</td>
                                <td class="px-5 py-4">
                                    <span :class="order.orderType === 'Catering'
                                        ? 'bg-[#7a1c2e]/10 text-[#7a1c2e]'
                                        : 'bg-amber-100 text-amber-700'"
                                        class="px-2.5 py-1 rounded-md text-xs font-semibold whitespace-nowrap">
                                        {{ order.orderType === 'Catering' ? '🍽 Catering' : '🍬 Snacks' }}
                                    </span>
                                </td>
                                <td class="px-5 py-4">
                                    <p class="font-medium text-[#333]">{{ order.customer_name }}</p>
                                    <p class="text-xs text-[#999]">{{ order.phone_number }}</p>
                                </td>
                                <td class="px-5 py-4 text-[#666] max-w-[200px]">
                                    <p class="truncate">{{ order.summary }}</p>
                                </td>
                                <td class="px-5 py-4 font-semibold text-[#333]">
                                    ₹{{ order.total_amount?.toLocaleString('en-IN') }}
                                </td>
                                <td class="px-5 py-4 text-[#777]">{{ order.order_date }}</td>
                                <td class="px-5 py-4 text-[#777]">{{ order.delivery_date || '—' }}</td>
                                <td class="px-5 py-4">
                                    <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full capitalize"
                                        :class="statusClass(order.status)">
                                        {{ order.status }}
                                    </span>
                                </td>
                                <td class="px-5 py-4">
                                    <span class="text-xs font-medium px-2 py-0.5 rounded-full"
                                        :class="order.payment_status === 'Paid'
                                            ? 'bg-emerald-100 text-emerald-700'
                                            : 'bg-amber-100 text-amber-700'">
                                        {{ order.payment_status || 'Pending' }}
                                    </span>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                    <div v-if="!displayedOrders.length" class="text-center py-12 text-[#aaa] text-sm">
                        No orders match your filters.
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../composables/useAuth'

const router = useRouter()
const { authFetch, isAdmin } = useAuth()

const API_BASE = 'http://127.0.0.1:8000'

if (!isAdmin()) router.replace('/')

const loading = ref(true)
const retailOrders   = ref([])
const cateringOrders = ref([])
const orderType = ref('All')

const filters = reactive({
    start_date: '',
    end_date: '',
    status_filter: '',
})

// ── Normalize retail order into unified shape ──────────────
function normalizeRetail(o) {
    const rawStatus = o.status || 'Order Placed'
    const displayStatus = rawStatus === 'Order Placed' ? 'Pending' : rawStatus
    return {
        id:            o.order_id,
        orderType:     'Retail',
        customer_name: o.customer_name || '—',
        phone_number:  o.phone_number  || '—',
        summary:       o.items_summary || '—',
        total_amount:  o.total_cost    || 0,
        order_date:    o.created_at?.split(' ')[0] || o.created_at?.split('T')[0] || '—',
        delivery_date: o.delivery_date || '—',
        status:        displayStatus,
        payment_status: o.payment_made ? 'Paid' : 'Pending',
    }
}

// ── Normalize catering lead into unified shape ─────────────
function normalizeCatering(o) {
    const rawStatus = o.status?.toLowerCase() || ''
    let status = rawStatus
    if (rawStatus === 'new lead' || rawStatus === 'new_lead') status = o.payment_made ? 'Confirmed' : 'Pending'
    else if (rawStatus === 'estimation submitted') status = o.payment_made ? 'Confirmed' : 'Draft'
    else if (rawStatus === 'confirmed') status = 'Confirmed'
    else if (rawStatus === 'completed') status = 'Completed'
    else if (rawStatus === 'cancelled') status = 'Cancelled'
    else if (rawStatus === 'draft') status = 'Draft'
    else status = rawStatus.charAt(0).toUpperCase() + rawStatus.slice(1)

    return {
        id:           o.id || o.lead_id,
        orderType:    'Catering',
        customer_name: o.customer_name || o.name || '—',
        phone_number:  o.phone_number  || o.phone || '—',
        summary:       o.function_name || o.function_type || '—',
        total_amount:  o.total_estimate || o.total_amount || o.total_bill_amount || 0,
        order_date:    o.created_at?.split('T')[0] || o.start_date || '—',
        delivery_date: o.start_date || '—',
        status,
        payment_status: o.payment_made ? 'Paid' : 'Pending',
    }
}

// ── All normalized orders ──────────────────────────────────
const allOrders = computed(() => {
    const retail   = retailOrders.value.map(normalizeRetail)
    const catering = cateringOrders.value.map(normalizeCatering)
    return [...catering, ...retail].sort((a, b) => b.id - a.id)
})

// ── Applied filter state ───────────────────────────────────
const appliedFilters = reactive({ start_date: '', end_date: '', status_filter: '' })

// ── Displayed orders after type + date/status filters ─────
const displayedOrders = computed(() => {
    return allOrders.value.filter(o => {
        if (orderType.value === 'Catering' && o.orderType !== 'Catering') return false
        if (orderType.value === 'Snacks'   && o.orderType !== 'Retail')   return false
        if (appliedFilters.start_date && o.order_date < appliedFilters.start_date) return false
        if (appliedFilters.end_date   && o.order_date > appliedFilters.end_date)   return false
        if (appliedFilters.status_filter &&
            !o.status.toLowerCase().includes(appliedFilters.status_filter.toLowerCase())) return false
        return true
    })
})

const stats = computed(() => {
    const list    = displayedOrders.value
    const revenue = list.reduce((s, o) => s + (o.total_amount || 0), 0)
    const pending = list.filter(o => o.status.toLowerCase() === 'pending').length
    const paid    = list.filter(o => o.payment_status === 'Paid').length
    return [
        { label: 'Total Orders', value: list.length },
        { label: 'Revenue',      value: `₹${revenue.toLocaleString('en-IN')}` },
        { label: 'Pending',      value: pending },
        { label: 'Paid',         value: paid },
    ]
})

function statusClass(s) {
    const sl = s?.toLowerCase() || ''
    if (sl === 'pending')           return 'bg-amber-100 text-amber-700'
    if (sl === 'confirmed')         return 'bg-blue-100 text-blue-700'
    if (sl === 'in preparation')    return 'bg-blue-100 text-blue-700'
    if (sl === 'out for delivery')  return 'bg-purple-100 text-purple-700'
    if (sl === 'delivered')         return 'bg-emerald-100 text-emerald-700'
    if (sl === 'completed')         return 'bg-emerald-100 text-emerald-700'
    if (sl === 'cancelled')         return 'bg-red-100 text-red-700'
    if (sl === 'draft')             return 'bg-gray-100 text-gray-600'
    return 'bg-gray-100 text-gray-600'
}

// ── Fetch both data sources ────────────────────────────────
async function fetchRetailOrders() {
    const params = new URLSearchParams()
    if (appliedFilters.start_date)    params.set('start_date',    appliedFilters.start_date)
    if (appliedFilters.end_date)      params.set('end_date',      appliedFilters.end_date)
    if (appliedFilters.status_filter) params.set('status_filter', appliedFilters.status_filter)
    try {
        const res  = await authFetch(`${API_BASE}/api/retail/admin/orders?${params}`)
        const data = await res?.json()
        retailOrders.value = Array.isArray(data) ? data : []
    } catch (e) {
        console.warn('Could not load retail orders', e)
    }
}

async function fetchCateringOrders() {
    try {
        const res  = await authFetch(`${API_BASE}/api/catering/admin/leads`)
        const data = await res?.json()
        cateringOrders.value = (res?.ok && Array.isArray(data?.data)) ? data.data : []
    } catch (e) {
        console.warn('Could not load catering orders', e)
    }
}

async function fetchAll() {
    loading.value = true
    await Promise.all([fetchRetailOrders(), fetchCateringOrders()])
    loading.value = false
}

function applyFilters() {
    appliedFilters.start_date    = filters.start_date
    appliedFilters.end_date      = filters.end_date
    appliedFilters.status_filter = filters.status_filter
    fetchRetailOrders()
}

function resetFilters() {
    filters.start_date    = ''
    filters.end_date      = ''
    filters.status_filter = ''
    appliedFilters.start_date    = ''
    appliedFilters.end_date      = ''
    appliedFilters.status_filter = ''
    fetchAll()
}

onMounted(fetchAll)
</script>
