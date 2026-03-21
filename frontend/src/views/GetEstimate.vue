<template>
  <div class="min-h-screen bg-[#f5f0e8]">
    <div class="max-w-2xl mx-auto px-4 py-12">

      <!-- Page Title -->
      <div class="text-center mb-10">
        <p class="text-xs font-semibold uppercase tracking-[0.2em] text-[#7a1c2e] mb-2">Catering Estimate</p>
        <h1 class="text-4xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Plan Your Event</h1>
      </div>

      <!-- Step Indicator -->
      <div class="flex items-center justify-center mb-10 gap-0">
        <template v-for="(step, i) in steps" :key="step.key">
          <div class="flex items-center gap-1.5">
            <div :class="[
              'w-8 h-8 rounded-full flex items-center justify-center text-sm font-semibold transition-all duration-300',
              currentStep > i + 1
                ? 'bg-[#c47a1e] text-white'
                : currentStep === i + 1
                  ? 'bg-[#7a1c2e] text-white shadow-md'
                  : 'bg-white border-2 border-[#ddd] text-[#aaa]'
            ]">
              <svg v-if="currentStep > i + 1" class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7" />
              </svg>
              <span v-else>{{ i + 1 }}</span>
            </div>
            <span :class="[
              'text-xs font-medium hidden sm:block',
              currentStep === i + 1 ? 'text-[#7a1c2e]' : currentStep > i + 1 ? 'text-[#c47a1e]' : 'text-[#bbb]'
            ]">{{ step.label }}</span>
          </div>
          <div v-if="i < steps.length - 1"
            :class="['w-6 h-0.5 mx-1 transition-colors duration-300', currentStep > i + 1 ? 'bg-[#c47a1e]' : 'bg-[#ddd]']">
          </div>
        </template>
      </div>

      <!-- Step Card -->
      <div class="bg-white rounded-2xl shadow-sm border border-[#e8ddd0] p-8">

        <!-- STEP 1: Contact -->
        <div v-if="currentStep === 1">
          <h2 class="text-xl font-bold text-[#1a1a1a] mb-6" style="font-family: 'Georgia', serif;">Your Contact Details</h2>
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-[#444] mb-1.5">Full Name</label>
              <input v-model="form.name" type="text" placeholder="e.g. Ravi Kumar"
                class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                       focus:outline-none focus:border-[#7a1c2e] focus:ring-2 focus:ring-[#7a1c2e]/10 transition-all" />
            </div>
            <div>
              <label class="block text-sm font-medium text-[#444] mb-1.5">Phone Number</label>
              <input v-model="form.phone" type="tel" placeholder="e.g. +91 98765 43210"
                class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                       focus:outline-none focus:border-[#7a1c2e] focus:ring-2 focus:ring-[#7a1c2e]/10 transition-all" />
            </div>
            <div>
              <label class="block text-sm font-medium text-[#444] mb-1.5">Email (optional)</label>
              <input v-model="form.email" type="email" placeholder="e.g. ravi@email.com"
                class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                       focus:outline-none focus:border-[#7a1c2e] focus:ring-2 focus:ring-[#7a1c2e]/10 transition-all" />
            </div>
            <p v-if="stepError" class="text-red-500 text-sm">{{ stepError }}</p>
            <button @click="nextStep"
              class="w-full py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                     rounded-lg hover:shadow-md transition-all duration-200 text-sm">
              Continue
            </button>
          </div>
        </div>

        <!-- STEP 2: Function Type -->
        <div v-if="currentStep === 2">
          <h2 class="text-xl font-bold text-[#1a1a1a] mb-6" style="font-family: 'Georgia', serif;">Select Function Type</h2>
          <div class="space-y-4">
            <div class="relative">
              <select v-model="form.functionType"
                class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                       focus:outline-none focus:border-[#7a1c2e] appearance-none cursor-pointer">
                <option value="" disabled>Choose function type</option>
                <option v-for="fn in menuData.functionTypes" :key="fn" :value="fn">{{ fn }}</option>
              </select>
              <svg class="w-4 h-4 text-[#aaa] absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none"
                fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
              </svg>
            </div>
            <p v-if="stepError" class="text-red-500 text-sm">{{ stepError }}</p>
            <button @click="nextStep"
              class="w-full py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                     rounded-lg hover:shadow-md transition-all duration-200 text-sm">
              Continue
            </button>
          </div>
        </div>

        <!-- STEP 3: Date & Guests -->
        <div v-if="currentStep === 3">
          <h2 class="text-xl font-bold text-[#1a1a1a] mb-6" style="font-family: 'Georgia', serif;">Select Date Range</h2>
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-[#444] mb-1.5">Start Date</label>
              <div class="relative">
                <svg class="w-4 h-4 text-[#aaa] absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none"
                  fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
                <input v-model="form.startDate" type="date"
                  class="w-full pl-10 pr-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                         focus:outline-none focus:border-[#7a1c2e]" />
              </div>
            </div>
            <div>
              <label class="block text-sm font-medium text-[#444] mb-1.5">End Date</label>
              <div class="relative">
                <svg class="w-4 h-4 text-[#aaa] absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none"
                  fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
                <input v-model="form.endDate" type="date"
                  class="w-full pl-10 pr-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                         focus:outline-none focus:border-[#7a1c2e]" />
              </div>
            </div>
            <div>
              <label class="block text-sm font-medium text-[#444] mb-1.5">Number of Guests</label>
              <input v-model.number="form.guests" type="number" placeholder="e.g. 200" min="1"
                class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                       focus:outline-none focus:border-[#7a1c2e]" />
            </div>
            <p v-if="stepError" class="text-red-500 text-sm">{{ stepError }}</p>
            <button @click="nextStep"
              class="w-full py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                     rounded-lg hover:shadow-md transition-all duration-200 text-sm">
              Check Availability
            </button>
          </div>
        </div>

        <!-- STEP 4: Availability -->
        <div v-if="currentStep === 4" class="text-center py-4">
          <div class="w-16 h-16 rounded-full bg-[#fdf3dc] flex items-center justify-center mx-auto mb-5">
            <svg class="w-8 h-8 text-[#c47a1e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h2 class="text-2xl font-bold text-[#1a1a1a] mb-2" style="font-family: 'Georgia', serif;">We're Available!</h2>
          <p class="text-[#777] text-sm mb-8">
            Great news — we can serve your <strong class="text-[#1a1a1a]">{{ form.functionType }}</strong> on your selected date(s).
          </p>
          <button @click="nextStep"
            class="px-8 py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                   rounded-lg hover:shadow-md transition-all duration-200 text-sm">
            Customize Your Menu
          </button>
        </div>

        <!-- STEP 5: Customize Menu -->
        <div v-if="currentStep === 5">
          <div class="flex items-start justify-between mb-6">
            <h2 class="text-xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Customize Your Menu</h2>
            <div class="text-right">
              <p class="text-xs text-[#999]">Estimated Total</p>
              <p class="text-2xl font-bold text-[#7a1c2e]" style="font-family: 'Georgia', serif;">
                ₹{{ grandTotal.toLocaleString('en-IN') }}
              </p>
            </div>
          </div>

          <!-- Meal Tabs -->
          <div class="flex gap-1 mb-6 bg-[#f5f0e8] p-1 rounded-lg">
            <button v-for="meal in meals" :key="meal"
              @click="activeMeal = meal"
              :class="activeMeal === meal
                ? 'bg-white text-[#7a1c2e] shadow-sm font-semibold'
                : 'text-[#888] hover:text-[#555]'"
              class="flex-1 py-2 rounded-md text-sm font-medium transition-all duration-150">
              {{ meal }}
            </button>
          </div>

          <!-- Main Items -->
          <div class="mb-5">
            <h3 class="text-sm font-semibold text-[#444] uppercase tracking-wide mb-3">Main Items</h3>
            <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
              <label v-for="item in currentMealData.mainItems" :key="item.id"
                :class="isSelected(item.id) ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e0d8d0] bg-white'"
                class="flex items-center gap-2 px-3 py-2.5 rounded-lg border cursor-pointer
                       hover:border-[#7a1c2e]/50 transition-all duration-150 text-sm">
                <input type="checkbox" :value="item.id" v-model="selectedItems[activeMeal]"
                  class="accent-[#7a1c2e] w-4 h-4 flex-shrink-0" />
                <span class="text-[#333] text-xs">{{ item.name }}</span>
              </label>
            </div>
          </div>

          <!-- Accompaniments -->
          <div class="mb-5">
            <h3 class="text-sm font-semibold text-[#444] uppercase tracking-wide mb-3">Accompaniments</h3>
            <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
              <label v-for="item in currentMealData.accompaniments" :key="item.id"
                :class="isSelected(item.id) ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e0d8d0] bg-white'"
                class="flex items-center gap-2 px-3 py-2.5 rounded-lg border cursor-pointer
                       hover:border-[#7a1c2e]/50 transition-all duration-150 text-sm">
                <input type="checkbox" :value="item.id" v-model="selectedItems[activeMeal]"
                  class="accent-[#7a1c2e] w-4 h-4 flex-shrink-0" />
                <span class="text-[#333] text-xs">{{ item.name }}</span>
              </label>
            </div>
          </div>

          <!-- Cost Breakdown -->
          <div v-if="mealSubtotal > 0" class="bg-[#f9f5f0] border border-[#e8ddd0] rounded-lg p-4 mb-6">
            <p class="text-sm font-semibold text-[#333] mb-1">{{ activeMeal }} Cost Breakdown</p>
            <p class="text-xs text-[#777]">Base: {{ selectedItemsForMeal.length }} items @ ₹{{ perPlateForMeal }}/plate</p>
            <p class="text-xs text-[#777]">Per plate: ₹{{ perPlateForMeal }} × {{ form.guests }} guests = ₹{{ (perPlateForMeal * form.guests).toLocaleString('en-IN') }}</p>
            <p class="text-sm font-bold text-[#7a1c2e] mt-2">Subtotal: ₹{{ mealSubtotal.toLocaleString('en-IN') }}</p>
          </div>

          <!-- Add-on Stalls -->
          <div class="mb-5">
            <h3 class="text-sm font-semibold text-[#444] uppercase tracking-wide mb-3">Add-on Stalls</h3>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <label v-for="stall in menuData.addOnStalls" :key="stall.id"
                :class="selectedStalls.includes(stall.id) ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e0d8d0] bg-white'"
                class="flex items-center justify-between px-3 py-2.5 rounded-lg border cursor-pointer
                       hover:border-[#7a1c2e]/50 transition-all duration-150">
                <div class="flex items-center gap-2">
                  <input type="checkbox" :value="stall.id" v-model="selectedStalls"
                    class="accent-[#7a1c2e] w-4 h-4" />
                  <span class="text-xs text-[#333]">{{ stall.name }}</span>
                </div>
                <span class="text-xs font-semibold text-[#7a1c2e]">₹{{ stall.price.toLocaleString('en-IN') }}</span>
              </label>
            </div>
          </div>

          <!-- Seer Bakshanam -->
          <div class="mb-5">
            <h3 class="text-sm font-semibold text-[#444] uppercase tracking-wide mb-3">Seer Bakshanam</h3>
            <div class="relative w-48">
              <select v-model="seerCount"
                class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                       focus:outline-none focus:border-[#7a1c2e] appearance-none">
                <option value="">Select count (optional)</option>
                <option v-for="n in [10, 25, 50, 100]" :key="n" :value="n">{{ n }} sets</option>
              </select>
              <svg class="w-4 h-4 text-[#aaa] absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none"
                fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
              </svg>
            </div>
          </div>

          <!-- Outsourced Services -->
          <div class="mb-8">
            <h3 class="text-sm font-semibold text-[#444] uppercase tracking-wide mb-3">Outsourced Services <span class="text-[#aaa] font-normal">(Request Only)</span></h3>
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
              <label v-for="svc in menuData.outsourcedServices" :key="svc.id"
                :class="selectedServices.includes(svc.id) ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e0d8d0] bg-white'"
                class="flex items-start gap-2 px-3 py-2.5 rounded-lg border cursor-pointer
                       hover:border-[#7a1c2e]/50 transition-all duration-150">
                <input type="checkbox" :value="svc.id" v-model="selectedServices"
                  class="accent-[#7a1c2e] w-4 h-4 mt-0.5" />
                <div>
                  <p class="text-xs font-medium text-[#333]">{{ svc.name }}</p>
                  <p class="text-[10px] text-[#aaa]">{{ svc.note }}</p>
                </div>
              </label>
            </div>
          </div>

          <!-- Submit -->
          <button @click="goToReview"
            class="w-full py-3.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                   rounded-lg hover:shadow-lg transition-all duration-200 text-sm tracking-wide">
            Review & Confirm — ₹{{ grandTotal.toLocaleString('en-IN') }}
          </button>
        </div>

        <!-- STEP 6: Order Review & Confirmation -->
        <div v-if="currentStep === 6 && !orderPlaced">
          <h2 class="text-xl font-bold text-[#1a1a1a] mb-1" style="font-family: 'Georgia', serif;">Review Your Order</h2>
          <p class="text-sm text-[#888] mb-6">Please review your details before confirming.</p>

          <!-- Summary -->
          <div class="bg-[#f9f5f0] rounded-xl border border-[#e8ddd0] p-5 mb-6 space-y-3">
            <div class="flex justify-between text-sm">
              <span class="text-[#777]">Customer</span>
              <span class="font-medium text-[#333]">{{ form.name }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-[#777]">Phone</span>
              <span class="font-medium text-[#333]">{{ form.phone }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-[#777]">Function</span>
              <span class="font-medium text-[#333]">{{ form.functionType }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-[#777]">Date</span>
              <span class="font-medium text-[#333]">{{ form.startDate }} {{ form.endDate && form.endDate !== form.startDate ? '→ ' + form.endDate : '' }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-[#777]">Guests</span>
              <span class="font-medium text-[#333]">{{ form.guests }}</span>
            </div>
            <div class="h-px bg-[#e8ddd0]"></div>
            <div class="flex justify-between text-sm">
              <span class="text-[#777]">Estimate Total</span>
              <span class="font-bold text-[#1a1a1a]">₹{{ grandTotal.toLocaleString('en-IN') }}</span>
            </div>
          </div>

          <!-- Advance Payment Info -->
          <div class="bg-[#7a1c2e]/5 border border-[#7a1c2e]/20 rounded-xl p-5 mb-6">
            <p class="text-sm font-semibold text-[#7a1c2e] mb-1">Advance Payment (20%)</p>
            <p class="text-2xl font-bold text-[#7a1c2e]" style="font-family: 'Georgia', serif;">
              ₹{{ advanceAmount.toLocaleString('en-IN') }}
            </p>
            <p class="text-xs text-[#999] mt-1">Remaining ₹{{ remainingAmount.toLocaleString('en-IN') }} to be paid on the event day.</p>
          </div>

          <!-- Action Buttons -->
          <div class="space-y-3">
            <button @click="confirmOrder"
              class="w-full py-3.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                     rounded-lg hover:shadow-lg transition-all duration-200 text-sm flex items-center justify-center gap-2">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
              </svg>
              Confirm & Pay Advance ₹{{ advanceAmount.toLocaleString('en-IN') }}
            </button>
            <button @click="saveDraft"
              class="w-full py-3 border-2 border-[#ddd] text-[#555] font-semibold rounded-lg
                     hover:bg-[#f9f5f0] transition-all duration-200 text-sm">
              Save as Draft — Decide Later
            </button>
          </div>
        </div>

        <!-- ORDER PLACED / DRAFT SAVED -->
        <div v-if="orderPlaced" class="text-center py-6">
          <div class="w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-5 text-3xl"
            :class="isDraft ? 'bg-[#f5f0e8]' : 'bg-[#fdf3dc]'">
            {{ isDraft ? '📋' : '🎉' }}
          </div>
          <h2 class="text-2xl font-bold text-[#1a1a1a] mb-2" style="font-family: 'Georgia', serif;">
            {{ isDraft ? 'Draft Saved!' : 'Order Confirmed!' }}
          </h2>
          <p class="text-[#777] text-sm mb-1">
            {{ isDraft
              ? 'Your estimate has been saved as a draft.'
              : 'Your order has been placed successfully.' }}
          </p>
          <p v-if="!isDraft" class="text-[#777] text-sm mb-1">
            Advance paid: <strong class="text-[#7a1c2e]">₹{{ advanceAmount.toLocaleString('en-IN') }}</strong>
          </p>
          <p class="text-[#999] text-sm mb-8">
            {{ isDraft
              ? 'You can complete your order anytime from My Orders.'
              : `Our team will contact you at ${form.phone} shortly.` }}
          </p>
          <div class="flex flex-col sm:flex-row gap-3 justify-center">
            <RouterLink to="/my-orders"
              class="px-6 py-2.5 bg-[#7a1c2e] text-white font-semibold rounded-lg text-sm hover:bg-[#8f2035] transition-colors">
              View My Orders
            </RouterLink>
            <button @click="resetForm"
              class="px-6 py-2.5 border border-[#ddd] rounded-lg text-sm text-[#555] hover:bg-[#f9f5f0] transition-colors">
              New Estimate
            </button>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, reactive } from 'vue'
import menuData from '../data/data.json'
import { useOrders } from '../composables/useOrders'

const { addOrder } = useOrders()

const steps = [
  { key: 'contact', label: 'Contact' },
  { key: 'function', label: 'Function' },
  { key: 'dates', label: 'Date & Guests' },
  { key: 'availability', label: 'Availability' },
  { key: 'customize', label: 'Customize' },
  { key: 'confirm', label: 'Confirm' },
]

const meals = ['Breakfast', 'Lunch', 'Tiffin', 'Dinner']
const currentStep = ref(1)
const stepError = ref('')
const orderPlaced = ref(false)
const isDraft = ref(false)
const activeMeal = ref('Breakfast')
const seerCount = ref('')
const selectedStalls = ref([])
const selectedServices = ref([])

const selectedItems = reactive({
  Breakfast: [],
  Lunch: [],
  Tiffin: [],
  Dinner: [],
})

const form = reactive({
  name: '',
  phone: '',
  email: '',
  functionType: '',
  startDate: '',
  endDate: '',
  guests: null,
})

const currentMealData = computed(() => menuData.menuData[activeMeal.value])

const allMealItems = computed(() => {
  const all = {}
  meals.forEach(meal => {
    const data = menuData.menuData[meal]
    ;[...data.mainItems, ...data.accompaniments].forEach(item => {
      all[item.id] = item
    })
  })
  return all
})

function isSelected(id) {
  return selectedItems[activeMeal.value].includes(id)
}

const selectedItemsForMeal = computed(() =>
  selectedItems[activeMeal.value].map(id => allMealItems.value[id]).filter(Boolean)
)

const perPlateForMeal = computed(() =>
  selectedItemsForMeal.value.reduce((sum, item) => sum + item.pricePerPlate, 0)
)

const mealSubtotal = computed(() =>
  perPlateForMeal.value * (form.guests || 0)
)

const grandTotal = computed(() => {
  let total = 0
  meals.forEach(meal => {
    const items = selectedItems[meal].map(id => allMealItems.value[id]).filter(Boolean)
    const perPlate = items.reduce((sum, item) => sum + item.pricePerPlate, 0)
    total += perPlate * (form.guests || 0)
  })
  selectedStalls.value.forEach(id => {
    const stall = menuData.addOnStalls.find(s => s.id === id)
    if (stall) total += stall.price
  })
  return total
})

const advanceAmount = computed(() => Math.round(grandTotal.value * 0.2))
const remainingAmount = computed(() => grandTotal.value - advanceAmount.value)

function nextStep() {
  stepError.value = ''
  if (currentStep.value === 1) {
    if (!form.name.trim() || !form.phone.trim()) {
      stepError.value = 'Please fill in your name and phone number.'
      return
    }
  }
  if (currentStep.value === 2) {
    if (!form.functionType) {
      stepError.value = 'Please select a function type.'
      return
    }
  }
  if (currentStep.value === 3) {
    if (!form.startDate || !form.guests) {
      stepError.value = 'Please fill in start date and number of guests.'
      return
    }
    if (!form.endDate) form.endDate = form.startDate
  }
  currentStep.value++
}

function buildItemsSummary() {
  const parts = []
  meals.forEach(meal => {
    const names = selectedItems[meal].map(id => allMealItems.value[id]?.name).filter(Boolean)
    if (names.length) parts.push(`${meal}: ${names.join(', ')}`)
  })
  return parts.length ? parts.join(' | ') : 'Custom menu'
}

function goToReview() {
  currentStep.value = 6
}

function confirmOrder() {
  addOrder({
    customer: form.name,
    phone: form.phone,
    functionType: form.functionType,
    items: buildItemsSummary(),
    guests: form.guests,
    startDate: form.startDate,
    endDate: form.endDate,
    amount: grandTotal.value,
    status: 'confirmed',
  })
  isDraft.value = false
  orderPlaced.value = true
}

function saveDraft() {
  addOrder({
    customer: form.name,
    phone: form.phone,
    functionType: form.functionType,
    items: buildItemsSummary(),
    guests: form.guests,
    startDate: form.startDate,
    endDate: form.endDate,
    amount: grandTotal.value,
    status: 'draft',
  })
  isDraft.value = true
  orderPlaced.value = true
}

function resetForm() {
  Object.assign(form, { name: '', phone: '', email: '', functionType: '', startDate: '', endDate: '', guests: null })
  meals.forEach(m => selectedItems[m] = [])
  selectedStalls.value = []
  selectedServices.value = []
  seerCount.value = ''
  currentStep.value = 1
  orderPlaced.value = false
  isDraft.value = false
}
</script>