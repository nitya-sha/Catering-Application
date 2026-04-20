<template>
    <div class="min-h-screen bg-[#f5f0e8]">
        <div class="max-w-3xl mx-auto px-6 py-8">

            <!-- Header -->
            <div class="flex items-start justify-between mb-6">
                <div>
                    <h1 class="text-3xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">My Orders</h1>
                    <p class="text-[#888] text-sm mt-1">Your sweets & savouries order history.</p>
                </div>
                <RouterLink to="/snacks"
                    class="px-4 py-2.5 bg-[#7a1c2e] text-white text-sm font-semibold rounded-lg hover:bg-[#8f2035] transition-colors shadow-sm">
                    Browse Store
                </RouterLink>
            </div>

            <!-- Loading -->
            <div v-if="loading" class="flex justify-center py-16">
                <svg class="w-7 h-7 animate-spin text-[#7a1c2e]" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
                </svg>
            </div>

            <!-- Empty state -->
            <div v-else-if="!orders.length"
                class="bg-white rounded-2xl border border-[#e8ddd0] p-12 text-center shadow-sm">
                <div class="w-12 h-12 rounded-full bg-[#f5f0e8] flex items-center justify-center mx-auto mb-3">
                    <svg class="w-6 h-6 text-[#ccc]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
                    </svg>
                </div>
                <p class="text-[#aaa] text-sm mb-3">No orders yet.</p>
                <RouterLink to="/snacks" class="text-sm text-[#7a1c2e] font-semibold hover:underline">
                    Start shopping →
                </RouterLink>
            </div>

            <!-- Orders list -->
            <div v-else class="space-y-4">
                <div v-for="order in orders" :key="order.id"
                    class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm overflow-hidden hover:shadow-md transition-shadow">

                    <!-- Status bar -->
                    <div class="px-5 py-3 border-b flex items-center justify-between" :class="{
                        'bg-amber-50 border-amber-200': order.status === 'Pending',
                        'bg-blue-50 border-blue-200': order.status === 'In Preparation',
                        'bg-purple-50 border-purple-200': order.status === 'Out for Delivery',
                        'bg-emerald-50 border-emerald-200': order.status === 'Delivered',
                        'bg-red-50 border-red-200': order.status === 'Cancelled',
                    }">
                        <div class="flex items-center gap-2">
                            <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full capitalize" :class="{
                                'bg-amber-100 text-amber-700': order.status === 'Pending',
                                'bg-blue-100 text-blue-700': order.status === 'In Preparation',
                                'bg-purple-100 text-purple-700': order.status === 'Out for Delivery',
                                'bg-emerald-100 text-emerald-700': order.status === 'Delivered',
                                'bg-red-100 text-red-700': order.status === 'Cancelled',
                            }">
                                {{ order.status }}
                            </span>
                            <span class="text-xs text-[#aaa]">Order #{{ order.id }}</span>
                        </div>
                        <RouterLink :to="`/retail/my-orders/${order.id}`"
                            class="text-xs text-[#7a1c2e] font-medium hover:underline">
                            View Receipt →
                        </RouterLink>
                    </div>

                    <!-- Order body -->
                    <div class="p-5">
                        <div class="flex items-start justify-between mb-3">
                            <div>
                                <p class="text-sm text-[#555]">{{ order.items_summary }}</p>
                                <p class="text-xs text-[#aaa] mt-1 flex items-center gap-1">
                                    <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                            d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                                    </svg>
                                    Ordered {{ order.created_at?.split('T')[0] || order.order_date }}
                                    <span v-if="order.expected_delivery_date">
                                        · Expected {{ order.expected_delivery_date }}
                                    </span>
                                </p>
                            </div>
                            <p class="font-bold text-[#7a1c2e] text-lg" style="font-family: 'Georgia', serif;">
                                ₹{{ order.total_amount?.toLocaleString('en-IN') }}
                            </p>
                        </div>

                        <!-- Delivery address -->
                        <p class="text-xs text-[#777] mb-3 flex items-start gap-1">
                            <svg class="w-3 h-3 mt-0.5 flex-shrink-0 text-[#7a1c2e]" fill="none" stroke="currentColor"
                                viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                    d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                    d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                            </svg>
                            {{ order.delivery_address }}
                        </p>

                        <!-- Payment status -->
                        <div class="flex items-center justify-between">
                            <span class="text-xs px-2.5 py-1 rounded-full font-medium" :class="order.payment_status === 'Paid'
                                ? 'bg-emerald-100 text-emerald-700'
                                : 'bg-amber-100 text-amber-700'">
                                {{ order.payment_status || 'Payment Pending' }}
                            </span>

                            <!-- Cancel button — only for cancellable statuses -->
                            <button v-if="isCancellable(order)" @click="promptCancel(order)"
                                class="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-red-500 border border-red-200 rounded-lg hover:bg-red-50 transition-colors">
                                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                        d="M6 18L18 6M6 6l12 12" />
                                </svg>
                                Cancel Order
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Cancel confirmation modal -->
        <div v-if="orderToCancel" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
            <div class="bg-white rounded-2xl shadow-2xl w-full max-w-sm p-6 text-center">
                <div class="w-12 h-12 rounded-full bg-red-100 flex items-center justify-center mx-auto mb-4">
                    <svg class="w-6 h-6 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                    </svg>
                </div>
                <h3 class="text-lg font-bold text-[#1a1a1a] mb-1" style="font-family: 'Georgia', serif;">Cancel Order?
                </h3>
                <p class="text-sm text-[#888] mb-6">This action cannot be undone.</p>
                <p v-if="cancelError" class="text-xs text-red-500 mb-3">{{ cancelError }}</p>
                <div class="flex gap-3">
                    <button @click="confirmCancel" :disabled="cancelling"
                        class="flex-1 py-2.5 bg-red-500 text-white font-semibold rounded-lg text-sm hover:bg-red-600 transition-colors disabled:opacity-60">
                        {{ cancelling ? 'Cancelling...' : 'Yes, Cancel' }}
                    </button>
                    <button @click="orderToCancel = null"
                        class="flex-1 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0] transition-colors">
                        Keep Order
                    </button>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../composables/useAuth'

const router = useRouter()
const { authFetch, isLoggedIn } = useAuth()

const API_BASE = 'http://127.0.0.1:8000'

if (!isLoggedIn()) {
    router.replace('/login?redirect=/retail/my-orders')
}

const loading = ref(true)
const orders = ref([])
const orderToCancel = ref(null)
const cancelling = ref(false)
const cancelError = ref('')

// Statuses that allow self-cancellation (per requirements: unpaid/pending)
const CANCELLABLE_STATUSES = ['Pending']

function isCancellable(order) {
    return CANCELLABLE_STATUSES.includes(order.status) && order.payment_status !== 'Paid'
}

onMounted(async () => {
    try {
        const res = await authFetch(`${API_BASE}/api/retail/my-orders`)
        const data = await res.json()
        orders.value = Array.isArray(data) ? data : []
    } catch (e) {
        console.warn('Could not load retail orders', e)
    } finally {
        loading.value = false
    }
})

function promptCancel(order) {
    orderToCancel.value = order
    cancelError.value = ''
}

async function confirmCancel() {
    if (!orderToCancel.value) return
    cancelling.value = true
    cancelError.value = ''
    try {
        const res = await authFetch(
            `${API_BASE}/api/retail/my-orders/${orderToCancel.value.id}/cancel`,
            { method: 'PATCH' }
        )
        if (!res || !res.ok) {
            const err = await res?.json()
            throw new Error(err?.detail || 'Cancellation failed.')
        }
        // Remove from UI
        orders.value = orders.value.filter(o => o.id !== orderToCancel.value.id)
        orderToCancel.value = null
    } catch (e) {
        cancelError.value = e.message
    } finally {
        cancelling.value = false
    }
}
</script>
