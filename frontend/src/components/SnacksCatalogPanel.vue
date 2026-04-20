<template>
  <div>
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h2 class="text-2xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Retail Catalog</h2>
        <p class="text-sm text-[#888] mt-1">Add, edit, and manage sweets & savouries items</p>
      </div>
      <div class="flex items-center gap-2">
        <button @click="openAddModal"
          class="flex items-center gap-1.5 px-4 py-2 bg-[#7a1c2e] text-white text-sm font-semibold rounded-lg hover:bg-[#8f2035] transition-colors">
          + Add Item
        </button>
        <button @click="$emit('back')"
          class="flex items-center gap-2 px-4 py-2 bg-white border border-[#ddd] rounded-lg text-sm text-[#555] hover:bg-[#f8f8f8] transition-all shadow-sm">
          ← Back to Orders
        </button>
      </div>
    </div>

    <div v-if="loading" class="text-center py-12 text-[#aaa] text-sm">Loading catalog...</div>

    <template v-else>
      <!-- Category tabs -->
      <div class="flex gap-1 mb-6 bg-white border border-[#e8ddd0] rounded-xl p-1 shadow-sm overflow-x-auto">
        <button v-for="cat in allCategories" :key="cat" @click="activeCategory = cat"
          :class="activeCategory === cat ? 'bg-[#7a1c2e] text-white shadow-sm' : 'text-[#888] hover:text-[#555] hover:bg-[#f5f0e8]'"
          class="shrink-0 px-4 py-2 rounded-lg text-sm font-medium transition-all duration-150">
          {{ cat }}
        </button>
      </div>

      <!-- Items table -->
      <div class="bg-white rounded-xl border border-[#e8ddd0] shadow-sm overflow-hidden">
        <div class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="bg-[#faf6f0] border-b border-[#f0e8de]">
                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Image</th>
                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Item Name</th>
                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">SKU</th>
                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Price (₹)</th>
                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Unit</th>
                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Available</th>
                <th class="text-left px-5 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#f5ede4]">
              <tr v-for="item in currentItems" :key="item.id" class="hover:bg-[#fdf9f5] transition-colors">
                <td class="px-5 py-3">
                  <div v-if="item.image_base64"
                    class="w-10 h-10 rounded-lg overflow-hidden border border-[#e8ddd0] cursor-pointer group relative"
                    @click="previewImage = item.image_base64">
                    <img :src="'data:image/jpeg;base64,' + item.image_base64" class="w-full h-full object-cover" />
                    <div class="absolute inset-0 bg-black/40 hidden group-hover:flex items-center justify-center"
                      @click.stop="openEditModal(item)">
                      <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" />
                      </svg>
                    </div>
                  </div>
                  <div v-else class="w-10 h-10 rounded-lg bg-[#f5f0e8] border border-[#e8ddd0] flex items-center justify-center text-[#bbb] text-xs">
                    No
                  </div>
                </td>
                <td class="px-5 py-3 font-medium text-[#333]">{{ item.item_name }}</td>
                <td class="px-5 py-3 text-xs text-[#777] font-mono">{{ item.sku_code }}</td>
                <td class="px-5 py-3">
                  <div class="flex items-center gap-1">
                    <span class="text-[#555]">₹</span>
                    <input type="number" :value="item.price" min="0" step="0.5"
                      @change="updatePrice(item, $event.target.value)"
                      class="w-20 px-2 py-1 rounded-lg border border-[#ddd] text-sm text-[#333] focus:outline-none focus:border-[#7a1c2e]" />
                  </div>
                </td>
                <td class="px-5 py-3 text-[#666]">{{ item.unit_measure }}</td>
                <td class="px-5 py-3">
                  <!-- Toggle switch -->
                  <button @click="toggleAvailability(item)"
                    :class="item.is_available ? 'bg-emerald-500' : 'bg-gray-300'"
                    class="relative inline-flex h-5 w-9 items-center rounded-full transition-colors focus:outline-none">
                    <span :class="item.is_available ? 'translate-x-4' : 'translate-x-0.5'"
                      class="inline-block h-4 w-4 rounded-full bg-white shadow transition-transform" />
                  </button>
                </td>
                <td class="px-5 py-3">
                  <div class="flex items-center gap-2">
                    <button @click="openEditModal(item)"
                      class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#7a1c2e] border border-[#7a1c2e]/30 rounded-lg hover:bg-[#7a1c2e]/5 transition-colors">
                      <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                          d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                      </svg>
                      Edit
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-if="!currentItems.length" class="text-center py-10 text-[#aaa] text-sm">
            No items in this category.
          </div>
        </div>
      </div>
    </template>

    <!-- Add / Edit Item Modal -->
    <div v-if="modal.show" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-md p-6 max-h-[90vh] overflow-y-auto">
        <div class="flex items-center justify-between mb-5">
          <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
            {{ modal.isEdit ? 'Edit Item' : 'Add New Item' }}
          </h3>
          <button @click="modal.show = false" class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8]">
            <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
        <div class="space-y-4">
          <div>
            <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">Item Name *</label>
            <input v-model="modal.item_name" type="text" placeholder="e.g. Motichur Ladoo"
              class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">Category *</label>
            <select v-model="modal.category"
              class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]">
              <option v-for="cat in predefinedCategories" :key="cat" :value="cat">{{ cat }}</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">SKU Code *</label>
            <input v-model="modal.sku_code" type="text" placeholder="e.g. LAD001"
              :disabled="modal.isEdit"
              class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e] disabled:opacity-50" />
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">Price (₹) *</label>
              <input v-model.number="modal.price" type="number" min="0" step="0.5"
                class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">Unit Measure *</label>
              <input v-model="modal.unit_measure" type="text" placeholder="e.g. 500g"
                class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
            </div>
          </div>
          <div>
            <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">Description</label>
            <textarea v-model="modal.description" rows="2" placeholder="Optional description..."
              class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e] resize-none" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">Product Image</label>
            <div v-if="modal.imagePreview" class="mb-2 relative w-24 h-24">
              <img :src="modal.imagePreview" class="w-24 h-24 rounded-lg object-cover border border-[#e8ddd0]" />
              <button @click="modal.imagePreview = null; modal.image_base64 = null"
                class="absolute -top-1.5 -right-1.5 w-5 h-5 bg-red-500 text-white rounded-full text-xs flex items-center justify-center leading-none">
                ×
              </button>
            </div>
            <label class="flex items-center gap-2 px-3 py-2 rounded-lg border border-dashed border-[#ccc] bg-[#fafafa] cursor-pointer hover:border-[#7a1c2e] transition-colors text-sm text-[#888]">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
              {{ modal.imagePreview ? 'Change image' : 'Upload image' }}
              <input type="file" accept="image/*" class="hidden" @change="handleImageUpload" />
            </label>
          </div>
          <label class="flex items-center gap-2 cursor-pointer">
            <input type="checkbox" v-model="modal.is_available" class="accent-[#7a1c2e]" />
            <span class="text-sm text-[#555]">Available for purchase</span>
          </label>
          <p v-if="modal.error"   class="text-red-500 text-xs">{{ modal.error }}</p>
          <p v-if="modal.success" class="text-emerald-600 text-xs font-medium">{{ modal.successMsg }}</p>
        </div>
        <div class="flex gap-3 mt-6">
          <button @click="saveModal" :disabled="modal.loading"
            class="flex-1 py-2.5 bg-linear-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold rounded-lg text-sm hover:shadow-md transition-all disabled:opacity-60">
            {{ modal.loading ? 'Saving...' : (modal.isEdit ? 'Save Changes' : 'Add Item') }}
          </button>
          <button @click="modal.show = false"
            class="px-4 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0]">
            Cancel
          </button>
        </div>
      </div>
    </div>

    <!-- Image fullscreen preview -->
    <div v-if="previewImage" class="fixed inset-0 bg-black/80 z-50 flex items-center justify-center p-4" @click="previewImage = null">
      <img :src="'data:image/jpeg;base64,' + previewImage" class="max-w-full max-h-full rounded-xl shadow-2xl object-contain" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, reactive, onMounted } from 'vue'
import { useAuth } from '../composables/useAuth'

defineEmits(['back'])

const API_BASE = 'http://127.0.0.1:8000'
const { authFetch } = useAuth()

const loading        = ref(true)
const catalogItems   = ref([])
const activeCategory = ref('')
const previewImage   = ref(null)

const predefinedCategories = ['Sweets', 'Savouries', 'Vethal / Vadam', 'Snack Mix', 'Other']

const allCategories = computed(() => {
  const fromData = [...new Set(catalogItems.value.map(i => i.category))]
  const merged   = [...new Set([...predefinedCategories, ...fromData])]
  return merged.filter(c => fromData.includes(c)) // only show categories with items
})

const currentItems = computed(() =>
  catalogItems.value.filter(i => i.category === activeCategory.value)
)

onMounted(async () => {
  try {
    const res  = await authFetch(`${API_BASE}/api/retail/admin/catalog`)
    const data = await res?.json()
    if (res?.ok && Array.isArray(data)) {
      catalogItems.value = data
      if (data.length > 0) activeCategory.value = data[0].category
    }
  } catch (e) {
    console.warn('Could not load retail catalog', e)
  } finally {
    loading.value = false
  }
})

// ── Modal state ────────────────────────────────────────────
const modal = reactive({
  show: false, isEdit: false, editId: null,
  item_name: '', category: 'Sweets', sku_code: '',
  price: 0, unit_measure: '500g', description: '',
  is_available: true,
  image_base64: null, imagePreview: null,
  loading: false, error: '', success: false, successMsg: '',
})

function openAddModal() {
  Object.assign(modal, {
    show: true, isEdit: false, editId: null,
    item_name: '', category: activeCategory.value || 'Sweets',
    sku_code: '', price: 0, unit_measure: '500g',
    description: '', is_available: true,
    image_base64: null, imagePreview: null,
    error: '', success: false,
  })
}

function openEditModal(item) {
  Object.assign(modal, {
    show: true, isEdit: true, editId: item.id,
    item_name:    item.item_name,
    category:     item.category,
    sku_code:     item.sku_code,
    price:        item.price,
    unit_measure: item.unit_measure,
    description:  item.description || '',
    is_available: item.is_available,
    image_base64: null,
    imagePreview: item.image_base64 ? 'data:image/jpeg;base64,' + item.image_base64 : null,
    error: '', success: false,
  })
}

function handleImageUpload(event) {
  const file = event.target.files[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = (e) => {
    const dataUrl = e.target.result
    modal.imagePreview  = dataUrl
    modal.image_base64  = dataUrl.split(',')[1]
  }
  reader.readAsDataURL(file)
}

async function saveModal() {
  if (!modal.item_name.trim()) { modal.error = 'Item name is required.'; return }
  if (!modal.sku_code.trim() && !modal.isEdit) { modal.error = 'SKU code is required.'; return }
  if (modal.price < 0)        { modal.error = 'Price cannot be negative.'; return }
  if (!modal.unit_measure.trim()) { modal.error = 'Unit measure is required.'; return }

  modal.loading = true
  modal.error   = ''
  try {
    let res
    if (modal.isEdit) {
      const payload = {
        item_name:    modal.item_name.trim(),
        category:     modal.category,
        price:        modal.price,
        unit_measure: modal.unit_measure.trim(),
        description:  modal.description.trim(),
        is_available: modal.is_available,
      }
      if (modal.image_base64 !== null) payload.image_base64 = modal.image_base64
      res = await authFetch(`${API_BASE}/api/retail/admin/catalog/${modal.editId}`, {
        method: 'PATCH',
        body: JSON.stringify(payload),
      })
    } else {
      const payload = {
        item_name:    modal.item_name.trim(),
        category:     modal.category,
        sku_code:     modal.sku_code.trim(),
        price:        modal.price,
        unit_measure: modal.unit_measure.trim(),
        description:  modal.description.trim(),
        is_available: modal.is_available,
      }
      if (modal.image_base64 !== null) payload.image_base64 = modal.image_base64
      res = await authFetch(`${API_BASE}/api/retail/admin/catalog`, {
        method: 'POST',
        body: JSON.stringify(payload),
      })
    }
    if (res && res.ok) {
      modal.success    = true
      modal.successMsg = modal.isEdit ? 'Item updated!' : 'Item added!'
      // Reload catalog
      await reloadCatalog()
      setTimeout(() => { modal.show = false }, 900)
    } else {
      const err = await res?.json()
      modal.error = err?.detail || 'Failed. Please try again.'
    }
  } catch (e) {
    modal.error = 'Could not connect to server.'
  } finally {
    modal.loading = false
  }
}

async function reloadCatalog() {
  try {
    const res  = await authFetch(`${API_BASE}/api/retail/admin/catalog`)
    const data = await res?.json()
    if (res?.ok && Array.isArray(data)) catalogItems.value = data
  } catch (e) { /* silent */ }
}

async function toggleAvailability(item) {
  const newVal = !item.is_available
  item.is_available = newVal // optimistic update
  try {
    await authFetch(`${API_BASE}/api/retail/admin/catalog/${item.id}`, {
      method: 'PATCH',
      body: JSON.stringify({ is_available: newVal }),
    })
  } catch (e) {
    item.is_available = !newVal // revert on failure
    console.warn('Toggle failed', e)
  }
}

async function updatePrice(item, value) {
  const price = parseFloat(value) || 0
  item.price = price
  try {
    await authFetch(`${API_BASE}/api/retail/admin/catalog/${item.id}`, {
      method: 'PATCH',
      body: JSON.stringify({ price }),
    })
  } catch (e) {
    console.warn('Price update failed', e)
  }
}
</script>
