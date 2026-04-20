<template>
  <div>
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h2 class="text-2xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Menu Management</h2>
        <p class="text-sm text-[#888] mt-1">Add, remove or change prices of menu items</p>
      </div>
      <button @click="$emit('back')"
        class="flex items-center gap-2 px-4 py-2 bg-white border border-[#ddd] rounded-lg text-sm text-[#555] hover:bg-[#f8f8f8] transition-all shadow-sm">
        ← Back to Orders
      </button>
    </div>

    <!-- Meal Category Tabs -->
    <div v-if="loading" class="text-center py-12 text-[#aaa] text-sm">Loading menu...</div>
<template v-else>
    <div class="flex gap-1 mb-6 bg-white border border-[#e8ddd0] rounded-xl p-1 shadow-sm overflow-x-auto">
      <button v-for="meal in meals" :key="meal" @click="activeMeal = meal"
        :class="activeMeal === meal ? 'bg-[#7a1c2e] text-white shadow-sm' : 'text-[#888] hover:text-[#555] hover:bg-[#f5f0e8]'"
        class="flex-shrink-0 px-4 py-2 rounded-lg text-sm font-medium transition-all duration-150">
        {{ meal }}
      </button>
    </div>

    <!-- Sub-category sections -->
    <div v-for="(items, subCategory) in currentMealData" :key="subCategory"
      class="bg-white rounded-xl border border-[#e8ddd0] shadow-sm mb-4">
      <div class="px-6 py-4 border-b border-[#f0e8de] flex items-center justify-between">
        <h3 class="font-semibold text-[#1a1a1a]">{{ subCategory }}</h3>
        <button @click="openAddModal(subCategory)"
          class="flex items-center gap-1.5 px-3 py-1.5 bg-[#7a1c2e] text-white text-xs font-semibold rounded-lg hover:bg-[#8f2035] transition-colors">
          + Add Item
        </button>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="bg-[#faf6f0] border-b border-[#f0e8de]">
              <th class="text-left px-6 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Image</th>
              <th class="text-left px-6 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Item Name</th>
              <th class="text-left px-6 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Price per Plate</th>
              <th class="text-left px-6 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-[#f5ede4]">
            <tr v-for="item in items" :key="item.id" class="hover:bg-[#fdf9f5] transition-colors">
              <td class="px-6 py-3">
                <div v-if="item.image_base64"
                  class="w-10 h-10 rounded-lg overflow-hidden border border-[#e8ddd0] cursor-pointer group relative"
                  @click="previewImage = item.image_base64">
                  <img :src="toImgSrc(item.image_base64)" class="w-full h-full object-cover" />
                  <div class="absolute inset-0 bg-black/40 hidden group-hover:flex items-center justify-center"
                    @click.stop="openImageUpload(item)">
                    <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" />
                    </svg>
                  </div>
                </div>
                <div v-else
                  class="w-10 h-10 rounded-lg bg-[#f5f0e8] border border-[#e8ddd0] flex items-center justify-center text-[#bbb] text-xs cursor-pointer hover:border-[#7a1c2e] transition-colors"
                  @click="openImageUpload(item)">
                  +
                </div>
              </td>
              <td class="px-6 py-3 font-medium text-[#333]">{{ item.name }}</td>
              <td class="px-6 py-3">
                <div class="flex items-center gap-1">
                  <span class="text-[#555]">₹</span>
                  <input type="number" :value="item.price" min="0"
                    @change="updatePrice(item, $event.target.value)"
                    class="w-24 px-2 py-1 rounded-lg border border-[#ddd] text-sm text-[#333] focus:outline-none focus:border-[#7a1c2e]" />
                </div>
              </td>
              <td class="px-6 py-3">
                <button @click="confirmDelete(item, subCategory)"
                  class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-red-500 border border-red-200 rounded-lg hover:bg-red-50 transition-colors">
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                  </svg>
                  Remove
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Add Item Modal -->
    <div v-if="addModal.show" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-sm p-6">
        <h3 class="text-lg font-bold text-[#1a1a1a] mb-1" style="font-family: 'Georgia', serif;">
          Add Item to {{ addModal.subCategory || activeMeal }}
        </h3>
        <p class="text-xs text-[#888] mb-5">Adding to {{ activeMeal }} → {{ addModal.subCategory }}</p>
        <div class="space-y-4">
          <div>
            <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">Item Name</label>
            <input v-model="addModal.name" type="text" placeholder="e.g. Appam"
              class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                     focus:outline-none focus:border-[#7a1c2e]" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-[#555] uppercase tracking-wide mb-1.5">Price per Plate (₹)</label>
            <input v-model.number="addModal.price" type="number" placeholder="e.g. 50" min="0"
              class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                     focus:outline-none focus:border-[#7a1c2e]" />
          </div>
          <p v-if="addModal.error" class="text-red-500 text-xs">{{ addModal.error }}</p>
          <p v-if="addModal.success" class="text-green-600 text-xs">Item added successfully!</p>
        </div>
        <div class="flex gap-3 mt-6">
          <button @click="saveNewItem" :disabled="addModal.loading"
            class="flex-1 py-2.5 bg-linear-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold rounded-lg text-sm hover:shadow-md transition-all disabled:opacity-60">
            {{ addModal.loading ? 'Adding...' : 'Add Item' }}
          </button>
          <button @click="addModal.show = false"
            class="px-4 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0] transition-colors">
            Cancel
          </button>
        </div>
      </div>
    </div>

    <!-- Delete Confirm Modal -->
    <div v-if="deleteModal.show" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-sm p-6 text-center">
        <div class="w-12 h-12 rounded-full bg-red-100 flex items-center justify-center mx-auto mb-4">
          <svg class="w-6 h-6 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
        </div>
        <h3 class="text-lg font-bold text-[#1a1a1a] mb-1" style="font-family: 'Georgia', serif;">Remove Item?</h3>
        <p class="text-sm text-[#888] mb-6">
          Are you sure you want to remove <strong class="text-[#333]">{{ deleteModal.name }}</strong>?
          This will mark it as unavailable in the backend.
        </p>
        <div class="flex gap-3">
          <button @click="deleteItem" :disabled="deleteModal.loading"
            class="flex-1 py-2.5 bg-red-500 text-white font-semibold rounded-lg text-sm hover:bg-red-600 transition-colors disabled:opacity-60">
            {{ deleteModal.loading ? 'Removing...' : 'Yes, Remove' }}
          </button>
          <button @click="deleteModal.show = false"
            class="flex-1 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0] transition-colors">
            Cancel
          </button>
        </div>
      </div>
    </div>

    <!-- Image Upload Modal -->
    <div v-if="imageModal.show" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-sm p-6">
        <h3 class="text-lg font-bold text-[#1a1a1a] mb-4" style="font-family: 'Georgia', serif;">Update Image</h3>
        <div v-if="imageModal.preview" class="mb-3 flex justify-center">
          <img :src="imageModal.preview" class="w-32 h-32 rounded-xl object-cover border border-[#e8ddd0]" />
        </div>
        <label class="flex items-center gap-2 px-3 py-2.5 rounded-lg border border-dashed border-[#ccc] bg-[#fafafa] cursor-pointer hover:border-[#7a1c2e] transition-colors text-sm text-[#888] mb-4">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
          </svg>
          {{ imageModal.preview ? 'Change image' : 'Choose image' }}
          <input type="file" accept="image/*" class="hidden" @change="handleMenuImageUpload" />
        </label>
        <p v-if="imageModal.error" class="text-red-500 text-xs mb-3">{{ imageModal.error }}</p>
        <div class="flex gap-3">
          <button @click="saveMenuImage" :disabled="!imageModal.base64 || imageModal.loading"
            class="flex-1 py-2.5 bg-linear-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold rounded-lg text-sm disabled:opacity-60 transition-all">
            {{ imageModal.loading ? 'Saving...' : 'Save Image' }}
          </button>
          <button @click="imageModal.show = false"
            class="px-4 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0]">
            Cancel
          </button>
        </div>
      </div>
    </div>

    <!-- Image fullscreen preview -->
    <div v-if="previewImage" class="fixed inset-0 bg-black/80 z-50 flex items-center justify-center p-4" @click="previewImage = null">
      <img :src="toImgSrc(previewImage)" class="max-w-full max-h-full rounded-xl shadow-2xl object-contain" />
    </div>
</template>
  </div>
</template>

<script setup>
import { ref, computed, reactive, onMounted} from 'vue'
import { useAuth } from '../composables/useAuth'
import menuData from '../data/data.json'
import { toImgSrc } from '../utils/image'

defineEmits(['back'])

const API_BASE = 'http://127.0.0.1:8000'
const { authFetch } = useAuth()

const meals      = ['Breakfast', 'Lunch', 'Evening Tiffin', 'Dinner']
const activeMeal = ref('Breakfast')
const localMenu  = reactive({})
const loading    = ref(true)
const previewImage = ref(null)

onMounted(async () => {
  try {
    const res = await authFetch(`${API_BASE}/api/catering/catalog`)
    const data = await res.json()
    if (res.ok && data.data) {
      // Build menu structure from catalog
      data.data
        .filter(item => meals.includes(item.course_category) && item.is_available)
        .forEach(item => {
          const cat = item.course_category
          const sub = item.sub_category || 'Main'
          if (!localMenu[cat]) localMenu[cat] = {}
          if (!localMenu[cat][sub]) localMenu[cat][sub] = []
          localMenu[cat][sub].push({
            id:           item.id,
            name:         item.item_name,
            price:        item.price,
            image_base64: item.image_base64 || null,
          })
        })
    }
  } catch (e) {
    console.warn('Catalog API unavailable', e)
  } finally {
    loading.value = false
  }
})

const currentMealData = computed(() => localMenu[activeMeal.value] || {})

// ── Add modal ──────────────────────────────────────────────
const addModal = reactive({
  show: false, subCategory: '', name: '', price: 0,
  error: '', success: false, loading: false
})

function openAddModal(subCategory) {
  addModal.subCategory = subCategory
  addModal.name        = ''
  addModal.price       = 0
  addModal.error       = ''
  addModal.success     = false
  addModal.show        = true
}

async function saveNewItem() {
  if (!addModal.name.trim()) { addModal.error = 'Please enter an item name.'; return }
  if (addModal.price < 0)    { addModal.error = 'Price cannot be negative.'; return }

  addModal.loading = true
  addModal.error   = ''
  try {
    const res = await authFetch(`${API_BASE}/api/catering/catalog`, {
      method: 'POST',
      body: JSON.stringify({
        item_name:       addModal.name.trim(),
        course_category: activeMeal.value,
        sub_category:    addModal.subCategory,
        price:           addModal.price,
        is_mandatory:    false,
        is_available:    true,
      })
    })
    if (res && res.ok) {
      // Add to local menu immediately
      const newItem = {
        id:    `local_${Date.now()}`,
        name:  addModal.name.trim(),
        price: addModal.price,
      }
      if (!localMenu[activeMeal.value]) localMenu[activeMeal.value] = {}
      if (!localMenu[activeMeal.value][addModal.subCategory]) {
        localMenu[activeMeal.value][addModal.subCategory] = []
      }
      localMenu[activeMeal.value][addModal.subCategory].push(newItem)
      addModal.success = true
      setTimeout(() => { addModal.show = false }, 1000)
    } else {
      addModal.error = 'Failed to add item. Please try again.'
    }
  } catch (e) {
    addModal.error = 'Could not connect to server.'
  } finally {
    addModal.loading = false
  }
}

// ── Delete modal ───────────────────────────────────────────
const deleteModal = reactive({
  show: false, item: null, subCategory: '', name: '', loading: false
})

function confirmDelete(item, subCategory) {
  deleteModal.item        = item
  deleteModal.subCategory = subCategory
  deleteModal.name        = item.name
  deleteModal.show        = true
}

async function deleteItem() {
  if (!deleteModal.item) return
  deleteModal.loading = true
  try {
    // Mark as unavailable via PATCH
    const res = await authFetch(`${API_BASE}/api/catering/catalog/${deleteModal.item.id}`, {
      method: 'PATCH',
      body: JSON.stringify({ is_available: false })
    })
    if (res && res.ok) {
      // Remove from local menu
      const items = localMenu[activeMeal.value]?.[deleteModal.subCategory]
      if (items) {
        const idx = items.findIndex(i => i.id === deleteModal.item.id)
        if (idx !== -1) items.splice(idx, 1)
      }
    }
  } catch (e) {
    console.warn('Remove item API unavailable', e)
  } finally {
    deleteModal.loading = false
    deleteModal.show    = false
  }
}

// ── Price update ───────────────────────────────────────────
async function updatePrice(item, value) {
  const price = parseFloat(value) || 0
  item.price = price
  try {
    await authFetch(`${API_BASE}/api/catering/catalog/${item.id}`, {
      method: 'PATCH',
      body: JSON.stringify({ price })
    })
  } catch (e) {
    console.warn('Price update API unavailable', e)
  }
}

// ── Image upload ───────────────────────────────────────────
const imageModal = reactive({
  show: false, item: null, base64: null, preview: null, loading: false, error: ''
})

function openImageUpload(item) {
  Object.assign(imageModal, { show: true, item, base64: null, preview: null, loading: false, error: '' })
}

function handleMenuImageUpload(event) {
  const file = event.target.files[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = (e) => {
    const dataUrl = e.target.result
    imageModal.preview = dataUrl
    imageModal.base64  = dataUrl.split(',')[1]
  }
  reader.readAsDataURL(file)
}

async function saveMenuImage() {
  if (!imageModal.base64 || !imageModal.item) return
  imageModal.loading = true
  imageModal.error   = ''
  try {
    const res = await authFetch(`${API_BASE}/api/catering/catalog/${imageModal.item.id}`, {
      method: 'PATCH',
      body: JSON.stringify({ image_base64: imageModal.base64 })
    })
    if (res && res.ok) {
      imageModal.item.image_base64 = imageModal.base64
      imageModal.show = false
    } else {
      imageModal.error = 'Failed to save image.'
    }
  } catch (e) {
    imageModal.error = 'Could not connect to server.'
  } finally {
    imageModal.loading = false
  }
}
</script>