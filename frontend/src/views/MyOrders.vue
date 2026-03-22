<template>
  <div class="min-h-screen bg-[#f5f0e8]">
    <div class="max-w-3xl mx-auto px-6 py-8">

      <!-- Page Header -->
      <div class="flex items-start justify-between mb-6">
        <div>
          <h1 class="text-3xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">My Dashboard</h1>
          <p class="text-[#888] text-sm mt-1">View your estimates, orders, and profile.</p>
        </div>
        <RouterLink to="/estimate"
          class="px-4 py-2.5 bg-[#7a1c2e] text-white text-sm font-semibold rounded-lg
                 hover:bg-[#8f2035] transition-colors shadow-sm">
          New Estimate
        </RouterLink>
      </div>

      <!-- Profile Card -->
      <div class="bg-white rounded-xl border border-[#e8ddd0] p-5 shadow-sm mb-6 flex items-center gap-4">
        <div class="w-14 h-14 rounded-full bg-[#7a1c2e]/10 flex items-center justify-center flex-shrink-0">
          <svg class="w-7 h-7 text-[#7a1c2e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
          </svg>
        </div>
        <div>
          <p class="font-bold text-[#1a1a1a] text-lg" style="font-family: 'Georgia', serif;">{{ currentUser?.name }}</p>
          <div class="flex flex-wrap items-center gap-3 mt-1">
            <span class="flex items-center gap-1.5 text-sm text-[#777]">
              <svg class="w-3.5 h-3.5 text-[#7a1c2e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
              </svg>
              {{ currentUser?.phone }}
            </span>
            <span v-if="currentUser?.email" class="flex items-center gap-1.5 text-sm text-[#777]">
              <svg class="w-3.5 h-3.5 text-[#7a1c2e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
              </svg>
              {{ currentUser?.email }}
            </span>
          </div>
        </div>
      </div>

      <!-- Tabs -->
      <div class="flex gap-2 mb-6">
        <button v-for="tab in tabs" :key="tab.key" @click="activeTab = tab.key"
          :class="activeTab === tab.key ? 'bg-white border-[#ddd] text-[#1a1a1a] font-semibold shadow-sm' : 'text-[#888] hover:text-[#555]'"
          class="px-5 py-2 rounded-lg border border-transparent text-sm transition-all duration-150">
          {{ tab.label }}
          <span v-if="tab.count > 0" class="ml-1.5 text-xs bg-[#7a1c2e]/10 text-[#7a1c2e] px-1.5 py-0.5 rounded-full font-semibold">
            {{ tab.count }}
          </span>
        </button>
      </div>

      <!-- Saved Estimates -->
      <div v-if="activeTab === 'estimates'">
        <div v-if="myEstimates.length === 0" class="bg-white rounded-xl border border-[#e8ddd0] p-10 text-center shadow-sm">
          <div class="w-12 h-12 rounded-full bg-[#f5f0e8] flex items-center justify-center mx-auto mb-3">
            <svg class="w-6 h-6 text-[#ccc]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
          </div>
          <p class="text-[#aaa] text-sm mb-3">No estimates yet</p>
          <RouterLink to="/estimate" class="text-sm text-[#7a1c2e] font-semibold hover:underline">
            Create your first estimate →
          </RouterLink>
        </div>

        <div v-else class="space-y-4">
          <div v-for="order in myEstimates" :key="order.id"
            class="bg-white rounded-xl border border-[#e8ddd0] p-5 shadow-sm hover:shadow-md transition-shadow">

            <!-- Draft banner -->
            <div v-if="order.status === 'draft'"
              class="bg-amber-50 border border-amber-200 rounded-lg px-4 py-2.5 mb-4 flex items-center justify-between">
              <div class="flex items-center gap-2">
                <span class="text-amber-600 text-sm">📋</span>
                <p class="text-amber-700 text-xs font-medium">Saved as draft. Complete your order to confirm it.</p>
              </div>
              <button @click="completeOrder(order)"
                class="px-3 py-1.5 bg-[#7a1c2e] text-white text-xs font-semibold rounded-lg hover:bg-[#8f2035] transition-colors flex-shrink-0 ml-3">
                Complete Order
              </button>
            </div>

            <div class="flex items-start justify-between mb-2">
              <div class="flex items-center gap-2 flex-wrap">
                <h3 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
                  {{ order.functionType || order.type }}
                </h3>
                <span :class="{
                  'bg-gray-100 text-gray-600': order.status === 'draft',
                  'bg-amber-100 text-amber-700': order.status === 'pending',
                  'bg-blue-100 text-blue-700': order.status === 'confirmed',
                  'bg-emerald-100 text-emerald-700': order.status === 'completed',
                  'bg-red-100 text-red-700': order.status === 'cancelled',
                }" class="px-2.5 py-0.5 rounded-full text-xs font-semibold capitalize">
                  {{ order.status }}
                </span>
              </div>
              <p class="font-bold text-[#7a1c2e] text-lg flex-shrink-0" style="font-family: 'Georgia', serif;">
                ₹{{ order.amount.toLocaleString('en-IN') }}
              </p>
            </div>

            <p class="text-xs text-[#aaa] mb-3">Created: {{ order.date }} · Ref: {{ order.id }}</p>

            <div class="flex flex-wrap items-center gap-4 mb-3 text-sm text-[#666]">
              <span v-if="order.startDate" class="flex items-center gap-1.5">
                <svg class="w-3.5 h-3.5 text-[#7a1c2e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
                {{ order.startDate }}
              </span>
              <span v-if="order.guests" class="flex items-center gap-1.5">
                <svg class="w-3.5 h-3.5 text-[#7a1c2e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
                {{ order.guests }} guests
              </span>
            </div>

            <div class="flex flex-wrap gap-2 mb-4">
              <span v-for="tag in itemTags(order.items)" :key="tag"
                class="px-2.5 py-1 bg-[#f5f0e8] text-[#555] text-xs rounded-lg border border-[#e8ddd0]">
                {{ tag }}
              </span>
            </div>

            <!-- Cancel button — only for draft and pending -->
            <div v-if="order.status === 'draft' || order.status === 'pending'"
              class="border-t border-[#f0e8de] pt-3 flex justify-end">
              <button @click="promptCancel(order)"
                class="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-red-500
                       border border-red-200 rounded-lg hover:bg-red-50 transition-colors">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
                Cancel Order
              </button>
            </div>

          </div>
        </div>
      </div>

      <!-- Order History -->
      <div v-if="activeTab === 'history'">
        <div v-if="myHistory.length === 0" class="bg-white rounded-xl border border-[#e8ddd0] p-10 text-center shadow-sm">
          <p class="text-[#aaa] text-sm">No order history yet.</p>
        </div>
        <div v-else class="space-y-4">
          <div v-for="order in myHistory" :key="order.id"
            class="bg-white rounded-xl border border-[#e8ddd0] p-5 shadow-sm hover:shadow-md transition-shadow">
            <div class="flex items-start justify-between mb-2">
              <div class="flex items-center gap-2">
                <h3 class="font-bold text-[#1a1a1a]">{{ order.id }}</h3>
                <span :class="{
                  'bg-amber-100 text-amber-700': order.status === 'pending',
                  'bg-blue-100 text-blue-700': order.status === 'confirmed',
                  'bg-emerald-100 text-emerald-700': order.status === 'completed',
                  'bg-red-100 text-red-700': order.status === 'cancelled',
                }" class="px-2.5 py-0.5 rounded-full text-xs font-semibold capitalize">
                  {{ order.status }}
                </span>
              </div>
              <p class="font-bold text-[#7a1c2e]" style="font-family: 'Georgia', serif;">
                ₹{{ order.amount.toLocaleString('en-IN') }}
              </p>
            </div>
            <p class="text-sm text-[#666] mb-1 truncate max-w-md">{{ order.items }}</p>
            <p class="text-xs text-[#aaa]">{{ order.date }}</p>
          </div>
        </div>
      </div>

      <!-- Complete Order Modal -->
      <div v-if="selectedDraft" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
        <div class="bg-white rounded-2xl shadow-2xl w-full max-w-md p-6">
          <h3 class="text-lg font-bold text-[#1a1a1a] mb-1" style="font-family: 'Georgia', serif;">Complete Your Order</h3>
          <p class="text-sm text-[#888] mb-5">Review and confirm your draft order.</p>
          <div class="bg-[#f9f5f0] rounded-xl p-4 mb-5 space-y-2">
            <div class="flex justify-between text-sm">
              <span class="text-[#777]">Function</span>
              <span class="font-medium text-[#333]">{{ selectedDraft.functionType }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-[#777]">Date</span>
              <span class="font-medium text-[#333]">{{ selectedDraft.startDate }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-[#777]">Guests</span>
              <span class="font-medium text-[#333]">{{ selectedDraft.guests }}</span>
            </div>
            <div class="h-px bg-[#e8ddd0]"></div>
            <div class="flex justify-between text-sm font-bold">
              <span class="text-[#1a1a1a]">Total</span>
              <span class="text-[#1a1a1a]">₹{{ selectedDraft.amount.toLocaleString('en-IN') }}</span>
            </div>
          </div>
          <div class="bg-[#7a1c2e]/5 border border-[#7a1c2e]/20 rounded-xl p-4 mb-5">
            <p class="text-xs text-[#7a1c2e] font-semibold mb-0.5">Advance Payment (20%)</p>
            <p class="text-xl font-bold text-[#7a1c2e]">₹{{ Math.round(selectedDraft.amount * 0.2).toLocaleString('en-IN') }}</p>
            <p class="text-xs text-[#999] mt-1">Remaining ₹{{ Math.round(selectedDraft.amount * 0.8).toLocaleString('en-IN') }} on event day.</p>
          </div>
          <div class="flex gap-3">
            <button @click="confirmDraftOrder"
              class="flex-1 py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold rounded-lg text-sm hover:shadow-md transition-all">
              Confirm & Pay Advance
            </button>
            <button @click="selectedDraft = null"
              class="px-4 py-3 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0] transition-colors">
              Close
            </button>
          </div>
        </div>
      </div>

      <!-- Cancel Confirmation Modal -->
      <div v-if="orderToCancel" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
        <div class="bg-white rounded-2xl shadow-2xl w-full max-w-sm p-6 text-center">
          <div class="w-12 h-12 rounded-full bg-red-100 flex items-center justify-center mx-auto mb-4">
            <svg class="w-6 h-6 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </div>
          <h3 class="text-lg font-bold text-[#1a1a1a] mb-1" style="font-family: 'Georgia', serif;">Cancel Order?</h3>
          <p class="text-sm text-[#888] mb-6">
            Are you sure you want to cancel
            <strong class="text-[#333]">{{ orderToCancel.functionType }}</strong>?
            This action cannot be undone.
          </p>
          <div class="flex gap-3">
            <button @click="confirmCancel"
              class="flex-1 py-2.5 bg-red-500 text-white font-semibold rounded-lg text-sm hover:bg-red-600 transition-colors">
              Yes, Cancel Order
            </button>
            <button @click="orderToCancel = null"
              class="flex-1 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0] transition-colors">
              Keep Order
            </button>
          </div>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAuth } from '../composables/useAuth'
import { useOrders } from '../composables/useOrders'

const { currentUser } = useAuth()
const { orders, updateOrderStatus } = useOrders()

const activeTab = ref('estimates')
const selectedDraft = ref(null)
const orderToCancel = ref(null)

const myOrders = computed(() => {
  if (!currentUser.value?.phone) return []
  const phone = currentUser.value.phone.replace(/\s+/g, '')
  return orders.value.filter(o => o.phone && o.phone.replace(/\s+/g, '') === phone)
})

const myEstimates = computed(() => myOrders.value.filter(o => o.type === 'Catering'))
const myHistory = computed(() => myOrders.value.filter(o => o.type === 'Snack' || o.status === 'completed'))

const tabs = computed(() => [
  { key: 'estimates', label: 'Saved Estimates', count: myEstimates.value.length },
  { key: 'history', label: 'Order History', count: myHistory.value.length },
])

function itemTags(items) {
  if (!items) return []
  if (items.includes('|')) return items.split('|').map(s => s.trim()).filter(Boolean).slice(0, 4)
  return items.split(',').map(s => s.trim()).filter(Boolean).slice(0, 4)
}

function completeOrder(order) { selectedDraft.value = order }

function confirmDraftOrder() {
  if (!selectedDraft.value) return
  updateOrderStatus(selectedDraft.value.id, 'confirmed')
  selectedDraft.value = null
}

function promptCancel(order) { orderToCancel.value = order }

function confirmCancel() {
  if (!orderToCancel.value) return
  updateOrderStatus(orderToCancel.value.id, 'cancelled')
  orderToCancel.value = null
}
</script>