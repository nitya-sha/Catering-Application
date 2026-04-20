<template>
  <div>
    <!-- Header -->
    <div class="mb-6">
      <button @click="$emit('back')"
        class="flex items-center gap-1.5 text-sm text-[#555] hover:text-[#7a1c2e] transition-colors mb-4">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
        </svg>
        Back to Dashboard
      </button>
      <h2 class="text-2xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Invoice Generator</h2>
      <p class="text-[#888] text-sm mt-1">Generate and print invoices for completed orders</p>
    </div>

    <!-- Order Selector -->
    <div class="bg-white rounded-xl border border-[#e8ddd0] p-6 shadow-sm mb-6">
      <label class="block text-sm font-medium text-[#444] mb-2">Select Order</label>
      <div class="relative max-w-lg">
        <select v-model="selectedOrderId"
          :class="selectedOrderId ? 'border-[#7a1c2e]' : 'border-[#ddd]'"
          class="w-full px-4 py-2.5 rounded-lg border bg-white text-sm text-[#333]
                 focus:outline-none appearance-none cursor-pointer transition-colors">
          <option value="">Choose an order...</option>
          <optgroup label="Catering Orders">
            <option v-for="o in cateringInvoiceOrders" :key="'c-'+o.id" :value="'c-'+o.id">
              #{{ o.id }} — {{ o.customer }} · {{ o.functionType }} (₹{{ o.amount.toLocaleString('en-IN') }})
            </option>
          </optgroup>
          <optgroup label="Retail Orders">
            <option v-for="o in retailInvoiceOrders" :key="'r-'+o.id" :value="'r-'+o.id">
              #{{ o.id }} — {{ o.customer }} · Retail (₹{{ o.amount.toLocaleString('en-IN') }})
            </option>
          </optgroup>
        </select>
        <svg class="w-4 h-4 text-[#aaa] absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none"
          fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
        </svg>
      </div>
    </div>

    <!-- Invoice Card -->
    <div v-if="selectedOrder" class="bg-white rounded-xl border border-[#e8ddd0] shadow-sm mb-6 overflow-hidden">
      <div id="invoice-content" class="p-8">

        <!-- Invoice Header -->
        <div class="flex items-start justify-between mb-8">
          <div>
  <h2 class="text-2xl font-bold" style="font-family: 'Georgia', serif;">
    <span class="text-[#7a1c2e]">Sri </span>
    <span class="text-[#1a1a1a]">Caterers</span>
  </h2>
  <p class="text-[#777] text-xs mt-0.5 italic">Catering That Cares</p>
  <p class="text-[#777] text-xs mt-1">Nanganallur, Chennai</p>
  <p class="text-[#777] text-xs">+91 97898 99971 / +91 86672 93539</p>
</div>
          <div class="text-right">
            <p class="text-sm font-bold text-[#1a1a1a] uppercase tracking-widest">INVOICE</p>
            <p class="text-[#7a1c2e] font-semibold mt-1">#{{ selectedOrder.id }}</p>
            <p class="text-[#888] text-xs mt-0.5">{{ invoiceDate }}</p>
          </div>
        </div>

        <!-- Divider -->
        <div class="h-px bg-[#f0e8de] mb-6"></div>

        <!-- Bill To -->
        <div class="mb-6">
          <p class="text-xs font-bold uppercase tracking-widest text-[#aaa] mb-2">Bill To</p>
          <p class="font-bold text-[#1a1a1a]">{{ selectedOrder.customer }}</p>
          <p class="text-[#777] text-sm">{{ selectedOrder.phone }}</p>
          <!-- Catering: function name + event dates -->
          <template v-if="!isRetailOrder">
            <p v-if="selectedOrder.functionType" class="text-[#777] text-sm">{{ selectedOrder.functionType }}</p>
            <p v-if="selectedOrder.startDate" class="text-[#777] text-sm">
              Event: {{ selectedOrder.startDate }}
              <span v-if="selectedOrder.endDate && selectedOrder.endDate !== selectedOrder.startDate">
                → {{ selectedOrder.endDate }}
              </span>
            </p>
          </template>
          <!-- Retail: delivery address + date -->
          <template v-else>
            <p v-if="retailOrderDetails?.delivery_address" class="text-[#777] text-sm">
              {{ retailOrderDetails.delivery_address }}
            </p>
            <p v-if="retailOrderDetails?.delivery_date" class="text-[#777] text-sm">
              Expected delivery: {{ retailOrderDetails.delivery_date }}
            </p>
          </template>
        </div>

        <!-- Catering Items Table -->
        <div v-if="!isRetailOrder" class="rounded-lg overflow-hidden border border-[#f0e8de] mb-6">
          <table class="w-full text-sm">
            <thead>
              <tr class="bg-[#faf6f0]">
                <th class="text-left px-4 py-3 text-xs font-bold uppercase tracking-wider text-[#888]">Description</th>
                <th v-if="selectedOrder.guests" class="text-center px-4 py-3 text-xs font-bold uppercase tracking-wider text-[#888]">Guests</th>
                <th class="text-right px-4 py-3 text-xs font-bold uppercase tracking-wider text-[#888]">Amount</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#f5ede4]">
              <tr v-for="(line, i) in invoiceLines" :key="i">
                <td class="px-4 py-3 text-[#333]">{{ line.desc }}</td>
                <td v-if="selectedOrder.guests" class="px-4 py-3 text-center text-[#777]">{{ selectedOrder.guests }}</td>
                <td class="px-4 py-3 text-right font-medium text-[#333]">₹{{ line.amount.toLocaleString('en-IN') }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Retail Items Table -->
        <div v-if="isRetailOrder" class="rounded-lg overflow-hidden border border-[#f0e8de] mb-6">
          <div v-if="retailLoading" class="text-center py-6 text-[#aaa] text-sm">Loading items…</div>
          <table v-else class="w-full text-sm">
            <thead>
              <tr class="bg-[#faf6f0]">
                <th class="text-left px-4 py-3 text-xs font-bold uppercase tracking-wider text-[#888]">SKU</th>
                <th class="text-left px-4 py-3 text-xs font-bold uppercase tracking-wider text-[#888]">Item</th>
                <th class="text-center px-4 py-3 text-xs font-bold uppercase tracking-wider text-[#888]">Qty</th>
                <th class="text-right px-4 py-3 text-xs font-bold uppercase tracking-wider text-[#888]">Unit Price</th>
                <th class="text-right px-4 py-3 text-xs font-bold uppercase tracking-wider text-[#888]">Total</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#f5ede4]">
              <tr v-for="item in retailOrderDetails?.items" :key="item.sku_code">
                <td class="px-4 py-3 text-[#999] text-xs">{{ item.sku_code }}</td>
                <td class="px-4 py-3 text-[#333]">
                  {{ item.item_name }}
                  <span class="text-xs text-[#aaa]">({{ item.unit_measure }})</span>
                </td>
                <td class="px-4 py-3 text-center text-[#555]">{{ item.quantity }}</td>
                <td class="px-4 py-3 text-right text-[#555]">₹{{ item.price_at_order.toLocaleString('en-IN') }}</td>
                <td class="px-4 py-3 text-right font-medium text-[#333]">₹{{ item.line_total.toLocaleString('en-IN') }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Additional Services (catering only) -->
<div v-if="!isRetailOrder && (selectedOrder.stalls?.length || selectedOrder.services?.length || selectedOrder.seer)"
  class="rounded-lg border border-[#f0e8de] mb-6 overflow-hidden">
  <div class="bg-[#faf6f0] px-4 py-2.5">
    <p class="text-xs font-bold uppercase tracking-wider text-[#888]">Additional Services (Quoted Separately)</p>
  </div>
  <div class="divide-y divide-[#f5ede4]">
    <div v-for="stallId in selectedOrder.stalls" :key="stallId"
      class="flex justify-between px-4 py-2.5 text-sm">
      <span class="text-[#333]">{{ menuData.addOnStalls?.find(s => s.id === stallId)?.name || stallId }}</span>
      <span class="text-[#aaa] text-xs self-center">Price on request</span>
    </div>
    <div v-for="svcId in selectedOrder.services" :key="svcId"
      class="flex justify-between px-4 py-2.5 text-sm">
      <span class="text-[#333]">{{ menuData.outsourcedServices?.find(s => s.id === svcId)?.name || svcId }}</span>
      <span class="text-[#aaa] text-xs self-center">Price on request</span>
    </div>
    <div v-if="selectedOrder.seer" class="flex justify-between px-4 py-2.5 text-sm">
      <span class="text-[#333]">Seer Bakshanam ({{ selectedOrder.seer }} sets)</span>
      <span class="text-[#aaa] text-xs self-center">Price on request</span>
    </div>
  </div>
</div>

<!-- Totals -->
<div class="flex justify-end mb-6">
  <div class="w-72 space-y-2">
    <div class="flex justify-between text-sm text-[#777]">
      <span>Subtotal</span>
      <span>₹{{ baseAmount.toLocaleString('en-IN') }}</span>
    </div>
    <div v-for="(charge, i) in extraCharges" :key="i" class="flex justify-between text-sm text-[#777]">
      <span>{{ charge.description || 'Extra charge' }}</span>
      <span>₹{{ (Number(charge.amount) || 0).toLocaleString('en-IN') }}</span>
    </div>
    <div class="h-px bg-[#f0e8de]"></div>
    <div class="flex justify-between font-bold text-base">
      <span class="text-[#1a1a1a]">Grand Total</span>
      <span class="text-[#7a1c2e]">₹{{ grandTotal.toLocaleString('en-IN') }}</span>
    </div>
    <div class="h-px bg-[#f0e8de]"></div>
    <div v-if="discount > 0" class="flex justify-between text-sm text-emerald-600">
  <span>Discount</span>
  <span>- ₹{{ (Number(discount) || 0).toLocaleString('en-IN') }}</span>
</div>
<div class="flex justify-between text-sm text-emerald-600">
  <span>Amount Paid</span>
  <span>₹{{ amountPaidDisplay.toLocaleString('en-IN') }}</span>
</div>
  </div>
</div>

        <!-- Status badge -->
        <div class="flex justify-between items-center">
          <p class="text-xs text-[#aaa] text-center flex-1">
            Thank you for your business! • Nanganallur, Chennai • +91 97898 99971
          </p>
          <span :class="{
            'bg-amber-100 text-amber-700': selectedOrder.status === 'pending',
            'bg-blue-100 text-blue-700': selectedOrder.status === 'confirmed',
            'bg-emerald-100 text-emerald-700': selectedOrder.status === 'completed',
            'bg-red-100 text-red-700': selectedOrder.status === 'cancelled',
          }" class="px-3 py-1 rounded-full text-xs font-semibold capitalize">
            {{ selectedOrder.status }}
          </span>
        </div>

      </div>
    
      <!-- Extra Charges Editor (no-print) -->
<div class="px-8 pb-4 no-print">
  <div class="border-t border-[#f0e8de] pt-4 space-y-4">
    <!-- Discount -->
    <div class="flex items-center gap-3">
      <label class="text-sm font-semibold text-[#444] w-24 shrink-0">Discount (₹)</label>
      <input v-model.number="discount" type="number" min="0" placeholder="e.g. 500"
        class="w-48 px-3 py-2 rounded-lg border border-[#ddd] text-sm focus:outline-none focus:border-[#7a1c2e]" />
    </div>
    <div class="flex items-center justify-between">
  <p class="text-sm font-semibold text-[#444]">Extra Charges <span class="text-xs font-normal text-[#aaa]">(UI only, not saved)</span></p>
  <div class="flex items-center gap-3">
    <button v-if="!isRetailOrder && (selectedOrder?.stalls?.length || selectedOrder?.services?.length || selectedOrder?.seer)"
      @click="loadAdditionalServices"
      class="flex items-center gap-1 text-xs text-[#2d5a27] font-medium hover:underline">
      <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
      </svg>
      Load Additional Services
    </button>
    <button @click="addExtraCharge"
      class="flex items-center gap-1 text-xs text-[#7a1c2e] font-medium hover:underline">
      <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
      </svg>
      Add Charge
    </button>
  </div>
</div>
    <div v-for="(charge, i) in extraCharges" :key="i" class="flex gap-2 mb-2">
      <input v-model="charge.description" type="text" placeholder="Description"
        class="flex-1 px-3 py-2 rounded-lg border border-[#ddd] text-sm focus:outline-none focus:border-[#7a1c2e]" />
      <input v-model.number="charge.amount" type="number" placeholder="Amount"
        class="w-32 px-3 py-2 rounded-lg border border-[#ddd] text-sm focus:outline-none focus:border-[#7a1c2e]" />
      <button @click="removeExtraCharge(i)" class="text-red-400 hover:text-red-600">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>
  </div>
</div>

      <!-- Print Button (outside invoice-content so it doesn't print) -->
      <div class="px-8 pb-6 flex justify-center no-print">
        <button @click="printInvoice"
          class="flex items-center gap-2 px-6 py-3 bg-[#7a1c2e] text-white font-semibold rounded-lg
                 hover:bg-[#8f2035] transition-colors shadow-sm text-sm">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z" />
          </svg>
          Print / Save as PDF
        </button>
      </div>
    </div>

    <!-- Empty state -->
    <div v-else class="bg-white rounded-xl border border-[#e8ddd0] p-12 shadow-sm text-center">
      <div class="w-14 h-14 rounded-full bg-[#f5f0e8] flex items-center justify-center mx-auto mb-4">
        <svg class="w-7 h-7 text-[#ccc]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
      </div>
      <p class="text-[#aaa] text-sm">Select an order above to generate its invoice</p>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useAuth } from '../composables/useAuth'

defineEmits(['back'])
const props = defineProps({
  orders:          { type: Array,  default: () => [] },
  initialOrderId:  { type: String, default: '' },
})
import menuData from '../data/data.json'

const API_BASE = 'http://127.0.0.1:8000'
const { authFetch } = useAuth()

// ── Order selector lists ───────────────────────────────────
// Normal list: only confirmed/completed. When pre-selected from Archive, inject
// that one archived order so the <select> can display it — without adding all archived.
const cateringInvoiceOrders = computed(() => {
  const list = props.orders.filter(o => o.type === 'Catering' && o.orderId &&
    ['confirmed', 'completed'].includes(o.status))
  if (props.initialOrderId?.startsWith('c-')) {
    const preId = Number(props.initialOrderId.slice(2))
    if (!list.find(o => o.orderId === preId || o.id === preId)) {
      const archived = props.orders.find(o => o.type === 'Catering' && (o.orderId === preId || o.id === preId))
      if (archived) return [...list, archived]
    }
  }
  return list
})

const retailInvoiceOrders = computed(() => {
  const list = props.orders.filter(o => o.type === 'Retail' && o.status !== 'cancelled')
  if (props.initialOrderId?.startsWith('r-')) {
    const preId = Number(props.initialOrderId.slice(2))
    if (!list.find(o => o.id === preId)) {
      const archived = props.orders.find(o => o.type === 'Retail' && o.id === preId)
      if (archived) return [...list, archived]
    }
  }
  return list
})

// ── Selected order state ───────────────────────────────────
const selectedOrderId    = ref('')         // 'c-{id}' or 'r-{id}'
const retailOrderDetails = ref(null)
const retailLoading      = ref(false)

// Pre-select when opened from Archive tab
onMounted(() => { if (props.initialOrderId) selectedOrderId.value = props.initialOrderId })
watch(() => props.initialOrderId, (val) => { if (val) selectedOrderId.value = val })

const isRetailOrder = computed(() => selectedOrderId.value.startsWith('r-'))

const selectedOrder = computed(() => {
  if (!selectedOrderId.value) return null
  if (isRetailOrder.value) {
    const id = Number(selectedOrderId.value.slice(2))
    return props.orders.find(o => o.type === 'Retail' && o.id === id) || null
  }
  const id = Number(selectedOrderId.value.slice(2))
  return props.orders.find(o => o.type === 'Catering' && o.id === id) || null
})

// Fetch itemized details when a retail order is selected
watch(selectedOrderId, async (val) => {
  extraCharges.value = []
  discount.value     = 0
  retailOrderDetails.value = null
  if (!val.startsWith('r-')) return
  const id = val.slice(2)
  retailLoading.value = true
  try {
    const res  = await authFetch(`${API_BASE}/api/retail/admin/orders/${id}/details`)
    const data = await res.json()
    if (res.ok) retailOrderDetails.value = data
  } catch (e) { console.warn('Could not fetch retail order details', e) }
  finally { retailLoading.value = false }
})

// ── Extra charges ──────────────────────────────────────────
const extraCharges = ref([])
const discount     = ref(0)

function addExtraCharge()     { extraCharges.value.push({ description: '', amount: 0 }) }
function removeExtraCharge(i) { extraCharges.value.splice(i, 1) }

function loadAdditionalServices() {
  const order = selectedOrder.value
  if (!order) return
  const newCharges = []
  order.stalls?.forEach(stall => {
    const name = menuData.addOnStalls?.find(s => s.id === stall)?.name || stall
    newCharges.push({ description: name, amount: 0 })
  })
  order.services?.forEach(svc => {
    const name = menuData.outsourcedServices?.find(s => s.id === svc)?.name || svc
    newCharges.push({ description: name, amount: 0 })
  })
  if (order.seer) newCharges.push({ description: `Seer Bakshanam (${order.seer} sets)`, amount: 0 })
  const existingDescs = extraCharges.value.map(c => c.description)
  newCharges.forEach(c => { if (!existingDescs.includes(c.description)) extraCharges.value.push(c) })
}

const extraTotal = computed(() =>
  extraCharges.value.reduce((sum, c) => sum + (Number(c.amount) || 0), 0)
)

// ── Invoice date ───────────────────────────────────────────
const invoiceDate = computed(() => {
  const d = isRetailOrder.value
    ? (retailOrderDetails.value?.created_at?.split(' ')[0] || new Date().toISOString().split('T')[0])
    : (selectedOrder.value?.date || new Date().toISOString().split('T')[0])
  return new Date(d).toLocaleDateString('en-IN', { year: 'numeric', month: 'long', day: 'numeric' })
})

// ── Catering invoice lines ─────────────────────────────────
const meals = ['Breakfast', 'Lunch', 'Evening Tiffin', 'Dinner']

function calcMealPrice(meal, count) {
  if (count === 0) return 0
  if (meal === 'Breakfast')      return count <= 5  ? 200 : 200 + (count - 5)  * 30
  if (meal === 'Lunch')          return count <= 19 ? 400 : 400 + (count - 19) * 25
  if (meal === 'Evening Tiffin') return count <= 4  ? 125 : 125 + (count - 4)  * 20
  if (meal === 'Dinner')         return count <= 19 ? 550 : 550 + (count - 19) * 30
  return 0
}

const invoiceLines = computed(() => {
  if (isRetailOrder.value || !selectedOrder.value?.days?.length) return []
  const lines = []
  selectedOrder.value.days.forEach((day, i) => {
    const dayLabel = day.name || `Day ${i + 1}`
    meals.forEach(meal => {
      const items  = day.selectedItems?.[meal] || []
      const guests = day.mealDetails?.[meal]?.guests || 0
      if (items.length > 0 && guests > 0) {
        const rate = calcMealPrice(meal, items.length)
        lines.push({ desc: `${dayLabel} — ${meal} (${items.length} items × ${guests} guests @ ₹${rate}/head)`, amount: rate * guests })
      }
    })
  })
  return lines
})

// ── Grand total ────────────────────────────────────────────
const baseAmount = computed(() => {
  if (!selectedOrder.value) return 0
  return isRetailOrder.value ? (retailOrderDetails.value?.total_cost || selectedOrder.value.amount) : selectedOrder.value.amount
})

const grandTotal = computed(() =>
  baseAmount.value + extraTotal.value - (Number(discount.value) || 0)
)

const amountPaidDisplay = computed(() => {
  if (!selectedOrder.value) return 0
  return isRetailOrder.value
    ? (retailOrderDetails.value?.amount_paid || selectedOrder.value.amountPaid || 0)
    : (selectedOrder.value.amountPaid || 0)
})

function printInvoice() { window.print() }
</script>

<style>
@media print {
  /* Hide everything except the invoice */
  body * { visibility: hidden; }
  #invoice-content, #invoice-content * { visibility: visible; }
  #invoice-content {
    position: fixed;
    top: 0; left: 0;
    width: 100%;
    padding: 40px;
  }
  .no-print { display: none !important; }
}
</style>