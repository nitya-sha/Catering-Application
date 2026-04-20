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
                                Orders from {{ activeBatch.start_date }} → {{ activeBatch.end_date }} ·
                                Delivery: {{ activeBatch.target_delivery_date }}
                            </p>
                        </div>
                        <!-- Status update dropdown -->
                        <div class="flex items-center gap-3">
                            <span class="text-xs font-semibold px-2.5 py-1 rounded-full"
                                :class="statusClass(activeBatch.status)">
                                {{ activeBatch.status }}
                            </span>
                            <div class="relative">
                                <select v-model="newBatchStatus" @change="updateBatchStatus"
                                    class="px-3 py-2 rounded-lg border border-[#ddd] bg-white text-sm focus:outline-none focus:border-[#7a1c2e] appearance-none pr-8 cursor-pointer">
                                    <option value="">Update Status</option>
                                    <option>Planned</option>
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
                        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4">
                        </circle>
                        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
                    </svg>
                </div>

                <div v-else class="grid md:grid-cols-[1fr_300px] gap-5">
                    <!-- Chef's Shopping List -->
                    <div class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm overflow-hidden">
                        <div class="px-6 py-4 border-b border-[#f0e8de] bg-[#faf6f0] flex items-center justify-between">
                            <h2 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">🧾 Chef's
                                Shopping List</h2>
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
                            <div v-if="aggregatedItems.length" class="space-y-2">
                                <div v-for="item in aggregatedItems" :key="item.item_name"
                                    class="flex items-center justify-between py-3 border-b border-[#f5ede4] last:border-0">
                                    <div>
                                        <p class="font-medium text-[#333] text-sm">{{ item.item_name }}</p>
                                        <p class="text-xs text-[#aaa]">{{ item.category }}</p>
                                    </div>
                                    <div class="text-right">
                                        <p class="font-bold text-[#7a1c2e]">{{ item.total_quantity }} {{
                                            item.unit_measure }}</p>
                                        <p class="text-xs text-[#aaa]">across {{ item.order_count }} orders</p>
                                    </div>
                                </div>
                            </div>
                            <p v-else class="text-sm text-[#aaa] text-center py-8">No aggregated items found.</p>
                        </div>
                    </div>

                    <!-- Batch Info sidebar -->
                    <div class="space-y-4">
                        <div class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm p-5 space-y-3">
                            <h3 class="font-bold text-[#1a1a1a] text-sm" style="font-family: 'Georgia', serif;">Batch
                                Details</h3>
                            <div class="space-y-2 text-sm">
                                <div class="flex justify-between">
                                    <span class="text-[#777]">Orders grouped</span>
                                    <span class="font-medium">{{ batchDetail?.order_count || '—' }}</span>
                                </div>
                                <div class="flex justify-between">
                                    <span class="text-[#777]">Total value</span>
                                    <span class="font-medium">₹{{ batchDetail?.total_batch_cost?.toLocaleString('en-IN')
                                        || '—' }}</span>
                                </div>
                                <div class="flex justify-between">
                                    <span class="text-[#777]">Date range</span>
                                    <span class="font-medium">{{ activeBatch.start_date }} → {{ activeBatch.end_date
                                        }}</span>
                                </div>
                                <div class="flex justify-between">
                                    <span class="text-[#777]">Target delivery</span>
                                    <span class="font-medium text-[#7a1c2e]">{{ activeBatch.target_delivery_date
                                        }}</span>
                                </div>
                            </div>
                        </div>

                        <p v-if="statusUpdateMsg" class="text-xs px-4 py-2 rounded-lg"
                            :class="statusUpdateMsg.includes('Error') ? 'bg-red-50 text-red-600' : 'bg-emerald-50 text-emerald-700'">
                            {{ statusUpdateMsg }}
                        </p>
                    </div>
                </div>
            </template>

            <!-- ── BATCH LIST VIEW ── -->
            <template v-else>
                <div class="flex items-start justify-between mb-6">
                    <div>
                        <button @click="router.push('/admin/retail/orders')"
                            class="flex items-center gap-1.5 text-sm text-[#555] hover:text-[#7a1c2e] transition-colors mb-2">
                            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                    d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                            </svg>
                            Retail Orders
                        </button>
                        <h1 class="text-2xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Production
                            Batches</h1>
                        <p class="text-[#888] text-sm mt-0.5">Group orders into kitchen batches and track delivery.</p>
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
                    <button v-for="s in ['All', 'Planned', 'In Production', 'Out for Delivery', 'Delivered']" :key="s"
                        @click="batchStatusFilter = s; fetchBatches()" :class="batchStatusFilter === s
                            ? 'bg-[#7a1c2e] text-white'
                            : 'bg-white text-[#555] border border-[#ddd] hover:border-[#bbb]'"
                        class="px-3 py-1.5 rounded-lg text-xs font-medium transition-all">
                        {{ s }}
                    </button>
                </div>

                <div v-if="loading" class="flex justify-center py-16">
                    <svg class="w-7 h-7 animate-spin text-[#7a1c2e]" fill="none" viewBox="0 0 24 24">
                        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4">
                        </circle>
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
                                    <h3 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Batch
                                        #{{ batch.id }}</h3>
                                    <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full"
                                        :class="statusClass(batch.status)">
                                        {{ batch.status }}
                                    </span>
                                </div>
                                <p class="text-sm text-[#777]">
                                    Orders {{ batch.start_date }} → {{ batch.end_date }} ·
                                    Delivery: <strong class="text-[#7a1c2e]">{{ batch.target_delivery_date }}</strong>
                                </p>
                            </div>
                            <div class="text-right">
                                <p class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
                                    ₹{{ batch.total_batch_cost?.toLocaleString('en-IN') }}
                                </p>
                                <p class="text-xs text-[#aaa]">{{ batch.order_count || '?' }} orders</p>
                            </div>
                        </div>
                    </div>

                    <div v-if="!batches.length"
                        class="bg-white rounded-2xl border border-[#e8ddd0] p-12 text-center shadow-sm">
                        <p class="text-[#aaa] text-sm">No batches yet. Create one to group pending orders.</p>
                    </div>
                </div>
            </template>
        </div>

        <!-- ── CREATE BATCH MODAL ── -->
        <div v-if="showCreateModal" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
            <div class="bg-white rounded-2xl shadow-2xl w-full max-w-md">
                <div class="flex items-center justify-between px-6 py-4 border-b border-[#f0e8de]">
                    <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Generate New
                        Batch</h3>
                    <button @click="showCreateModal = false"
                        class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8]">
                        <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>
                <div class="p-6 space-y-4">
                    <p class="text-sm text-[#888]">Select the order date range to group into this batch.</p>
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
                    <p class="text-xs text-[#aaa]">
                        All pending orders placed between these dates will be grouped. Customers will be notified of the
                        delivery date.
                    </p>

                    <p v-if="createError" class="text-xs text-red-500">{{ createError }}</p>

                    <div class="flex gap-3 pt-2">
                        <button @click="createBatch" :disabled="creating"
                            class="flex-1 py-2.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold rounded-lg text-sm hover:shadow-md transition-all disabled:opacity-60">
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
const loading = ref(true)
const batches = ref([])
const batchStatusFilter = ref('All')
const activeBatch = ref(null)        // When viewing a batch detail
const batchDetail = ref(null)
const batchDetailLoading = ref(false)
const newBatchStatus = ref('')
const statusUpdateMsg = ref('')

const showCreateModal = ref(false)
const creating = ref(false)
const createError = ref('')
const createForm = reactive({
    start_date: '',
    end_date: '',
    target_delivery_date: '',
    total_batch_cost: 0,
})

// ── Derived ────────────────────────────────────────────────
const aggregatedItems = computed(() => {
    if (!batchDetail.value?.aggregated_items_json) return []
    try {
        return typeof batchDetail.value.aggregated_items_json === 'string'
            ? JSON.parse(batchDetail.value.aggregated_items_json)
            : batchDetail.value.aggregated_items_json
    } catch { return [] }
})

// ── Helpers ────────────────────────────────────────────────
function statusClass(status) {
    return {
        'bg-gray-100 text-gray-600': status === 'Planned',
        'bg-blue-100 text-blue-700': status === 'In Production',
        'bg-purple-100 text-purple-700': status === 'Out for Delivery',
        'bg-emerald-100 text-emerald-700': status === 'Delivered',
    }
}

// ── Fetch batch list ───────────────────────────────────────
async function fetchBatches() {
    loading.value = true
    try {
        const params = batchStatusFilter.value !== 'All'
            ? `?status_filter=${encodeURIComponent(batchStatusFilter.value)}`
            : ''
        const res = await authFetch(`${API_BASE}/api/retail/admin/production-batches${params}`)
        const data = await res?.json()
        batches.value = Array.isArray(data) ? data : []
    } catch (e) {
        console.warn('Could not load batches', e)
    } finally {
        loading.value = false
    }
}

// ── View batch detail ──────────────────────────────────────
async function viewBatchDetail(batch) {
    activeBatch.value = batch
    newBatchStatus.value = ''
    statusUpdateMsg.value = ''
    batchDetail.value = null
    batchDetailLoading.value = true
    try {
        const res = await authFetch(`${API_BASE}/api/retail/admin/production-batches/${batch.id}`)
        batchDetail.value = await res?.json()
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
        if (!res || !res.ok) throw new Error('Update failed')
        activeBatch.value.status = newBatchStatus.value
        statusUpdateMsg.value = `Status updated to "${newBatchStatus.value}". Customers notified.`
        newBatchStatus.value = ''
        await fetchBatches()
    } catch (e) {
        statusUpdateMsg.value = 'Error: Could not update status.'
    }
}

// ── Create batch ───────────────────────────────────────────
async function createBatch() {
    createError.value = ''
    if (!createForm.start_date || !createForm.end_date || !createForm.target_delivery_date) {
        createError.value = 'Please fill in all dates.'
        return
    }
    creating.value = true
    try {
        const res = await authFetch(`${API_BASE}/api/retail/admin/production-batches`, {
            method: 'POST',
            body: JSON.stringify({ ...createForm }),
        })
        if (!res || !res.ok) {
            const err = await res?.json()
            throw new Error(err?.detail || 'Failed to create batch.')
        }
        showCreateModal.value = false
        Object.assign(createForm, { start_date: '', end_date: '', target_delivery_date: '', total_batch_cost: 0 })
        await fetchBatches()
    } catch (e) {
        createError.value = e.message
    } finally {
        creating.value = false
    }
}

// ── Print chef's list ──────────────────────────────────────
function printShoppingList() {
    const rows = aggregatedItems.value
        .map(i => `<tr><td>${i.item_name}</td><td>${i.category}</td><td><strong>${i.total_quantity} ${i.unit_measure}</strong></td><td>${i.order_count} orders</td></tr>`)
        .join('')
    const html = `
    <html><head><title>Chef's Shopping List — Batch #${activeBatch.value.id}</title>
    <style>body{font-family:Georgia,serif;padding:30px;} h1{font-size:22px;} table{width:100%;border-collapse:collapse;margin-top:16px;} th,td{border:1px solid #ddd;padding:8px 12px;text-align:left;font-size:13px;} th{background:#f5f0e8;}</style>
    </head><body>
    <h1>Chef's Shopping List — Batch #${activeBatch.value.id}</h1>
    <p>Delivery: <strong>${activeBatch.value.target_delivery_date}</strong> | Orders: ${activeBatch.value.start_date} → ${activeBatch.value.end_date}</p>
    <table><thead><tr><th>Item</th><th>Category</th><th>Total Qty</th><th>Orders</th></tr></thead><tbody>${rows}</tbody></table>
    </body></html>`
    const w = window.open('', '_blank')
    w.document.write(html)
    w.document.close()
    setTimeout(() => { w.print(); w.close() }, 500)
}

onMounted(fetchBatches)
</script>
