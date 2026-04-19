<template>
  <div class="min-h-screen bg-[#f5f0e8]">

    <!-- Page Hero -->
    <div class="bg-[#7a1c2e] text-white py-12 px-6 text-center relative overflow-hidden">
      <div class="absolute inset-0 opacity-10"
        style="background-image: repeating-linear-gradient(45deg, #fff 0, #fff 1px, transparent 0, transparent 50%); background-size: 12px 12px;">
      </div>
      <div class="relative z-10">
        <p class="text-xs font-bold uppercase tracking-[0.25em] text-[#e8b86d] mb-2">Sri Caterers</p>
        <h1 class="text-4xl font-bold mb-2" style="font-family: 'Georgia', serif;">Sweets & Savouries</h1>
        <p class="text-white/70 text-sm max-w-md mx-auto">
          Traditional treats for every celebration. Browse, add to cart, and order — no login needed to shop.
        </p>
      </div>
    </div>

    <div class="max-w-6xl mx-auto px-6 py-10">

      <!-- Loading state -->
      <div v-if="loading" class="flex items-center justify-center py-20">
        <div class="flex flex-col items-center gap-3">
          <svg class="w-8 h-8 animate-spin text-[#7a1c2e]" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
          </svg>
          <p class="text-sm text-[#888]">Loading catalog...</p>
        </div>
      </div>

      <template v-else>
        <!-- Category Tabs -->
        <div class="flex gap-2 flex-wrap mb-6 justify-center">
          <button v-for="cat in categories" :key="cat.key" @click="activeCategory = cat.key" :class="activeCategory === cat.key
            ? 'bg-[#7a1c2e] text-white shadow-sm'
            : 'bg-white text-[#555] border border-[#e8ddd0] hover:border-[#7a1c2e]/30 hover:text-[#7a1c2e]'"
            class="flex items-center gap-2 px-5 py-2.5 rounded-full text-sm font-medium transition-all duration-200">
            <span>{{ cat.icon }}</span>
            {{ cat.label }}
          </button>
        </div>

        <!-- Search -->
        <div class="mb-8">
          <div class="relative max-w-md mx-auto">
            <svg class="w-4 h-4 absolute left-4 top-1/2 -translate-y-1/2 text-[#9b8f80]" fill="none"
              stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M21 21l-4.35-4.35m1.35-5.15a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
            <input v-model="searchQuery" type="text" placeholder="Search sweets and snacks..."
              class="w-full bg-white border border-[#e8ddd0] rounded-xl pl-11 pr-4 py-3 text-sm text-[#333] focus:outline-none focus:ring-2 focus:ring-[#7a1c2e]/20 focus:border-[#7a1c2e]/40" />
          </div>
        </div>

        <div class="grid lg:grid-cols-[1fr_360px] gap-6">

          <!-- Product Section -->
          <div class="bg-white rounded-2xl border border-[#e8ddd0] overflow-hidden shadow-sm">
            <div class="px-6 py-4 border-b border-[#f0e8de] flex items-center justify-between bg-[#faf6f0]">
              <div class="flex items-center gap-3">
                <span class="text-xl">{{ activeCategoryMeta.icon }}</span>
                <h2 class="font-bold text-[#1a1a1a] text-lg" style="font-family: 'Georgia', serif;">
                  {{ activeCategoryMeta.label }}
                </h2>
              </div>
              <span class="text-xs text-[#aaa] font-medium">Price per {{ priceUnit }}</span>
            </div>

            <div v-if="visibleItems.length" class="p-6 grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div v-for="item in visibleItems" :key="item.catalog_item_id"
                class="px-4 py-3 rounded-xl bg-[#faf6f0] border border-[#f0e8de] hover:border-[#7a1c2e]/20 transition-colors">
                <div class="flex items-start justify-between gap-2 mb-1">
                  <img v-if="item.image_base64" :src="item.image_base64" :alt="item.item_name"
                    class="w-full h-28 object-cover rounded-lg mb-2" />
                  <span class="text-sm font-medium text-[#333]">{{ item.item_name }}</span>
                  <span class="text-sm font-bold text-[#7a1c2e] flex-shrink-0">
                    ₹{{ item.price.toLocaleString('en-IN') }}
                  </span>
                </div>
                <p class="text-[11px] text-[#aaa] mb-3">per {{ item.unit_measure }}</p>
                <div class="flex items-center justify-between">
                  <div class="inline-flex items-center gap-2">
                    <button @click="decreaseQty(item.catalog_item_id)"
                      class="w-7 h-7 rounded-full border border-[#decfbe] text-[#7a1c2e] text-sm font-semibold hover:bg-[#f5ede3] transition-colors">
                      -
                    </button>
                    <span class="w-6 text-center text-sm text-[#444]">{{ getQty(item.catalog_item_id) }}</span>
                    <button @click="handleAdd(item)"
                      class="w-7 h-7 rounded-full border border-[#decfbe] text-[#7a1c2e] text-sm font-semibold hover:bg-[#f5ede3] transition-colors">
                      +
                    </button>
                  </div>
                  <button @click="handleAdd(item)"
                    class="px-3 py-1.5 rounded-md text-xs font-semibold bg-[#7a1c2e] text-white hover:bg-[#671727] transition-colors">
                    Add
                  </button>
                </div>
              </div>
            </div>

            <div v-else class="p-10 text-center text-sm text-[#8e8172]">
              No items found{{ searchQuery ? ' for your search' : '' }}.
            </div>
          </div>

          <!-- Cart Panel -->
          <div class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm h-fit lg:sticky lg:top-24">
            <div class="px-5 py-4 border-b border-[#f0e8de] bg-[#faf6f0] flex items-center justify-between">
              <h3 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Cart</h3>
              <span class="text-xs text-[#888]">{{ totalItems }} item(s)</span>
            </div>

            <div class="p-5">
              <div v-if="!cartItems.length" class="text-sm text-[#8e8172] text-center py-6">
                Your cart is empty. Add items to get started.
              </div>

              <div v-else>
                <!-- Cart lines -->
                <div class="space-y-2 max-h-64 overflow-auto pr-1">
                  <div v-for="line in cartItems" :key="line.catalog_item_id"
                    class="rounded-lg border border-[#efe5d9] bg-[#fcfaf7] p-3">
                    <div class="flex items-center justify-between mb-2">
                      <p class="text-sm text-[#333] font-medium leading-tight">{{ line.item_name }}</p>
                      <button @click="removeItem(line.catalog_item_id)"
                        class="text-xs text-[#a76a6a] hover:text-[#7a1c2e] flex-shrink-0 ml-2">Remove</button>
                    </div>
                    <div class="flex items-center justify-between">
                      <div class="inline-flex items-center gap-2">
                        <button @click="decreaseQty(line.catalog_item_id)"
                          class="w-6 h-6 rounded-full border border-[#decfbe] text-[#7a1c2e] text-xs font-semibold hover:bg-[#f5ede3]">
                          -
                        </button>
                        <span class="w-5 text-center text-xs text-[#444]">{{ line.quantity }}</span>
                        <button @click="increaseQty(line.catalog_item_id)"
                          class="w-6 h-6 rounded-full border border-[#decfbe] text-[#7a1c2e] text-xs font-semibold hover:bg-[#f5ede3]">
                          +
                        </button>
                      </div>
                      <p class="text-sm font-bold text-[#7a1c2e]">
                        ₹{{ (line.quantity * line.price).toLocaleString('en-IN') }}
                      </p>
                    </div>
                  </div>
                </div>

                <!-- Totals -->
                <div class="border-t border-[#f0e8de] mt-4 pt-4 space-y-1.5">
                  <div class="flex items-center justify-between text-sm text-[#666]">
                    <span>Subtotal</span>
                    <span>₹{{ subtotal.toLocaleString('en-IN') }}</span>
                  </div>
                  <p class="text-[11px] text-[#9a8e80]">Final price may vary based on packaging and delivery.</p>
                  <p class="text-base font-bold text-[#7a1c2e]">Total: ₹{{ subtotal.toLocaleString('en-IN') }}</p>
                </div>

                <!-- Checkout CTA -->
                <div class="border-t border-[#f0e8de] mt-4 pt-4">
                  <button @click="proceedToCheckout"
                    class="w-full py-3 rounded-lg text-sm font-semibold text-white bg-gradient-to-r from-[#7a1c2e] to-[#a52840] hover:shadow-md transition-all">
                    Proceed to Checkout →
                  </button>
                  <p class="text-center text-xs text-[#aaa] mt-2">
                    {{ isLoggedIn() ? 'Logged in as ' + currentUser?.name : 'You\'ll be asked to log in' }}
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- CTA Banner -->
        <div class="mt-10 bg-[#7a1c2e] rounded-2xl p-8 text-center text-white relative overflow-hidden">
          <div class="absolute inset-0 opacity-10"
            style="background-image: repeating-linear-gradient(45deg, #fff 0, #fff 1px, transparent 0, transparent 50%); background-size: 12px 12px;">
          </div>
          <div class="relative z-10">
            <h3 class="text-xl font-bold mb-2" style="font-family: 'Georgia', serif;">Need Custom Snack Combos?</h3>
            <p class="text-white/70 text-sm mb-5">Share your quantity and preferences to get a quick custom quote.</p>
            <RouterLink to="/estimate"
              class="inline-flex items-center gap-2 px-6 py-3 bg-white text-[#7a1c2e] font-semibold rounded-lg hover:bg-[#f9f4ee] transition-colors text-sm shadow-sm">
              Get Bulk Order Estimate
            </RouterLink>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../composables/useAuth'
import { useRetailCart } from '../composables/useRetailCart'

const router = useRouter()
const { isLoggedIn, currentUser } = useAuth()
const { cartItems, totalItems, subtotal, getQty, addItem, removeItem, increaseQty, decreaseQty } = useRetailCart()

const API_BASE = 'http://127.0.0.1:8000'

// ── State ──────────────────────────────────────────────────
const loading = ref(true)
const catalog = ref([])           // Raw API response array
const activeCategory = ref('all')
const searchQuery = ref('')

// ── Category definitions — derived dynamically from API ────
const CATEGORY_META = {
  'Sweets': { icon: '🍭', label: 'Sweets' },
  'Savouries': { icon: '🍘', label: 'Savouries' },
  'Vethal / Vadam': { icon: '🌶', label: 'Vethal / Vadam' },
}

const categories = computed(() => {
  const unique = [...new Set(catalog.value.map(i => i.category))]
  const cats = [{ key: 'all', icon: '🍬', label: 'All Items' }]
  unique.forEach(cat => {
    const meta = CATEGORY_META[cat] || { icon: '🛍️', label: cat }
    cats.push({ key: cat, icon: meta.icon, label: meta.label })
  })
  return cats
})

const activeCategoryMeta = computed(() =>
  categories.value.find(c => c.key === activeCategory.value) || categories.value[0]
)

const priceUnit = computed(() => {
  if (activeCategory.value === 'all') return 'unit'
  const sample = catalog.value.find(i => i.category === activeCategory.value)
  return sample?.unit_measure || 'kg'
})

// ── Catalog filtered for display ───────────────────────────
const visibleItems = computed(() => {
  let items = activeCategory.value === 'all'
    ? catalog.value
    : catalog.value.filter(i => i.category === activeCategory.value)

  const term = searchQuery.value.trim().toLowerCase()
  if (term) items = items.filter(i => i.item_name.toLowerCase().includes(term))
  return items
})

// ── Load catalog on mount ──────────────────────────────────
onMounted(async () => {
  try {
    const res = await fetch(`${API_BASE}/api/retail/catalog`)
    const data = await res.json()
    console.log('raw catalog response:', JSON.stringify(data).slice(0, 500))

    // API returns { "Category Name": [items...], ... }
    const items = []
    for (const [category, categoryItems] of Object.entries(data)) {
      for (const item of categoryItems) {
        items.push({
          catalog_item_id: item.id,
          category,
          item_name: item.item_name,
          price: item.price,
          unit_measure: item.unit_measure,
          description: item.description,
          image_base64: item.image_base64 || null,
          is_available: item.is_available !== false && item.is_available !== 0,
        })
      }
    }
    catalog.value = items.filter(i => i.is_available)
  } catch (e) {
    console.warn('Retail catalog unavailable, using fallback', e)
    // Fallback static data so page isn't broken during dev
    catalog.value = [
      { catalog_item_id: 1, category: 'Sweets', item_name: 'Mysore Pak', price: 480, unit_measure: 'kg', is_available: true },
      { catalog_item_id: 2, category: 'Sweets', item_name: 'Laddu', price: 420, unit_measure: 'kg', is_available: true },
      { catalog_item_id: 3, category: 'Sweets', item_name: 'Kaju Katli', price: 900, unit_measure: 'kg', is_available: true },
      { catalog_item_id: 4, category: 'Sweets', item_name: 'Badusha', price: 380, unit_measure: 'kg', is_available: true },
      { catalog_item_id: 5, category: 'Savouries', item_name: 'Mixture', price: 320, unit_measure: 'kg', is_available: true },
      { catalog_item_id: 6, category: 'Savouries', item_name: 'Murukku', price: 360, unit_measure: 'kg', is_available: true },
      { catalog_item_id: 7, category: 'Savouries', item_name: 'Ribbon Pakoda', price: 340, unit_measure: 'kg', is_available: true },
      { catalog_item_id: 8, category: 'Savouries', item_name: 'Thattai', price: 350, unit_measure: 'kg', is_available: true },
      { catalog_item_id: 9, category: 'Vethal / Vadam', item_name: 'Javvarisi Vadam', price: 280, unit_measure: 'kg', is_available: true },
      { catalog_item_id: 10, category: 'Vethal / Vadam', item_name: 'Arisi Vathal', price: 260, unit_measure: 'kg', is_available: true },
      { catalog_item_id: 11, category: 'Vethal / Vadam', item_name: 'Koozh Vadam', price: 300, unit_measure: 'kg', is_available: true },
      { catalog_item_id: 12, category: 'Vethal / Vadam', item_name: 'Manathakkali Vathal', price: 340, unit_measure: 'kg', is_available: true },
    ]
  } finally {
    loading.value = false
  }
})

// ── Cart actions ───────────────────────────────────────────
function handleAdd(item) {
  addItem({
    catalog_item_id: item.catalog_item_id,
    item_name: item.item_name,
    price: item.price,
    unit_measure: item.unit_measure,
    category: item.category,
  })
}

// ── Auth-gated checkout ────────────────────────────────────
function proceedToCheckout() {
  if (isLoggedIn()) {
    router.push('/retail/checkout')
  } else {
    // Save intended destination so Login can redirect back
    router.push('/login?redirect=/retail/checkout')
  }
}
</script>
