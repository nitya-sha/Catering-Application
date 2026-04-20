<template>
    <div class="min-h-screen bg-[#f5f0e8]">
        <div class="max-w-3xl mx-auto px-6 py-10">

            <!-- Header -->
            <div class="mb-8">
                <button @click="router.push('/retail')"
                    class="flex items-center gap-1.5 text-sm text-[#555] hover:text-[#7a1c2e] transition-colors mb-4">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                    </svg>
                    Back to Store
                </button>
                <h1 class="text-3xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Checkout</h1>
                <p class="text-[#888] text-sm mt-1">Review your order and confirm delivery details.</p>
            </div>

            <!-- Empty cart guard -->
            <div v-if="!cartItems.length"
                class="bg-white rounded-2xl border border-[#e8ddd0] p-12 text-center shadow-sm">
                <p class="text-[#888] text-sm mb-4">Your cart is empty.</p>
                <RouterLink to="/retail"
                    class="inline-block px-5 py-2.5 bg-[#7a1c2e] text-white text-sm font-semibold rounded-lg hover:bg-[#8f2035] transition-colors">
                    Browse Sweets & Savouries
                </RouterLink>
            </div>

            <div v-else class="grid md:grid-cols-[1fr_320px] gap-6">

                <!-- Left: Delivery + Payment -->
                <div class="space-y-5">

                    <!-- Order Summary -->
                    <div class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm overflow-hidden">
                        <div class="px-6 py-4 border-b border-[#f0e8de] bg-[#faf6f0]">
                            <h2 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Your Order</h2>
                        </div>
                        <div class="p-5 space-y-3">
                            <div v-for="line in cartItems" :key="line.catalog_item_id"
                                class="flex items-center justify-between text-sm">
                                <div>
                                    <span class="font-medium text-[#333]">{{ line.item_name }}</span>
                                    <span class="text-[#aaa] ml-2">× {{ line.quantity }} {{ line.unit_measure }}</span>
                                </div>
                                <span class="font-semibold text-[#333]">₹{{ (line.quantity *
                                    line.price).toLocaleString('en-IN') }}</span>
                            </div>
                            <div class="border-t border-[#f0e8de] pt-3 flex justify-between font-bold text-[#1a1a1a]">
                                <span>Total</span>
                                <span class="text-[#7a1c2e]">₹{{ subtotal.toLocaleString('en-IN') }}</span>
                            </div>
                        </div>
                    </div>

                    <!-- Delivery Address -->
                    <div class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm overflow-hidden">
                        <div class="px-6 py-4 border-b border-[#f0e8de] bg-[#faf6f0]">
                            <h2 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Delivery Address
                            </h2>
                        </div>
                        <div class="p-5 space-y-3">
                            <!-- Toggle -->
                            <div class="flex gap-2">
                                <button @click="addressMode = 'saved'" :class="addressMode === 'saved'
                                    ? 'bg-[#7a1c2e] text-white'
                                    : 'bg-white text-[#555] border border-[#ddd] hover:border-[#7a1c2e]/30'"
                                    class="px-4 py-2 rounded-lg text-sm font-medium transition-all">
                                    Previous Address
                                </button>
                                <button @click="addressMode = 'new'" :class="addressMode === 'new'
                                    ? 'bg-[#7a1c2e] text-white'
                                    : 'bg-white text-[#555] border border-[#ddd] hover:border-[#7a1c2e]/30'"
                                    class="px-4 py-2 rounded-lg text-sm font-medium transition-all">
                                    New Address
                                </button>
                            </div>

                            <!-- Saved addresses dropdown -->
                            <div v-if="addressMode === 'saved'">
                                <div v-if="loadingAddresses" class="text-sm text-[#aaa] py-2">Loading addresses...</div>
                                <div v-else-if="!savedAddresses.length" class="text-sm text-[#aaa] py-2">
                                    No previous addresses found.
                                    <button @click="addressMode = 'new'"
                                        class="text-[#7a1c2e] font-medium hover:underline ml-1">Enter a new one
                                        →</button>
                                </div>
                                <div v-else>
                                    <div class="relative">
                                        <select v-model="selectedAddress"
                                            class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333] focus:outline-none focus:border-[#7a1c2e] appearance-none">
                                            <option value="" disabled>Select a previous address</option>
                                            <option v-for="addr in savedAddresses" :key="addr" :value="addr">{{ addr }}
                                            </option>
                                        </select>
                                        <svg class="w-4 h-4 text-[#aaa] absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none"
                                            fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                                d="M19 9l-7 7-7-7" />
                                        </svg>
                                    </div>
                                </div>
                            </div>

                            <!-- New address input -->
                            <div v-if="addressMode === 'new'">
                                <textarea v-model="newAddress" rows="3"
                                    placeholder="Enter your full delivery address including street, area, city and pincode..."
                                    class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333] focus:outline-none focus:border-[#7a1c2e] resize-none">
                </textarea>
                            </div>
                        </div>
                    </div>

                    <!-- Payment Options -->
                    <div class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm overflow-hidden">
                        <div class="px-6 py-4 border-b border-[#f0e8de] bg-[#faf6f0]">
                            <h2 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Payment</h2>
                        </div>
                        <div class="p-5 space-y-3">
                            <label class="flex items-center gap-3 p-3 rounded-xl border cursor-pointer transition-all"
                                :class="paymentMode === 'now' ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e8ddd0] hover:border-[#7a1c2e]/30'">
                                <input type="radio" v-model="paymentMode" value="now" class="accent-[#7a1c2e]" />
                                <div>
                                    <p class="text-sm font-semibold text-[#333]">Pay Now</p>
                                    <p class="text-xs text-[#aaa]">Pay full amount of ₹{{
                                        subtotal.toLocaleString('en-IN') }} online</p>
                                </div>
                            </label>
                            <label class="flex items-center gap-3 p-3 rounded-xl border cursor-pointer transition-all"
                                :class="paymentMode === 'later' ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e8ddd0] hover:border-[#7a1c2e]/30'">
                                <input type="radio" v-model="paymentMode" value="later" class="accent-[#7a1c2e]" />
                                <div>
                                    <p class="text-sm font-semibold text-[#333]">Pay on Delivery</p>
                                    <p class="text-xs text-[#aaa]">Pay via Cash / UPI when your order arrives</p>
                                </div>
                            </label>
                        </div>
                    </div>
                </div>

                <!-- Right: Summary + Submit -->
                <div class="bg-white rounded-2xl border border-[#e8ddd0] shadow-sm h-fit lg:sticky lg:top-8">
                    <div class="px-5 py-4 border-b border-[#f0e8de] bg-[#faf6f0]">
                        <h3 class="font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Order Summary</h3>
                    </div>
                    <div class="p-5 space-y-4">
                        <div class="space-y-2 text-sm">
                            <div class="flex justify-between text-[#666]">
                                <span>Items ({{ totalItems }})</span>
                                <span>₹{{ subtotal.toLocaleString('en-IN') }}</span>
                            </div>
                            <div class="flex justify-between text-[#666]">
                                <span>Delivery</span>
                                <span class="text-amber-600 font-medium">Applicable</span>
                            </div>
                            <div class="border-t border-[#f0e8de] pt-2 flex justify-between font-bold text-[#1a1a1a]">
                                <span>Total (excl. delivery)</span>
                                <span class="text-[#7a1c2e]">₹{{ subtotal.toLocaleString('en-IN') }}</span>
                            </div>
                        </div>

                        <!-- Delivery charges notice -->
                        <div class="bg-amber-50 border border-amber-200 rounded-lg px-3 py-2.5 text-xs text-amber-800">
                            <p class="font-semibold mb-0.5">Delivery charges apply</p>
                            <p class="text-amber-700 leading-snug">Delivery charges will be calculated based on your location and communicated before dispatch.</p>
                        </div>

                        <div class="space-y-2 text-xs text-[#888]">
                            <div class="flex items-center gap-2">
                                <svg class="w-3.5 h-3.5 text-[#2d5a27]" fill="none" stroke="currentColor"
                                    viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                        d="M5 13l4 4L19 7" />
                                </svg>
                                <span>Delivery within 5 business days</span>
                            </div>
                            <div class="flex items-center gap-2">
                                <svg class="w-3.5 h-3.5 text-[#2d5a27]" fill="none" stroke="currentColor"
                                    viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                        d="M5 13l4 4L19 7" />
                                </svg>
                                <span>Freshly made to order</span>
                            </div>
                        </div>

                        <p v-if="submitError"
                            class="text-xs text-red-500 bg-red-50 border border-red-200 rounded-lg px-3 py-2">
                            {{ submitError }}
                        </p>

                        <button @click="placeOrder" :disabled="isSubmitting"
                            class="w-full py-3 rounded-lg text-sm font-semibold text-white bg-gradient-to-r from-[#7a1c2e] to-[#a52840] hover:shadow-md disabled:opacity-60 disabled:cursor-not-allowed transition-all">
                            {{ isSubmitting ? 'Placing Order...' : `Place Order · ₹${subtotal.toLocaleString('en-IN')}`
                            }}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../composables/useAuth'
import { useRetailCart } from '../composables/useRetailCart'

const router = useRouter()
const { authFetch, isLoggedIn } = useAuth()
const { cartItems, totalItems, subtotal, clearCart } = useRetailCart()

const API_BASE = 'http://127.0.0.1:8000'

// ── Redirect to login if not authenticated ─────────────────
if (!isLoggedIn()) {
    router.replace('/login?redirect=/retail/checkout')
}

// ── State ──────────────────────────────────────────────────
const addressMode = ref('saved')
const savedAddresses = ref([])
const loadingAddresses = ref(true)
const selectedAddress = ref('')
const newAddress = ref('')
const paymentMode = ref('later')
const isSubmitting = ref(false)
const submitError = ref('')

// ── Load past addresses on mount ──────────────────────────
onMounted(async () => {
    try {
        const res = await authFetch(`${API_BASE}/api/retail/my-addresses`)
        const data = await res.json()
        // API returns array of address strings
        savedAddresses.value = Array.isArray(data) ? data : []
        if (savedAddresses.value.length) {
            selectedAddress.value = savedAddresses.value[0]
        } else {
            addressMode.value = 'new'
        }
    } catch (e) {
        console.warn('Could not load addresses', e)
        addressMode.value = 'new'
    } finally {
        loadingAddresses.value = false
    }
})

// ── Derived ────────────────────────────────────────────────
const deliveryAddress = computed(() =>
    addressMode.value === 'saved' ? selectedAddress.value : newAddress.value
)

// ── Place order ────────────────────────────────────────────
async function placeOrder() {
    submitError.value = ''

    if (!deliveryAddress.value.trim()) {
        submitError.value = 'Please enter or select a delivery address.'
        return
    }

    if (!cartItems.value.length) {
        submitError.value = 'Your cart is empty.'
        return
    }

    const payload = {
        delivery_address: deliveryAddress.value.trim(),
        cart_items: cartItems.value.map(line => ({
            catalog_item_id: line.catalog_item_id,
            quantity: line.quantity,
        })),
        payment_made: paymentMode.value === 'now',
        amount_paid: paymentMode.value === 'now' ? subtotal.value : 0,
    }

    isSubmitting.value = true
    try {
        const res = await authFetch(`${API_BASE}/api/retail/checkout`, {
            method: 'POST',
            body: JSON.stringify(payload),
        })

        if (!res || !res.ok) {
            const err = await res?.json()
            throw new Error(err?.detail || 'Checkout failed.')
        }

        // Success — clear cart and redirect to order history (snacks tab)
        clearCart()
        router.push('/my-orders?tab=retail')
    } catch (e) {
        submitError.value = e.message || 'Could not connect to server. Please try again.'
    } finally {
        isSubmitting.value = false
    }
}
</script>
