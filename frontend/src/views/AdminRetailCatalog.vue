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
                    <h1 class="text-2xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Retail Catalog
                    </h1>
                    <p class="text-[#888] text-sm mt-0.5">Manage sweets & savouries product listings.</p>
                </div>
                <button @click="openAddModal"
                    class="flex items-center gap-2 px-4 py-2.5 bg-[#7a1c2e] text-white text-sm font-semibold rounded-lg hover:bg-[#8f2035] transition-colors shadow-sm">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
                    </svg>
                    Add Item
                </button>
            </div>

            <!-- Loading -->
            <div v-if="loading" class="flex justify-center py-16">
                <svg class="w-7 h-7 animate-spin text-[#7a1c2e]" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
                </svg>
            </div>

            <!-- Catalog Table -->
            <div v-else class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm overflow-hidden">
                <div class="px-6 py-4 border-b border-[#f0e8de] bg-[#faf6f0] flex items-center justify-between">
                    <h2 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
                        All Items <span class="text-[#aaa] font-normal text-sm">({{ items.length }})</span>
                    </h2>
                    <!-- Category filter -->
                    <div class="flex gap-2">
                        <button v-for="cat in ['All', ...uniqueCategories]" :key="cat" @click="filterCategory = cat"
                            :class="filterCategory === cat
                                ? 'bg-[#7a1c2e] text-white'
                                : 'bg-white text-[#555] border border-[#ddd] hover:border-[#bbb]'"
                            class="px-3 py-1.5 rounded-lg text-xs font-medium transition-all">
                            {{ cat }}
                        </button>
                    </div>
                </div>
                <div class="overflow-x-auto">
                    <table class="w-full text-sm">
                        <thead>
                            <tr class="bg-[#faf6f0] border-b border-[#f0e8de]">
                                <th
                                    class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">
                                    Item</th>
                                <th
                                    class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">
                                    Category</th>
                                <th
                                    class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">
                                    SKU</th>
                                <th
                                    class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">
                                    Price</th>
                                <th
                                    class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">
                                    Unit</th>
                                <th
                                    class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">
                                    Available</th>
                                <th
                                    class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">
                                    Actions</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-[#f5ede4]">
                            <tr v-for="item in filteredItems" :key="item.catalog_item_id"
                                class="hover:bg-[#fdf9f5] transition-colors"
                                :class="!item.is_available ? 'opacity-60' : ''">
                                <td class="px-5 py-4">
                                    <p class="font-medium text-[#333]">{{ item.item_name }}</p>
                                    <p v-if="item.description" class="text-xs text-[#aaa] mt-0.5">{{ item.description }}
                                    </p>
                                </td>
                                <td class="px-5 py-4 text-[#666]">{{ item.category }}</td>
                                <td class="px-5 py-4 text-[#999] font-mono text-xs">{{ item.sku_code }}</td>
                                <td class="px-5 py-4 font-semibold text-[#333]">₹{{ item.price?.toLocaleString('en-IN')
                                    }}</td>
                                <td class="px-5 py-4 text-[#666]">per {{ item.unit_measure }}</td>
                                <td class="px-5 py-4">
                                    <!-- Availability toggle -->
                                    <button @click="toggleAvailability(item)" :class="item.is_available
                                        ? 'bg-[#2d5a27] border-[#2d5a27]'
                                        : 'bg-[#ccc] border-[#ccc]'"
                                        class="relative inline-flex w-10 h-5 rounded-full border-2 transition-colors duration-200 cursor-pointer">
                                        <span :class="item.is_available ? 'translate-x-5' : 'translate-x-0'"
                                            class="inline-block w-4 h-4 bg-white rounded-full shadow transition-transform duration-200">
                                        </span>
                                    </button>
                                </td>
                                <td class="px-5 py-4">
                                    <button @click="openEditModal(item)"
                                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#555] border border-[#ddd] rounded-lg hover:bg-[#f5f0e8] transition-colors">
                                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                                d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                                        </svg>
                                        Edit
                                    </button>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                    <div v-if="!filteredItems.length" class="text-center py-12 text-[#aaa] text-sm">
                        No items found.
                    </div>
                </div>
            </div>
        </div>

        <!-- ── ADD / EDIT MODAL ── -->
        <div v-if="showModal" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
            <div class="bg-white rounded-2xl shadow-2xl w-full max-w-md max-h-[90vh] overflow-y-auto">
                <div
                    class="flex items-center justify-between px-6 py-4 border-b border-[#f0e8de] sticky top-0 bg-white">
                    <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
                        {{ editingItem ? 'Edit Item' : 'Add New Item' }}
                    </h3>
                    <button @click="closeModal"
                        class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8]">
                        <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>
                <div class="p-6 space-y-4">
                    <div>
                        <label class="block text-sm font-medium text-[#444] mb-1.5">Item Name *</label>
                        <input v-model="form.item_name" type="text" placeholder="e.g. Diwali Special Mixture"
                            class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-[#444] mb-1.5">Category *</label>
                        <input v-model="form.category" type="text" placeholder="e.g. Sweets"
                            class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-[#444] mb-1.5">SKU Code *</label>
                        <input v-model="form.sku_code" type="text" placeholder="e.g. SW-001"
                            class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
                    </div>
                    <div class="grid grid-cols-2 gap-3">
                        <div>
                            <label class="block text-sm font-medium text-[#444] mb-1.5">Price (₹) *</label>
                            <input v-model.number="form.price" type="number" min="0" placeholder="480"
                                class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-[#444] mb-1.5">Unit *</label>
                            <input v-model="form.unit_measure" type="text" placeholder="kg"
                                class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
                        </div>
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-[#444] mb-1.5">Description</label>
                        <textarea v-model="form.description" rows="2" placeholder="Brief description (optional)"
                            class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e] resize-none">
            </textarea>
                    </div>
                    <div class="flex items-center gap-3">
                        <button @click="form.is_available = !form.is_available"
                            :class="form.is_available ? 'bg-[#2d5a27] border-[#2d5a27]' : 'bg-[#ccc] border-[#ccc]'"
                            class="relative inline-flex w-10 h-5 rounded-full border-2 transition-colors cursor-pointer flex-shrink-0">
                            <span :class="form.is_available ? 'translate-x-5' : 'translate-x-0'"
                                class="inline-block w-4 h-4 bg-white rounded-full shadow transition-transform">
                            </span>
                        </button>
                        <span class="text-sm text-[#444]">Available for purchase</span>
                    </div>

                    <p v-if="formError" class="text-xs text-red-500">{{ formError }}</p>
                    <p v-if="formSuccess" class="text-xs text-[#2d5a27]">{{ formSuccess }}</p>

                    <div class="flex gap-3 pt-2">
                        <button @click="saveItem" :disabled="formLoading"
                            class="flex-1 py-2.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold rounded-lg text-sm hover:shadow-md transition-all disabled:opacity-60">
                            {{ formLoading ? 'Saving...' : editingItem ? 'Save Changes' : 'Add Item' }}
                        </button>
                        <button @click="closeModal"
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

// Guard: admin only
if (!isAdmin()) router.replace('/')

// ── State ──────────────────────────────────────────────────
const loading = ref(true)
const items = ref([])
const filterCategory = ref('All')
const showModal = ref(false)
const editingItem = ref(null)
const formLoading = ref(false)
const formError = ref('')
const formSuccess = ref('')

const form = reactive({
    item_name: '', category: '', sku_code: '', price: '',
    unit_measure: 'kg', description: '', is_available: true,
})

const uniqueCategories = computed(() => [...new Set(items.value.map(i => i.category))])

const filteredItems = computed(() =>
    filterCategory.value === 'All'
        ? items.value
        : items.value.filter(i => i.category === filterCategory.value)
)

// ── Load catalog ───────────────────────────────────────────
onMounted(fetchCatalog)

async function fetchCatalog() {
    loading.value = true
    try {
        const res = await fetch(`${API_BASE}/api/retail/catalog`)
        const data = await res.json()
        items.value = Array.isArray(data) ? data : []
    } catch (e) {
        console.warn('Could not load catalog', e)
    } finally {
        loading.value = false
    }
}

// ── Toggle availability (instant PATCH) ───────────────────
async function toggleAvailability(item) {
    const newVal = !item.is_available
    item.is_available = newVal // Optimistic update
    try {
        await authFetch(`${API_BASE}/api/retail/admin/catalog/${item.catalog_item_id}`, {
            method: 'PATCH',
            body: JSON.stringify({ is_available: newVal }),
        })
    } catch (e) {
        item.is_available = !newVal // Revert on error
        console.warn('Toggle failed', e)
    }
}

// ── Modal ──────────────────────────────────────────────────
function openAddModal() {
    editingItem.value = null
    Object.assign(form, { item_name: '', category: '', sku_code: '', price: '', unit_measure: 'kg', description: '', is_available: true })
    formError.value = ''
    formSuccess.value = ''
    showModal.value = true
}

function openEditModal(item) {
    editingItem.value = item
    Object.assign(form, {
        item_name: item.item_name,
        category: item.category,
        sku_code: item.sku_code,
        price: item.price,
        unit_measure: item.unit_measure,
        description: item.description || '',
        is_available: item.is_available,
    })
    formError.value = ''
    formSuccess.value = ''
    showModal.value = true
}

function closeModal() {
    showModal.value = false
    editingItem.value = null
}

async function saveItem() {
    formError.value = ''
    formSuccess.value = ''

    if (!form.item_name.trim() || !form.category.trim() || !form.sku_code.trim() || !form.price || !form.unit_measure.trim()) {
        formError.value = 'Please fill in all required fields.'
        return
    }

    formLoading.value = true
    try {
        let res
        if (editingItem.value) {
            // PATCH existing item
            res = await authFetch(`${API_BASE}/api/retail/admin/catalog/${editingItem.value.catalog_item_id}`, {
                method: 'PATCH',
                body: JSON.stringify({
                    item_name: form.item_name,
                    category: form.category,
                    sku_code: form.sku_code,
                    price: form.price,
                    unit_measure: form.unit_measure,
                    description: form.description,
                    is_available: form.is_available,
                }),
            })
        } else {
            // POST new item
            res = await authFetch(`${API_BASE}/api/retail/admin/catalog`, {
                method: 'POST',
                body: JSON.stringify({ ...form }),
            })
        }

        if (!res || !res.ok) {
            const err = await res?.json()
            throw new Error(err?.detail || 'Failed to save item.')
        }

        formSuccess.value = editingItem.value ? 'Item updated successfully.' : 'Item added successfully.'
        await fetchCatalog()
        setTimeout(closeModal, 1200)
    } catch (e) {
        formError.value = e.message
    } finally {
        formLoading.value = false
    }
}
</script>
