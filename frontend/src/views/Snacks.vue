<template>
  <div class="min-h-screen bg-[#f5f0e8]">

    <!-- Page Hero -->
    <div class="bg-[#7a1c2e] text-white py-12 px-6 text-center relative overflow-hidden">
      <div class="absolute inset-0 opacity-10"
        style="background-image: repeating-linear-gradient(45deg, #fff 0, #fff 1px, transparent 0, transparent 50%); background-size: 12px 12px;">
      </div>
      <div class="relative z-10">
        <p class="text-xs font-bold uppercase tracking-[0.25em] text-[#e8b86d] mb-2">Sri Caterers</p>
        <h1 class="text-4xl font-bold mb-2" style="font-family: 'Georgia', serif;">Snacks & Sweets</h1>
        <p class="text-white/70 text-sm max-w-md mx-auto">
          Traditional treats for every celebration. Explore sweets, savouries, and snack specials.
        </p>
        <RouterLink to="/estimate" class="inline-flex items-center gap-2 mt-5 px-5 py-2.5 bg-white text-[#7a1c2e] text-sm
                 font-semibold rounded-lg hover:bg-[#f9f4ee] transition-colors shadow-sm">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
          </svg>
          Get Estimate for Bulk Orders
        </RouterLink>
      </div>
    </div>

    <div class="max-w-6xl mx-auto px-6 py-10">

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
          <svg class="w-4 h-4 absolute left-4 top-1/2 -translate-y-1/2 text-[#9b8f80]" fill="none" stroke="currentColor"
            viewBox="0 0 24 24">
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
              <h2 class="font-bold text-[#1a1a1a] text-lg" style="font-family: 'Georgia', serif;">{{
                activeCategoryMeta.label }}</h2>
            </div>
            <span class="text-xs text-[#aaa] font-medium">Price per kg</span>
          </div>

          <div v-if="visibleItems.length" class="p-6 grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div v-for="item in visibleItems" :key="item.id" class="px-4 py-3 rounded-xl bg-[#faf6f0]
                   border border-[#f0e8de] hover:border-[#7a1c2e]/20 transition-colors">
              <div class="flex items-center justify-between gap-2 mb-3">
                <span class="text-sm font-medium text-[#333]">{{ item.name }}</span>
                <span class="text-sm font-bold text-[#7a1c2e]">₹{{ item.price.toLocaleString('en-IN') }}</span>
              </div>
              <div class="flex items-center justify-between">
                <div class="inline-flex items-center gap-2">
                  <button @click="decreaseQty(item.id)"
                    class="w-7 h-7 rounded-full border border-[#decfbe] text-[#7a1c2e] text-sm font-semibold hover:bg-[#f5ede3]">-</button>
                  <span class="w-6 text-center text-sm text-[#444]">{{ getQty(item.id) }}</span>
                  <button @click="increaseQty(item)"
                    class="w-7 h-7 rounded-full border border-[#decfbe] text-[#7a1c2e] text-sm font-semibold hover:bg-[#f5ede3]">+</button>
                </div>
                <button @click="increaseQty(item)"
                  class="px-3 py-1.5 rounded-md text-xs font-semibold bg-[#7a1c2e] text-white hover:bg-[#671727]">
                  Add
                </button>
              </div>
            </div>
          </div>

          <div v-else class="p-10 text-center text-sm text-[#8e8172]">
            No items found for your search.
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
              Your cart is empty.
            </div>

            <div v-else>
              <div class="space-y-2 max-h-56 overflow-auto pr-1">
                <div v-for="line in cartItems" :key="line.id"
                  class="rounded-lg border border-[#efe5d9] bg-[#fcfaf7] p-3">
                  <div class="flex items-center justify-between mb-2">
                    <p class="text-sm text-[#333] font-medium">{{ line.name }}</p>
                    <button @click="removeFromCart(line.id)"
                      class="text-xs text-[#a76a6a] hover:text-[#7a1c2e]">Remove</button>
                  </div>
                  <div class="flex items-center justify-between">
                    <div class="inline-flex items-center gap-2">
                      <button @click="decreaseQty(line.id)"
                        class="w-6 h-6 rounded-full border border-[#decfbe] text-[#7a1c2e] text-xs font-semibold hover:bg-[#f5ede3]">-</button>
                      <span class="w-5 text-center text-xs text-[#444]">{{ line.quantity }}</span>
                      <button @click="increaseQty(line)"
                        class="w-6 h-6 rounded-full border border-[#decfbe] text-[#7a1c2e] text-xs font-semibold hover:bg-[#f5ede3]">+</button>
                    </div>
                    <p class="text-sm font-bold text-[#7a1c2e]">₹{{ line.lineTotal.toLocaleString('en-IN') }}</p>
                  </div>
                </div>
              </div>

              <div class="border-t border-[#f0e8de] mt-4 pt-4 space-y-2">
                <div class="flex items-center justify-between text-sm text-[#666]">
                  <span>Subtotal</span>
                  <span>₹{{ subtotal.toLocaleString('en-IN') }}</span>
                </div>
                <p class="text-[11px] text-[#9a8e80]">Final quote may vary based on packaging and delivery location.</p>
                <p class="text-base font-bold text-[#7a1c2e]">Total: ₹{{ subtotal.toLocaleString('en-IN') }}</p>
              </div>

              <div class="border-t border-[#f0e8de] mt-4 pt-4 space-y-3">
                <h4 class="text-sm font-semibold text-[#333]">Send Request</h4>
                <input v-model="requestForm.name" type="text" placeholder="Your name"
                  class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333] focus:outline-none focus:border-[#7a1c2e]" />
                <input v-model="requestForm.phone" type="tel" placeholder="Phone number"
                  class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333] focus:outline-none focus:border-[#7a1c2e]" />
                <input v-model="requestForm.deliveryDate" type="date"
                  class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333] focus:outline-none focus:border-[#7a1c2e]" />
                <textarea v-model="requestForm.notes" rows="2" placeholder="Notes (optional)"
                  class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333] focus:outline-none focus:border-[#7a1c2e]"></textarea>

                <p v-if="submitError" class="text-xs text-red-500">{{ submitError }}</p>
                <p v-if="submitSuccess" class="text-xs text-[#2f7d42]">{{ submitSuccess }}</p>

                <button :disabled="isSubmitting" @click="submitSnackRequest"
                  class="w-full py-3 rounded-lg text-sm font-semibold text-white bg-gradient-to-r from-[#7a1c2e] to-[#a52840] hover:shadow-md disabled:opacity-60 disabled:cursor-not-allowed">
                  {{ isSubmitting ? 'Submitting...' : `Submit Request - ₹${subtotal.toLocaleString('en-IN')}` }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- CTA -->
      <div class="mt-10 bg-[#7a1c2e] rounded-2xl p-8 text-center text-white relative overflow-hidden">
        <div class="absolute inset-0 opacity-10"
          style="background-image: repeating-linear-gradient(45deg, #fff 0, #fff 1px, transparent 0, transparent 50%); background-size: 12px 12px;">
        </div>
        <div class="relative z-10">
          <h3 class="text-xl font-bold mb-2" style="font-family: 'Georgia', serif;">Need Custom Snack Combos?</h3>
          <p class="text-white/70 text-sm mb-5">Share your quantity and preferences to get a quick custom quote.</p>
          <RouterLink to="/estimate" class="inline-flex items-center gap-2 px-6 py-3 bg-white text-[#7a1c2e] font-semibold
                   rounded-lg hover:bg-[#f9f4ee] transition-colors text-sm shadow-sm">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
            Get Bulk Order Estimate
          </RouterLink>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed, reactive } from 'vue'
import { useOrders } from '../composables/useOrders'

const { addOrder } = useOrders()
const SNACK_ORDER_API = import.meta.env.VITE_SNACK_ORDER_API || '/api/snack-orders'

const activeCategory = ref('all')
const searchQuery = ref('')
const isSubmitting = ref(false)
const submitError = ref('')
const submitSuccess = ref('')

const categories = [
  { key: 'all', label: 'All Items', icon: '🍬' },
  { key: 'sweets', label: 'Sweets', icon: '🍭' },
  { key: 'savouries', label: 'Savouries', icon: '🍘' },
  { key: 'vethal-vadam', label: 'Vethal / Vadam', icon: '🌶' },
]

const snackData = {
  sweets: [
    { id: 'sw1', name: 'Mysore Pak', price: 480 },
    { id: 'sw2', name: 'Laddu', price: 420 },
    { id: 'sw3', name: 'Kaju Katli', price: 900 },
    { id: 'sw4', name: 'Badusha', price: 380 },
  ],
  savouries: [
    { id: 'sv1', name: 'Mixture', price: 320 },
    { id: 'sv2', name: 'Murukku', price: 360 },
    { id: 'sv3', name: 'Ribbon Pakoda', price: 340 },
    { id: 'sv4', name: 'Thattai', price: 350 },
  ],
  'vethal-vadam': [
    { id: 'vv1', name: 'Javvarisi Vadam', price: 280 },
    { id: 'vv2', name: 'Arisi Vathal', price: 260 },
    { id: 'vv3', name: 'Koozh Vadam', price: 300 },
    { id: 'vv4', name: 'Manathakkali Vathal', price: 340 },
  ],
}

const cart = reactive({})
const requestForm = reactive({
  name: '',
  phone: '',
  deliveryDate: '',
  notes: '',
})

const activeCategoryMeta = computed(() => {
  return categories.find((cat) => cat.key === activeCategory.value) || categories[0]
})

const visibleItems = computed(() => {
  const selected = activeCategory.value === 'all'
    ? [...snackData.sweets, ...snackData.savouries, ...snackData['vethal-vadam']]
    : snackData[activeCategory.value] || []

  const term = searchQuery.value.trim().toLowerCase()
  if (!term) return selected

  return selected.filter((item) => item.name.toLowerCase().includes(term))
})

const allItems = computed(() => [...snackData.sweets, ...snackData.savouries, ...snackData['vethal-vadam']])

const cartItems = computed(() => {
  return allItems.value
    .filter((item) => cart[item.id] > 0)
    .map((item) => ({
      ...item,
      quantity: cart[item.id],
      lineTotal: cart[item.id] * item.price,
    }))
})

const totalItems = computed(() => {
  return cartItems.value.reduce((sum, item) => sum + item.quantity, 0)
})

const subtotal = computed(() => {
  return cartItems.value.reduce((sum, item) => sum + item.lineTotal, 0)
})

function getQty(itemId) {
  return cart[itemId] || 0
}

function increaseQty(item) {
  cart[item.id] = (cart[item.id] || 0) + 1
}

function decreaseQty(itemId) {
  if (!cart[itemId]) return
  if (cart[itemId] <= 1) {
    delete cart[itemId]
    return
  }
  cart[itemId]--
}

function removeFromCart(itemId) {
  delete cart[itemId]
}

function resetCartAndForm() {
  Object.keys(cart).forEach((key) => delete cart[key])
  requestForm.name = ''
  requestForm.phone = ''
  requestForm.deliveryDate = ''
  requestForm.notes = ''
}

async function submitSnackRequest() {
  submitError.value = ''
  submitSuccess.value = ''

  if (!cartItems.value.length) {
    submitError.value = 'Please add at least one item to your cart.'
    return
  }

  if (!requestForm.name.trim() || !requestForm.phone.trim()) {
    submitError.value = 'Please enter your name and phone number.'
    return
  }

  const itemsSummary = cartItems.value
    .map((line) => `${line.name} x ${line.quantity}kg`)
    .join(', ')

  const payload = {
    type: 'Snack',
    customer: requestForm.name.trim(),
    phone: requestForm.phone.trim(),
    functionType: null,
    items: itemsSummary,
    guests: null,
    startDate: requestForm.deliveryDate || new Date().toISOString().slice(0, 10),
    endDate: requestForm.deliveryDate || new Date().toISOString().slice(0, 10),
    amount: subtotal.value,
    notes: requestForm.notes.trim(),
    lines: cartItems.value.map((line) => ({
      id: line.id,
      name: line.name,
      quantityKg: line.quantity,
      pricePerKg: line.price,
      lineTotal: line.lineTotal,
    })),
  }

  isSubmitting.value = true
  try {
    const res = await fetch(SNACK_ORDER_API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })

    if (!res.ok) {
      throw new Error(`Request failed with status ${res.status}`)
    }

    submitSuccess.value = 'Request sent successfully. Our team will contact you shortly.'
    resetCartAndForm()
  } catch {
    // Fallback keeps current app flow working when backend endpoint is not wired yet.
    const orderId = addOrder(payload)
    submitSuccess.value = `Request saved locally as ${orderId}. Connect backend endpoint to enable direct submission.`
    resetCartAndForm()
  } finally {
    isSubmitting.value = false
  }
}
</script>