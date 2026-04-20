<template>
    <div class="min-h-screen bg-[#f5f0e8]">
        <div class="max-w-2xl mx-auto px-6 py-8">

            <!-- Back -->
            <button @click="router.push('/my-orders?tab=retail')"
                class="flex items-center gap-1.5 text-sm text-[#555] hover:text-[#7a1c2e] transition-colors mb-6">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                        d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                </svg>
                Back to My Orders
            </button>

            <!-- Loading -->
            <div v-if="loading" class="flex justify-center py-16">
                <svg class="w-7 h-7 animate-spin text-[#7a1c2e]" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
                </svg>
            </div>

            <!-- Not found -->
            <div v-else-if="!order" class="bg-white rounded-2xl border border-[#e8ddd0] p-12 text-center shadow-sm">
                <p class="text-[#aaa] text-sm">Order not found.</p>
            </div>

            <!-- Receipt card -->
            <div v-else class="bg-white rounded-xl border border-[#e8ddd0] shadow-sm overflow-hidden">

                <!-- Status bar — mirrors catering card header -->
                <div :class="{
                    'bg-amber-50 border-amber-200':     statusLabel === 'Pending',
                    'bg-blue-50 border-blue-200':       statusLabel === 'In Preparation',
                    'bg-purple-50 border-purple-200':   statusLabel === 'Out for Delivery',
                    'bg-emerald-50 border-emerald-200': statusLabel === 'Delivered',
                    'bg-red-50 border-red-200':         statusLabel === 'Cancelled',
                }" class="border-b px-6 py-3 flex items-center justify-between">
                    <div class="flex items-center gap-2">
                        <span :class="{
                            'bg-amber-100 text-amber-700':     statusLabel === 'Pending',
                            'bg-blue-100 text-blue-700':       statusLabel === 'In Preparation',
                            'bg-purple-100 text-purple-700':   statusLabel === 'Out for Delivery',
                            'bg-emerald-100 text-emerald-700': statusLabel === 'Delivered',
                            'bg-red-100 text-red-700':         statusLabel === 'Cancelled',
                        }" class="px-2.5 py-0.5 rounded-full text-xs font-semibold">
                            {{ statusLabel }}
                        </span>
                        <span class="text-xs text-[#aaa]">Order #{{ order.order_id }}</span>
                    </div>
                    <p class="font-bold text-[#7a1c2e] text-lg" style="font-family: 'Georgia', serif;">
                        ₹{{ order.total_cost?.toLocaleString('en-IN') }}
                    </p>
                </div>

                <div class="p-6 space-y-5">

                    <!-- Dates -->
                    <div class="flex items-center gap-4 text-xs text-[#777]">
                        <span class="flex items-center gap-1">
                            <svg class="w-3.5 h-3.5 text-[#7a1c2e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                    d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                            </svg>
                            Ordered: {{ orderDate }}
                        </span>
                        <span v-if="order.delivery_date" class="flex items-center gap-1">
                            <svg class="w-3.5 h-3.5 text-[#7a1c2e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                    d="M5 8h14M5 8a2 2 0 110-4h14a2 2 0 110 4M5 8v10a2 2 0 002 2h10a2 2 0 002-2V8m-9 4h4" />
                            </svg>
                            Expected delivery: {{ order.delivery_date }}
                        </span>
                    </div>

                    <!-- Delivery address -->
                    <div class="bg-[#f9f5f0] rounded-xl p-4">
                        <p class="text-xs font-semibold text-[#7a1c2e] uppercase tracking-wide mb-1.5">Delivery Address</p>
                        <p class="text-sm text-[#555]">{{ order.delivery_address }}</p>
                    </div>

                    <!-- Items breakdown -->
                    <div>
                        <p class="text-xs font-semibold text-[#999] uppercase tracking-wide mb-3">Items Ordered</p>
                        <div class="rounded-xl border border-[#e8ddd0] overflow-hidden">
                            <div v-for="(item, idx) in order.items" :key="item.sku_code"
                                class="flex items-center justify-between px-4 py-3 text-sm"
                                :class="idx < order.items.length - 1 ? 'border-b border-[#f0e8de]' : ''">
                                <div>
                                    <p class="font-medium text-[#333]">{{ item.item_name }}</p>
                                    <p class="text-xs text-[#aaa] mt-0.5">
                                        ₹{{ item.price_at_order?.toLocaleString('en-IN') }} × {{ item.quantity }} {{ item.unit_measure }}
                                    </p>
                                </div>
                                <p class="font-bold text-[#333]">
                                    ₹{{ item.line_total?.toLocaleString('en-IN') }}
                                </p>
                            </div>
                        </div>
                    </div>

                    <!-- Payment summary — 3-box grid matching catering style -->
                    <div class="grid grid-cols-3 gap-2">
                        <div class="bg-[#f9f5f0] rounded-lg p-3 text-center">
                            <p class="text-xs text-[#999] mb-0.5">Total</p>
                            <p class="font-bold text-sm text-[#1a1a1a]">₹{{ order.total_cost?.toLocaleString('en-IN') }}</p>
                        </div>
                        <div class="bg-emerald-50 border border-emerald-200 rounded-lg p-3 text-center">
                            <p class="text-xs text-emerald-600 mb-0.5">Amount Paid</p>
                            <p class="font-bold text-sm text-emerald-700">
                                ₹{{ (order.amount_paid || 0).toLocaleString('en-IN') }}
                            </p>
                        </div>
                        <div class="bg-amber-50 border border-amber-200 rounded-lg p-3 text-center">
                            <p class="text-xs text-amber-600 mb-0.5">Balance Due</p>
                            <p class="font-bold text-sm text-amber-700">
                                ₹{{ Math.max(0, (order.total_cost || 0) - (order.amount_paid || 0)).toLocaleString('en-IN') }}
                            </p>
                        </div>
                    </div>

                    <!-- Payment status badge -->
                    <div class="flex items-center justify-between">
                        <span class="text-xs px-2.5 py-1 rounded-full font-medium"
                            :class="order.payment_made ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'">
                            {{ order.payment_made ? 'Paid' : 'Payment Pending' }}
                        </span>
                        <!-- Payment is confirmed by admin only -->
                        <span v-if="!order.payment_made && statusLabel !== 'Cancelled'"
                            class="text-xs text-[#999] italic">Payment collected on delivery</span>
                    </div>

                    <!-- Contact note -->
                    <div class="bg-blue-50 border border-blue-200 rounded-xl p-4 text-xs text-blue-700">
                        Questions about your order? Call us at
                        <a href="tel:+919789899971" class="font-semibold hover:underline">+91 97898 99971</a>
                    </div>
                </div>
            </div>
        </div>

    </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuth } from '../composables/useAuth'

const route = useRoute()
const router = useRouter()
const { authFetch, isLoggedIn } = useAuth()

const API_BASE = 'http://127.0.0.1:8000'

if (!isLoggedIn()) {
    router.replace(`/login?redirect=/retail/my-orders/${route.params.id}`)
}

const loading = ref(true)
const order   = ref(null)

// ── Derived status label (maps DB value to UI label) ──────
const statusLabel = computed(() => {
    const s = order.value?.status || ''
    if (s === 'Order Placed') return 'Pending'
    return s
})

// ── Formatted order date (backend uses space not T) ────────
const orderDate = computed(() =>
    order.value?.created_at?.split(' ')[0] || order.value?.created_at?.split('T')[0] || '—'
)


onMounted(async () => {
    try {
        const res = await authFetch(`${API_BASE}/api/retail/my-orders/${route.params.id}`)
        if (res?.status === 404) {
            order.value = null
        } else {
            order.value = await res?.json()
        }
    } catch (e) {
        console.warn('Could not load order detail', e)
    } finally {
        loading.value = false
    }
})
</script>
