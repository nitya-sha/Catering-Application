<template>
    <div class="min-h-screen bg-[#f5f0e8]">
        <div class="max-w-2xl mx-auto px-6 py-8">

            <!-- Back -->
            <button @click="router.push('/retail/my-orders')"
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

            <!-- Digital Receipt -->
            <div v-else class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm overflow-hidden">

                <!-- Receipt header -->
                <div class="bg-[#7a1c2e] text-white px-6 py-6 text-center relative overflow-hidden">
                    <div class="absolute inset-0 opacity-10"
                        style="background-image: repeating-linear-gradient(45deg, #fff 0, #fff 1px, transparent 0, transparent 50%); background-size: 12px 12px;">
                    </div>
                    <div class="relative z-10">
                        <p class="text-xs text-[#e8b86d] font-bold uppercase tracking-widest mb-1">Sri Caterers</p>
                        <h1 class="text-2xl font-bold" style="font-family: 'Georgia', serif;">Order Receipt</h1>
                        <p class="text-white/70 text-sm mt-1">#{{ order.id }}</p>
                    </div>
                </div>

                <div class="p-6 space-y-5">

                    <!-- Status + dates -->
                    <div class="flex items-center justify-between">
                        <span class="text-xs font-semibold px-3 py-1 rounded-full capitalize" :class="{
                            'bg-amber-100 text-amber-700': order.status === 'Pending',
                            'bg-blue-100 text-blue-700': order.status === 'In Preparation',
                            'bg-purple-100 text-purple-700': order.status === 'Out for Delivery',
                            'bg-emerald-100 text-emerald-700': order.status === 'Delivered',
                            'bg-red-100 text-red-700': order.status === 'Cancelled',
                        }">
                            {{ order.status }}
                        </span>
                        <div class="text-right text-xs text-[#aaa]">
                            <p>Ordered: {{ order.created_at?.split('T')[0] || order.order_date }}</p>
                            <p v-if="order.expected_delivery_date">Delivery: {{ order.expected_delivery_date }}</p>
                        </div>
                    </div>

                    <!-- Delivery address -->
                    <div class="bg-[#f9f5f0] rounded-xl p-4">
                        <p class="text-xs font-semibold text-[#7a1c2e] uppercase tracking-wide mb-1">Delivery Address
                        </p>
                        <p class="text-sm text-[#555]">{{ order.delivery_address }}</p>
                    </div>

                    <!-- Items breakdown -->
                    <div>
                        <p class="text-xs font-semibold text-[#999] uppercase tracking-wide mb-3">Items Ordered</p>
                        <div class="space-y-2">
                            <div v-for="item in order.items" :key="item.catalog_item_id"
                                class="flex items-center justify-between py-2.5 border-b border-[#f0e8de] last:border-0">
                                <div>
                                    <p class="text-sm font-medium text-[#333]">{{ item.item_name }}</p>
                                    <p class="text-xs text-[#aaa]">
                                        ₹{{ item.price_at_purchase?.toLocaleString('en-IN') }} × {{ item.quantity }} {{
                                        item.unit_measure }}
                                    </p>
                                </div>
                                <p class="text-sm font-bold text-[#333]">
                                    ₹{{ (item.price_at_purchase * item.quantity).toLocaleString('en-IN') }}
                                </p>
                            </div>
                        </div>
                    </div>

                    <!-- Payment summary -->
                    <div class="bg-[#f9f5f0] rounded-xl p-4 space-y-2">
                        <p class="text-xs font-semibold text-[#999] uppercase tracking-wide mb-1">Payment</p>
                        <div class="flex justify-between text-sm text-[#666]">
                            <span>Subtotal</span>
                            <span>₹{{ order.total_amount?.toLocaleString('en-IN') }}</span>
                        </div>
                        <div class="flex justify-between text-sm text-[#666]">
                            <span>Amount Paid</span>
                            <span :class="order.amount_paid > 0 ? 'text-[#2d5a27] font-semibold' : 'text-[#aaa]'">
                                ₹{{ (order.amount_paid || 0).toLocaleString('en-IN') }}
                            </span>
                        </div>
                        <div class="border-t border-[#e8ddd0] pt-2 flex justify-between font-bold text-[#1a1a1a]">
                            <span>Balance Due</span>
                            <span class="text-[#7a1c2e]">
                                ₹{{ Math.max(0, (order.total_amount || 0) - (order.amount_paid ||
                                0)).toLocaleString('en-IN') }}
                            </span>
                        </div>
                        <div class="pt-1">
                            <span class="text-xs px-2.5 py-1 rounded-full font-medium" :class="order.payment_status === 'Paid'
                                ? 'bg-emerald-100 text-emerald-700'
                                : 'bg-amber-100 text-amber-700'">
                                {{ order.payment_status || 'Payment Pending' }}
                            </span>
                        </div>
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
import { ref, onMounted } from 'vue'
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
const order = ref(null)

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
