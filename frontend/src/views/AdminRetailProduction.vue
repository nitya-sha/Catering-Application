<template>
    <div class="min-h-screen bg-[#f5f0e8]">
        <div class="max-w-screen-xl mx-auto px-6 py-8">

            <!-- ── BATCH DETAIL VIEW ── -->
            <template v-if="activeBatch">
                <div class="mb-6">
                    <button @click="activeBatch = null"
                        class="flex items-center gap-1.5 text-sm text-[#555] hover:text-[#7a1c2e] transition-colors mb-3">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                        </svg>
                        Back to Batches
                    </button>
                    <div class="flex items-start justify-between">
                        <div>
                            <h1 class="text-2xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
                                Batch #{{ activeBatch.id }}
                            </h1>
                            <p class="text-[#888] text-sm mt-0.5">
                                Orders from {{ activeBatch.date_range_start }} → {{ activeBatch.date_range_end }} ·
                                Delivery: {{ activeBatch.target_delivery_date }}
                            </p>
                        </div>
                        <!-- Status update -->
                        <div class="flex items-center gap-3">
                            <span class="text-xs font-semibold px-2.5 py-1 rounded-full"
                                :class="statusClass(activeBatch.status)">
                                {{ activeBatch.status }}
                            </span>
                            <div class="relative">
                                <select v-model="newBatchStatus" @change="updateBatchStatus"
                                    class="px-3 py-2 rounded-lg border border-[#ddd] bg-white text-sm focus:outline-none focus:border-[#7a1c2e] appearance-none pr-8 cursor-pointer">
                                    <option value="">Update Status</option>
                                    <option>In Preparation</option>
                                    <option>In Production</option>
                                    <option>Out for Delivery</option>
                                    <option>Delivered</option>
                                </select>
                                <svg class="w-4 h-4 text-[#aaa] absolute right-2 top-1/2 -translate-y-1/2 pointer-events-none"
                                    fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                        d="M19 9l-7 7-7-7" />
                                </svg>
                            </div>
                        </div>
                    </div>
                </div>

                <div v-if="batchDetailLoading" class="flex justify-center py-16">
                    <svg class="w-7 h-7 animate-spin text-[#7a1c2e]" fill="none" viewBox="0 0 24 24">
                        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
                    </svg>
                </div>

                <div v-else class="grid md:grid-cols-[1fr_320px] gap-5">
                    <!-- Left column -->
                    <div class="space-y-5">
                        <!-- Batch Order Summary (aggregated items) -->
                        <div class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm overflow-hidden">
                            <div class="px-6 py-4 border-b border-[#f0e8de] bg-[#faf6f0] flex items-center justify-between">
                                <h2 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">📦 Batch Order Summary</h2>
                                <button @click="printShoppingList"
                                    class="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-[#555] border border-[#ddd] rounded-lg hover:bg-[#f5f0e8] transition-colors">
                                    <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                            d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z" />
                                    </svg>
                                    Print
                                </button>
                            </div>
                            <div class="p-5">
                                <div v-if="aggregatedItems.length" class="space-y-1">
                                    <div v-for="item in aggregatedItems" :key="item.item_name"
                                        class="flex items-center justify-between py-3 border-b border-[#f5ede4] last:border-0">
                                        <div>
                                            <p class="font-medium text-[#333] text-sm">{{ item.item_name }}</p>
                                            <p class="text-xs text-[#aaa]">{{ item.category }} · {{ item.order_count }} order{{ item.order_count !== 1 ? 's' : '' }}</p>
                                        </div>
                                        <div class="text-right">
                                            <p class="font-bold text-[#7a1c2e]">{{ item.total_quantity_needed }} {{ item.unit_measure }}</p>
                                        </div>
                                    </div>
                                </div>
                                <p v-else class="text-sm text-[#aaa] text-center py-8">No aggregated items found.</p>
                            </div>
                        </div>

                        <!-- Chef's Procurement List (manual entry) -->
                        <div class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm overflow-hidden">
                            <div class="px-6 py-4 border-b border-[#f0e8de] bg-[#faf6f0] flex items-center justify-between">
                                <h2 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">🛒 Chef's Shopping List</h2>
                                <button v-if="!procurementEditMode" @click="startProcurementEdit"
                                    class="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-[#555] border border-[#ddd] rounded-lg hover:bg-[#f5f0e8] transition-colors">
                                    <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                            d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                                    </svg>
                                    {{ batchDetail?.chef_shopping_list ? 'Edit' : 'Add' }}
                                </button>
                            </div>
                            <div class="p-5">
                                <!-- View mode -->
                                <template v-if="!procurementEditMode">
                                    <div v-if="batchDetail?.chef_shopping_list" class="space-y-3">
                                        <pre class="whitespace-pre-wrap text-sm text-[#444] font-sans leading-relaxed">{{ batchDetail.chef_shopping_list }}</pre>
                                        <div class="pt-3 border-t border-[#f0e8de] flex items-center justify-between">
                                            <span class="text-sm text-[#777]">Total Procurement Cost</span>
                                            <span class="font-bold text-[#1a1a1a]">₹{{ (batchDetail.total_batch_cost || 0).toLocaleString('en-IN') }}</span>
                                        </div>
                                    </div>
                                    <p v-else class="text-sm text-[#aaa] text-center py-6">
                                        No shopping list added yet. Click <strong>Add</strong> to enter the chef's procurement list.
                                    </p>
                                </template>

                                <!-- Edit mode -->
                                <template v-else>
                                    <div class="space-y-4">
                                        <div>
                                            <label class="block text-xs font-semibold text-[#666] uppercase tracking-wide mb-1.5">Shopping List</label>
                                            <textarea v-model="procurementForm.chef_shopping_list" rows="8"
                                                placeholder="e.g.&#10;- 6 kg Besan&#10;- 2 kg Ghee&#10;- 500g Cardamom"
                                                class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm font-mono focus:outline-none focus:border-[#7a1c2e] resize-y"></textarea>
                                        </div>
                                        <div>
                                            <label class="block text-xs font-semibold text-[#666] uppercase tracking-wide mb-1.5">Total Procurement Cost (₹)</label>
                                            <input v-model.number="procurementForm.total_batch_cost" type="number" min="0" step="0.01"
                                                placeholder="0.00"
                                                class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
                                        </div>
                                        <p v-if="procurementSaveMsg" class="text-xs px-3 py-2 rounded-lg"
                                            :class="procurementSaveMsg.startsWith('Error') ? 'bg-red-50 text-red-600' : 'bg-emerald-50 text-emerald-700'">
                                            {{ procurementSaveMsg }}
                                        </p>
                                        <div class="flex gap-3">
                                            <button @click="saveProcurement" :disabled="procurementSaving"
                                                class="flex-1 py-2.5 bg-[#7a1c2e] text-white font-semibold rounded-lg text-sm hover:bg-[#8f2035] transition-colors disabled:opacity-60">
                                                {{ procurementSaving ? 'Saving…' : 'Save' }}
                                            </button>
                                            <button @click="procurementEditMode = false; procurementSaveMsg = ''"
                                                class="px-4 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0]">
                                                Cancel
                                            </button>
                                        </div>
                                    </div>
                                </template>
                            </div>
                        </div>

                        <!-- Orders in this batch -->
                        <div class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm overflow-hidden">
                            <div class="px-6 py-4 border-b border-[#f0e8de] bg-[#faf6f0]">
                                <h2 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
                                    🧾 Orders in Batch ({{ batchDetail?.order_count || 0 }})
                                </h2>
                            </div>
                            <div class="overflow-x-auto">
                                <table class="w-full text-sm">
                                    <thead>
                                        <tr class="bg-[#faf6f0] border-b border-[#f0e8de]">
                                            <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Order #</th>
                                            <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Customer</th>
                                            <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Delivery Address</th>
                                            <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Amount</th>
                                            <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Status</th>
                                        </tr>
                                    </thead>
                                    <tbody class="divide-y divide-[#f5ede4]">
                                        <tr v-for="order in batchDetail?.orders || []" :key="order.id"
                                            class="hover:bg-[#fdf9f5] transition-colors">
                                            <td class="px-5 py-3 font-medium text-[#333]">#{{ order.id }}</td>
                                            <td class="px-5 py-3">
                                                <p class="font-medium text-[#333]">{{ order.customer_name }}</p>
                                                <p class="text-xs text-[#999]">{{ order.phone_number }}</p>
                                            </td>
                                            <td class="px-5 py-3 text-xs text-[#666] max-w-[200px]">{{ order.delivery_address || '—' }}</td>
                                            <td class="px-5 py-3 font-semibold text-[#333]">₹{{ order.total_cost?.toLocaleString('en-IN') }}</td>
                                            <td class="px-5 py-3">
                                                <span class="px-2 py-1 rounded-full text-xs font-semibold"
                                                    :class="orderStatusClass(order.status)">
                                                    {{ order.status }}
                                                </span>
                                            </td>
                                        </tr>
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>

                    <!-- Sidebar -->
                    <div class="space-y-4">
                        <div class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm p-5 space-y-3">
                            <h3 class="font-bold text-[#1a1a1a] text-sm" style="font-family: 'Georgia', serif;">Batch Details</h3>
                            <div class="space-y-2 text-sm">
                                <div class="flex justify-between">
                                    <span class="text-[#777]">Orders grouped</span>
                                    <span class="font-medium">{{ batchDetail?.order_count || '—' }}</span>
                                </div>
                                <div class="flex justify-between">
                                    <span class="text-[#777]">Order revenue</span>
                                    <span class="font-medium">₹{{ (batchDetail?.orders_revenue || 0).toLocaleString('en-IN') }}</span>
                                </div>
                                <div class="flex justify-between">
                                    <span class="text-[#777]">Procurement cost</span>
                                    <span class="font-medium" :class="batchDetail?.total_batch_cost ? 'text-[#1a1a1a]' : 'text-[#aaa]'">
                                        {{ batchDetail?.total_batch_cost ? '₹' + batchDetail.total_batch_cost.toLocaleString('en-IN') : 'Not set' }}
                                    </span>
                                </div>
                                <div class="flex justify-between">
                                    <span class="text-[#777]">Date range</span>
                                    <span class="font-medium">{{ activeBatch.date_range_start }} → {{ activeBatch.date_range_end }}</span>
                                </div>
                                <div class="flex justify-between">
                                    <span class="text-[#777]">Target delivery</span>
                                    <span class="font-medium text-[#7a1c2e]">{{ activeBatch.target_delivery_date }}</span>
                                </div>
                            </div>
                        </div>

                        <p v-if="statusUpdateMsg" class="text-xs px-4 py-2 rounded-lg"
                            :class="statusUpdateMsg.startsWith('Error') ? 'bg-red-50 text-red-600' : 'bg-emerald-50 text-emerald-700'">
                            {{ statusUpdateMsg }}
                        </p>
                    </div>
                </div>
            </template>

            <!-- ── BATCH LIST VIEW ── -->
            <template v-else>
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
                        <h1 class="text-2xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Production Batches</h1>
                        <p class="text-[#888] text-sm mt-0.5">Group retail orders into kitchen batches and track delivery.</p>
                    </div>
                    <button @click="showCreateModal = true"
                        class="flex items-center gap-2 px-4 py-2.5 bg-[#7a1c2e] text-white text-sm font-semibold rounded-lg hover:bg-[#8f2035] transition-colors shadow-sm">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
                        </svg>
                        Generate Batch
                    </button>
                </div>

                <!-- Status filter tabs -->
                <div class="flex gap-2 mb-5 flex-wrap">
                    <button v-for="s in ['All', 'In Preparation', 'In Production', 'Out for Delivery', 'Delivered']" :key="s"
                        @click="batchStatusFilter = s; fetchBatches()"
                        :class="batchStatusFilter === s ? 'bg-[#7a1c2e] text-white' : 'bg-white text-[#555] border border-[#ddd] hover:border-[#bbb]'"
                        class="px-3 py-1.5 rounded-lg text-xs font-medium transition-all">
                        {{ s }}
                    </button>
                </div>

                <div v-if="loading" class="flex justify-center py-16">
                    <svg class="w-7 h-7 animate-spin text-[#7a1c2e]" fill="none" viewBox="0 0 24 24">
                        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
                    </svg>
                </div>

                <div v-else class="space-y-3">
                    <div v-for="batch in batches" :key="batch.id"
                        class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm p-5 hover:shadow-md transition-shadow cursor-pointer"
                        @click="viewBatchDetail(batch)">
                        <div class="flex items-center justify-between">
                            <div>
                                <div class="flex items-center gap-3 mb-1">
                                    <h3 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Batch #{{ batch.id }}</h3>
                                    <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full" :class="statusClass(batch.status)">
                                        {{ batch.status }}
                                    </span>
                                </div>
                                <p class="text-sm text-[#777]">
                                    Orders {{ batch.date_range_start }} → {{ batch.date_range_end }} ·
                                    Delivery: <strong class="text-[#7a1c2e]">{{ batch.target_delivery_date }}</strong>
                                </p>
                            </div>
                            <div class="text-right">
                                <p class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
                                    ₹{{ (batch.orders_revenue || 0).toLocaleString('en-IN') }}
                                </p>
                                <p class="text-xs text-[#aaa]">{{ batch.order_count }} order{{ batch.order_count !== 1 ? 's' : '' }}</p>
                                <p v-if="batch.total_batch_cost" class="text-xs text-[#888] mt-0.5">
                                    Cost: ₹{{ batch.total_batch_cost.toLocaleString('en-IN') }}
                                </p>
                            </div>
                        </div>
                    </div>

                    <div v-if="!batches.length" class="bg-white rounded-2xl border border-[#e8ddd0] p-12 text-center shadow-sm">
                        <p class="text-[#aaa] text-sm">No batches yet. Create one to group pending orders.</p>
                    </div>
                </div>
            </template>
        </div>

        <!-- ── CREATE BATCH MODAL ── -->
        <div v-if="showCreateModal" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
            <div class="bg-white rounded-2xl shadow-2xl w-full max-w-md">
                <div class="flex items-center justify-between px-6 py-4 border-b border-[#f0e8de]">
                    <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Generate New Batch</h3>
                    <button @click="showCreateModal = false"
                        class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8]">
                        <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>
                <div class="p-6 space-y-4">
                    <p class="text-sm text-[#888]">
                        All unbatched orders placed in this date range will be grouped. Item quantities
                        are automatically summed for the chef's shopping list.
                    </p>
                    <div>
                        <label class="block text-sm font-medium text-[#444] mb-1.5">Orders From</label>
                        <input v-model="createForm.start_date" type="date"
                            class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-[#444] mb-1.5">Orders Until</label>
                        <input v-model="createForm.end_date" type="date" :min="createForm.start_date"
                            class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-[#444] mb-1.5">Target Delivery Date</label>
                        <input v-model="createForm.target_delivery_date" type="date" :min="createForm.end_date"
                            class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
                    </div>

                    <p v-if="createError" class="text-xs text-red-500">{{ createError }}</p>
                    <p v-if="createSuccess" class="text-xs text-emerald-600 font-medium">{{ createSuccess }}</p>

                    <div class="flex gap-3 pt-2">
                        <button @click="createBatch" :disabled="creating"
                            class="flex-1 py-2.5 bg-linear-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold rounded-lg text-sm hover:shadow-md transition-all disabled:opacity-60">
                            {{ creating ? 'Generating...' : 'Generate Batch' }}
                        </button>
                        <button @click="showCreateModal = false"
                            class="px-4 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0]">
                            Cancel
                        </button>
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

// ── State ──────────────────────────────────────────────────
const loading            = ref(true)
const batches            = ref([])
const batchStatusFilter  = ref('All')
const activeBatch        = ref(null)
const batchDetail        = ref(null)
const batchDetailLoading = ref(false)
const newBatchStatus     = ref('')
const statusUpdateMsg    = ref('')

const showCreateModal = ref(false)
const creating        = ref(false)
const createError     = ref('')
const createSuccess   = ref('')
const createForm      = reactive({ start_date: '', end_date: '', target_delivery_date: '' })

// ── Procurement edit state ─────────────────────────────────
const procurementEditMode = ref(false)
const procurementSaving   = ref(false)
const procurementSaveMsg  = ref('')
const procurementForm     = reactive({ chef_shopping_list: '', total_batch_cost: 0 })

// ── Derived ────────────────────────────────────────────────
const aggregatedItems = computed(() => {
    const raw = batchDetail.value?.aggregated_items_json
    if (!raw) return []
    try { return typeof raw === 'string' ? JSON.parse(raw) : raw }
    catch { return [] }
})

// ── Helpers ────────────────────────────────────────────────
function statusClass(status) {
    return {
        'bg-amber-100 text-amber-700':    status === 'In Preparation',
        'bg-blue-100 text-blue-700':      status === 'In Production',
        'bg-purple-100 text-purple-700':  status === 'Out for Delivery',
        'bg-emerald-100 text-emerald-700': status === 'Delivered',
    }
}

function orderStatusClass(status) {
    return {
        'bg-amber-100 text-amber-700':    ['Order Placed', 'New Order', 'Confirmed'].includes(status),
        'bg-purple-100 text-purple-700':  status === 'Processing',
        'bg-indigo-100 text-indigo-700':  status === 'Sent for Delivery',
        'bg-emerald-100 text-emerald-700': status === 'Delivered',
        'bg-red-100 text-red-700':        status === 'Cancelled',
    }
}

// ── Fetch batch list ───────────────────────────────────────
async function fetchBatches() {
    loading.value = true
    try {
        const params = batchStatusFilter.value !== 'All'
            ? `?status_filter=${encodeURIComponent(batchStatusFilter.value)}`
            : ''
        const res  = await authFetch(`${API_BASE}/api/retail/admin/production-batches${params}`)
        const data = await res?.json()
        batches.value = Array.isArray(data) ? data : (data?.data || [])
    } catch (e) {
        console.warn('Could not load batches', e)
    } finally {
        loading.value = false
    }
}

// ── View batch detail ──────────────────────────────────────
async function viewBatchDetail(batch) {
    activeBatch.value        = batch
    newBatchStatus.value     = ''
    statusUpdateMsg.value    = ''
    batchDetail.value        = null
    batchDetailLoading.value = true
    procurementEditMode.value = false
    procurementSaveMsg.value  = ''
    try {
        const res  = await authFetch(`${API_BASE}/api/retail/admin/production-batches/${batch.id}`)
        const data = await res?.json()
        batchDetail.value = data?.data ?? data ?? {}
    } catch (e) {
        console.warn('Could not load batch detail', e)
    } finally {
        batchDetailLoading.value = false
    }
}

// ── Update batch status ────────────────────────────────────
async function updateBatchStatus() {
    if (!newBatchStatus.value) return
    statusUpdateMsg.value = ''
    try {
        const res = await authFetch(
            `${API_BASE}/api/retail/admin/production-batches/${activeBatch.value.id}/status`,
            { method: 'PATCH', body: JSON.stringify({ status: newBatchStatus.value }) }
        )
        const data = await res?.json()
        if (!res || !res.ok) throw new Error(data?.detail || 'Update failed')
        activeBatch.value.status = newBatchStatus.value
        // Refresh order statuses in the detail view
        if (batchDetail.value?.orders) {
            const ORDER_STATUS_MAP = {
                'In Preparation':   'Processing',
                'In Production':    'Processing',
                'Out for Delivery': 'Sent for Delivery',
                'Delivered':        'Delivered',
            }
            const orderStatus = ORDER_STATUS_MAP[newBatchStatus.value]
            if (orderStatus) {
                batchDetail.value.orders = batchDetail.value.orders.map(o =>
                    o.status !== 'Cancelled' ? { ...o, status: orderStatus } : o
                )
            }
        }
        statusUpdateMsg.value = data?.message || `Status updated to "${newBatchStatus.value}".`
        newBatchStatus.value  = ''
        await fetchBatches()
    } catch (e) {
        statusUpdateMsg.value = `Error: ${e.message}`
    }
}

// ── Create batch ───────────────────────────────────────────
async function createBatch() {
    createError.value   = ''
    createSuccess.value = ''
    if (!createForm.start_date || !createForm.end_date || !createForm.target_delivery_date) {
        createError.value = 'Please fill in all dates.'
        return
    }
    creating.value = true
    try {
        const res  = await authFetch(`${API_BASE}/api/retail/admin/production-batches`, {
            method: 'POST',
            body: JSON.stringify({ ...createForm, total_batch_cost: 0 }),
        })
        const data = await res?.json()
        if (!res || !res.ok) throw new Error(data?.detail || 'Failed to create batch.')
        createSuccess.value = `Batch #${data.batch_id} created — ${data.orders_processed} orders grouped.`
        Object.assign(createForm, { start_date: '', end_date: '', target_delivery_date: '' })
        await fetchBatches()
        setTimeout(() => { showCreateModal.value = false; createSuccess.value = '' }, 1800)
    } catch (e) {
        createError.value = e.message
    } finally {
        creating.value = false
    }
}

// ── Procurement edit ───────────────────────────────────────
function startProcurementEdit() {
    procurementForm.chef_shopping_list = batchDetail.value?.chef_shopping_list || ''
    procurementForm.total_batch_cost   = batchDetail.value?.total_batch_cost   || 0
    procurementSaveMsg.value           = ''
    procurementEditMode.value          = true
}

async function saveProcurement() {
    procurementSaving.value  = true
    procurementSaveMsg.value = ''
    try {
        const res  = await authFetch(
            `${API_BASE}/api/retail/admin/production-batches/${activeBatch.value.id}/procurement`,
            { method: 'PATCH', body: JSON.stringify({ ...procurementForm }) }
        )
        const data = await res?.json()
        if (!res || !res.ok) throw new Error(data?.detail || 'Save failed')
        // Update local detail state so view refreshes immediately
        batchDetail.value.chef_shopping_list = procurementForm.chef_shopping_list
        batchDetail.value.total_batch_cost   = procurementForm.total_batch_cost
        procurementSaveMsg.value  = 'Saved.'
        setTimeout(() => { procurementEditMode.value = false; procurementSaveMsg.value = '' }, 800)
    } catch (e) {
        procurementSaveMsg.value = `Error: ${e.message}`
    } finally {
        procurementSaving.value = false
    }
}

// ── Print chef's list ──────────────────────────────────────
function printShoppingList() {
    const batch  = activeBatch.value
    const detail = batchDetail.value

    const summaryRows = aggregatedItems.value
        .map(i => `<tr><td>${i.item_name}</td><td>${i.category || ''}</td><td><strong>${i.total_quantity_needed} ${i.unit_measure}</strong></td><td>${i.order_count} order${i.order_count !== 1 ? 's' : ''}</td></tr>`)
        .join('')

    const procurementSection = detail?.chef_shopping_list
        ? `<h2>Chef's Shopping List</h2>
           <pre style="font-family:Georgia,serif;font-size:13px;white-space:pre-wrap;line-height:1.7;margin:0 0 16px;">${detail.chef_shopping_list}</pre>
           <p style="font-size:14px;"><strong>Total Procurement Cost: ₹${(detail.total_batch_cost || 0).toLocaleString('en-IN')}</strong></p>`
        : `<p style="color:#aaa;font-size:13px;font-style:italic;">No chef's shopping list added yet.</p>`

    const ordersRevenue = (detail?.orders_revenue || 0).toLocaleString('en-IN')

    const html = `
    <html><head><title>Batch #${batch.id} — Production Sheet</title>
    <style>
      body { font-family: Georgia, serif; padding: 36px; color: #1a1a1a; }
      h1   { font-size: 22px; margin-bottom: 4px; }
      h2   { font-size: 16px; margin: 28px 0 10px; border-bottom: 1px solid #ddd; padding-bottom: 6px; }
      p    { font-size: 13px; color: #555; margin: 0 0 6px; }
      table { width: 100%; border-collapse: collapse; margin-top: 10px; }
      th, td { border: 1px solid #ddd; padding: 8px 12px; text-align: left; font-size: 13px; }
      th { background: #f5f0e8; }
      .meta { display: flex; gap: 32px; margin: 10px 0 0; }
      .meta span { font-size: 13px; color: #555; }
      .meta strong { color: #1a1a1a; }
    </style>
    </head><body>
      <h1>Batch #${batch.id} — Production Sheet</h1>
      <div class="meta">
        <span>Orders: <strong>${batch.date_range_start} → ${batch.date_range_end}</strong></span>
        <span>Target Delivery: <strong>${batch.target_delivery_date}</strong></span>
        <span>Status: <strong>${batch.status}</strong></span>
        <span>Order Revenue: <strong>₹${ordersRevenue}</strong></span>
      </div>

      <h2>Batch Order Summary</h2>
      <table>
        <thead><tr><th>Item</th><th>Category</th><th>Total Qty</th><th>Orders</th></tr></thead>
        <tbody>${summaryRows || '<tr><td colspan="4" style="color:#aaa;text-align:center;">No items</td></tr>'}</tbody>
      </table>

      <h2>Chef's Shopping List &amp; Procurement</h2>
      ${procurementSection}
    </body></html>`

    const w = window.open('', '_blank')
    w.document.write(html)
    w.document.close()
    setTimeout(() => { w.print(); w.close() }, 500)
}

onMounted(fetchBatches)
</script>
