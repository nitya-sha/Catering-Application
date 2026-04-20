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
          <button @click="showChangePassword = true"
            class="flex items-center gap-1.5 text-xs text-[#7a1c2e] font-medium hover:underline mt-2">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z" />
            </svg>
            Change Password
          </button>
        </div>
      </div>

      <!-- Tabs -->

      <!-- Tabs -->
      <div class="flex gap-1 mb-6 bg-white border border-[#e8ddd0] rounded-xl p-1 shadow-sm w-fit">
        <button v-for="tab in tabs" :key="tab.key" @click="activeTab = tab.key"
          :class="activeTab === tab.key
            ? 'bg-[#7a1c2e] text-white shadow-sm'
            : 'text-[#888] hover:text-[#555] hover:bg-[#f5f0e8]'"
          class="px-5 py-2 rounded-lg text-sm font-medium transition-all duration-150">
          {{ tab.label }}
          <span v-if="tab.count > 0"
            :class="activeTab === tab.key ? 'bg-white/20 text-white' : 'bg-[#7a1c2e]/10 text-[#7a1c2e]'"
            class="ml-1.5 text-xs px-1.5 py-0.5 rounded-full font-semibold">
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
            class="bg-white rounded-xl border border-[#e8ddd0] shadow-sm hover:shadow-md transition-shadow overflow-hidden">

            <!-- Card Header -->
            <div class="p-5 pb-4">
              <!-- Status bar at top -->
              <div :class="{
                'bg-amber-50 border-amber-200':   order.status === 'draft' || order.status === 'pending',
                'bg-blue-50 border-blue-200':     order.status === 'confirmed',
                'bg-emerald-50 border-emerald-200': order.status === 'completed',
                'bg-red-50 border-red-200':       order.status === 'cancelled',
              }" class="border-b px-5 py-2.5 flex items-center justify-between -mx-0 rounded-t-xl">
                <div class="flex items-center gap-2">
                  <span :class="statusClass(order.status)"
                    class="px-2.5 py-0.5 rounded-full text-xs font-semibold capitalize">
                    {{ order.status }}
                  </span>
                  <span class="text-xs text-[#aaa]">Ref: {{ order.id }} · {{ order.date }}</span>
                </div>
                <p class="font-bold text-[#7a1c2e] text-lg" style="font-family: 'Georgia', serif;">
                  ₹{{ order.amount.toLocaleString('en-IN') }}
                </p>
              </div>

              <div class="pt-4">
                <!-- Draft action banner -->
                <div v-if="order.status === 'draft'"
                  class="bg-amber-50 border border-amber-200 rounded-lg px-4 py-2.5 mb-4 flex items-center justify-between">
                  <div class="flex items-center gap-2">
                    <span class="text-amber-600">📋</span>
                    <p class="text-amber-700 text-xs font-medium">Saved as draft. Complete to confirm.</p>
                  </div>
                  <button @click="completeOrder(order)"
                    class="px-3 py-1.5 bg-[#7a1c2e] text-white text-xs font-semibold rounded-lg hover:bg-[#8f2035] transition-colors ml-3 flex-shrink-0">
                    Complete Order
                  </button>
                </div>

                <!-- Title + date -->
                <h3 class="font-bold text-[#1a1a1a] text-xl mb-1" style="font-family: 'Georgia', serif;">
                  {{ order.functionType || order.type }}
                </h3>
                <div v-if="order.startDate" class="flex items-center gap-1.5 text-sm text-[#777] mb-4">
                  <svg class="w-3.5 h-3.5 text-[#7a1c2e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                      d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                  </svg>
                  {{ order.startDate }}
                  <span v-if="order.endDate && order.endDate !== order.startDate"> → {{ order.endDate }}</span>
                  <span v-if="order.numberOfDays" class="ml-1 px-2 py-0.5 bg-[#7a1c2e]/8 text-[#7a1c2e] text-xs rounded-full font-medium">
                    {{ order.numberOfDays }} day{{ order.numberOfDays !== 1 ? 's' : '' }}
                  </span>
                </div>
              </div>

              <!-- ── DAY-WISE BREAKDOWN ── -->
<div v-if="order.days && order.days.length > 0" class="mb-4">
  <p class="text-xs font-semibold uppercase tracking-wider text-[#bbb] mb-2">Day-wise Plan</p>
  <div class="space-y-2">
    <div v-for="(day, idx) in order.days" :key="idx"
      class="rounded-xl border border-[#ede5da] overflow-hidden">
      <!-- Day header -->
      <div class="bg-[#f9f5f0] px-3 py-2 flex items-center justify-between">
        <div class="flex items-center gap-2">
          <span class="w-5 h-5 rounded-full bg-[#7a1c2e] text-white text-[10px] font-bold flex items-center justify-center flex-shrink-0">
            {{ idx + 1 }}
          </span>
          <span class="font-semibold text-sm text-[#1a1a1a]">{{ day.name || 'Day ' + (idx + 1) }}</span>
        </div>
        <button @click="viewingOrderDay = { order, day, idx }"
          class="flex items-center gap-1 text-xs font-medium text-[#7a1c2e] hover:underline">
          View Details →
        </button>
      </div>
      <!-- Minimal meal names only -->
      <div class="px-3 py-2 bg-white flex flex-wrap gap-1.5">
        <template v-for="meal in ['Breakfast', 'Lunch', 'Evening Tiffin', 'Dinner']" :key="meal">
          <span v-if="day.selectedItems?.[meal]?.length > 0"
            class="px-2 py-0.5 bg-[#7a1c2e]/8 text-[#7a1c2e] text-xs rounded-full font-medium">
            {{ meal }}
          </span>
        </template>
        <span v-if="!hasMeals(day)" class="text-xs text-[#ccc] italic py-1">No meals selected</span>
      </div>
    </div>
  </div>
</div>

              <!-- Fallback tags for old orders without day data -->
              <div v-else class="flex flex-wrap gap-2 mb-4">
                <span v-for="tag in itemTags(order.items)" :key="tag"
                  class="px-2.5 py-1 bg-[#f5f0e8] text-[#555] text-xs rounded-lg border border-[#e8ddd0]">
                  {{ tag }}
                </span>
              </div>

              <!-- ── PAYMENT SUMMARY ── -->
              <div v-if="order.status !== 'draft' && order.status !== 'cancelled'"
                class="grid grid-cols-3 gap-2 mb-4">
                <div class="bg-[#f9f5f0] rounded-lg p-3 text-center">
                  <p class="text-xs text-[#999] mb-0.5">Total</p>
                  <p class="font-bold text-sm text-[#1a1a1a]">₹{{ order.amount.toLocaleString('en-IN') }}</p>
                </div>
                <div class="bg-emerald-50 border border-emerald-200 rounded-lg p-3 text-center">
  <p class="text-xs text-emerald-600 mb-0.5">Advance Paid</p>
  <p class="font-bold text-sm text-emerald-700">
    ₹{{ order.paymentMade ? (order.amountPaid || Math.round(order.amount * 0.2)).toLocaleString('en-IN') : '0' }}
  </p>
</div>
<div class="bg-amber-50 border border-amber-200 rounded-lg p-3 text-center">
  <p class="text-xs text-amber-600 mb-0.5">Remaining</p>
  <p class="font-bold text-sm text-amber-700">
    ₹{{ order.status === 'completed' ? '0' : order.paymentMade ? (order.amount - (order.amountPaid || Math.round(order.amount * 0.2))).toLocaleString('en-IN') : order.amount.toLocaleString('en-IN') }}
  </p>
</div>
              </div>
</div>
                <div v-if="order.status === 'confirmed'"
  class="bg-blue-50 border border-blue-200 rounded-lg px-4 py-3 flex items-center justify-between mb-1">
  <div>
    <p class="text-blue-800 text-xs font-semibold">Need help with your order?</p>
    <p class="text-blue-600 text-xs mt-0.5">Want to change your menu or pay via Cash / UPI? Call us directly.</p>
    
  </div>
  <a href="tel:+919789899971"
    class="flex items-center gap-1.5 px-3 py-1.5 bg-blue-600 text-white text-xs font-semibold rounded-lg hover:bg-blue-700 transition-colors flex-shrink-0 ml-3">
    <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
        d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
    </svg>
    Call Admin
  </a>
</div>

            <!-- Card Footer actions -->
<div class="border-t border-[#f0e8de] px-5 py-3 flex items-center justify-between bg-[#fdfaf7]">
  <div class="flex items-center gap-2">
    <!-- Edit Menu — for pending AND draft -->
    <RouterLink v-if="order.status === 'pending' || order.status === 'draft' || (order.status === 'confirmed' && daysUntilEvent(order.startDate) > 20)"
  :to="`/estimate?edit=${order.id}`"
      class="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-[#7a1c2e]
             border border-[#7a1c2e]/30 rounded-lg hover:bg-[#7a1c2e]/5 transition-colors">
      <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
          d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
      </svg>
      Edit Menu
    </RouterLink>
    <!-- Pay Now — for pending orders where payment not made AND has order_id -->
<button v-if="order.status === 'pending' && !order.paymentMade && order.orderId"
  @click="openPayment(order)"
  class="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-emerald-600
         border border-emerald-300 rounded-lg hover:bg-emerald-50 transition-colors">
  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
      d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z" />
  </svg>
  Pay Now
</button>
  </div>
    <!-- Cancel — this is MISSING, add it back -->
  <button v-if="(order.status === 'draft' || order.status === 'pending') && order.orderId"
  @click="promptCancel(order)"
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
                <span :class="statusClass(order.status)"
                  class="px-2.5 py-0.5 rounded-full text-xs font-semibold capitalize">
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

      <!-- Retail Orders Tab -->
      <div v-if="activeTab === 'retail'">
        <div v-if="retailLoading" class="flex justify-center py-16">
          <svg class="w-7 h-7 animate-spin text-[#7a1c2e]" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
          </svg>
        </div>
        <div v-else-if="!retailOrders.length" class="bg-white rounded-xl border border-[#e8ddd0] p-10 text-center shadow-sm">
          <div class="w-12 h-12 rounded-full bg-[#f5f0e8] flex items-center justify-center mx-auto mb-3">
            <svg class="w-6 h-6 text-[#ccc]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
            </svg>
          </div>
          <p class="text-[#aaa] text-sm mb-3">No retail orders yet.</p>
          <RouterLink to="/retail" class="text-sm text-[#7a1c2e] font-semibold hover:underline">
            Browse Sweets & Savouries →
          </RouterLink>
        </div>
        <div v-else class="space-y-4">
          <div v-for="order in retailOrders" :key="order.order_id"
            class="bg-white rounded-xl border border-[#e8ddd0] shadow-sm overflow-hidden hover:shadow-md transition-shadow">
            <!-- Status bar — 'Order Placed' shows as Pending -->
            <div class="px-5 py-3 border-b flex items-center justify-between" :class="{
              'bg-amber-50 border-amber-200':     order.status === 'Order Placed',
              'bg-blue-50 border-blue-200':       order.status === 'In Preparation',
              'bg-purple-50 border-purple-200':   order.status === 'Out for Delivery',
              'bg-emerald-50 border-emerald-200': order.status === 'Delivered',
              'bg-red-50 border-red-200':         order.status === 'Cancelled',
            }">
              <div class="flex items-center gap-2">
                <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full" :class="{
                  'bg-amber-100 text-amber-700':     order.status === 'Order Placed',
                  'bg-blue-100 text-blue-700':       order.status === 'In Preparation',
                  'bg-purple-100 text-purple-700':   order.status === 'Out for Delivery',
                  'bg-emerald-100 text-emerald-700': order.status === 'Delivered',
                  'bg-red-100 text-red-700':         order.status === 'Cancelled',
                }">
                  {{ order.status === 'Order Placed' ? 'Pending' : order.status }}
                </span>
                <span class="text-xs text-[#aaa]">Order #{{ order.order_id }}</span>
              </div>
              <RouterLink :to="`/retail/my-orders/${order.order_id}`"
                class="text-xs text-[#7a1c2e] font-medium hover:underline">
                View Receipt →
              </RouterLink>
            </div>
            <!-- Order body -->
            <div class="p-5">
              <div class="flex items-start justify-between mb-2">
                <div>
                  <p class="text-sm text-[#555] font-medium">
                    {{ Array.isArray(order.items_summary) ? order.items_summary.join(', ') : order.items_summary }}
                  </p>
                  <p class="text-xs text-[#aaa] mt-1 flex items-center gap-1">
                    <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                        d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                    </svg>
                    Ordered {{ order.created_at?.split(' ')[0] }}
                    <span v-if="order.delivery_date"> · Expected {{ order.delivery_date }}</span>
                  </p>
                </div>
                <p class="font-bold text-[#7a1c2e] text-lg" style="font-family: 'Georgia', serif;">
                  ₹{{ order.total_cost?.toLocaleString('en-IN') }}
                </p>
              </div>
              <p class="text-xs text-[#777] mb-3 flex items-start gap-1">
                <svg class="w-3 h-3 mt-0.5 shrink-0 text-[#7a1c2e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
                {{ order.delivery_address }}
              </p>
              <div class="flex items-center justify-between">
                <span class="text-xs px-2.5 py-1 rounded-full font-medium"
                  :class="order.payment_made ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'">
                  {{ order.payment_made ? 'Paid' : 'Payment Pending' }}
                </span>
                <button v-if="isRetailCancellable(order)" @click="promptRetailCancel(order)"
                  class="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-red-500 border border-red-200 rounded-lg hover:bg-red-50 transition-colors">
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                  </svg>
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Retail Cancel Modal -->
      <div v-if="retailOrderToCancel" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
        <div class="bg-white rounded-2xl shadow-2xl w-full max-w-sm p-6 text-center">
          <div class="w-12 h-12 rounded-full bg-red-100 flex items-center justify-center mx-auto mb-4">
            <svg class="w-6 h-6 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </div>
          <h3 class="text-lg font-bold text-[#1a1a1a] mb-1" style="font-family: 'Georgia', serif;">Cancel Order?</h3>
          <p class="text-sm text-[#888] mb-2">This action cannot be undone.</p>
          <p v-if="retailCancelError" class="text-xs text-red-500 mb-3">{{ retailCancelError }}</p>
          <div class="flex gap-3">
            <button @click="confirmRetailCancel" :disabled="retailCancelling"
              class="flex-1 py-2.5 bg-red-500 text-white font-semibold rounded-lg text-sm hover:bg-red-600 transition-colors disabled:opacity-60">
              {{ retailCancelling ? 'Cancelling...' : 'Yes, Cancel' }}
            </button>
            <button @click="retailOrderToCancel = null"
              class="flex-1 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0]">
              Keep Order
            </button>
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
              <span class="text-[#777]">Total Guests</span>
              <span class="font-medium text-[#333]">{{ totalGuests(selectedDraft) }}</span>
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
            <p class="text-xs text-[#999] mt-1">Remaining ₹{{ Math.round(selectedDraft.amount * 0.8).toLocaleString('en-IN') }} due on event day.</p>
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
    <!-- Change Password Popup -->
    <div v-if="showChangePassword" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-sm p-6">
        <div class="flex items-center justify-between mb-5">
          <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Change Password</h3>
          <button @click="showChangePassword = false; passwordError = ''; passwordSuccess = false"
            class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8]">
            <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
        <div v-if="passwordSuccess"
          class="mb-4 px-4 py-3 bg-green-50 border border-green-200 rounded-lg text-green-700 text-sm">
          Password changed successfully!
        </div>
        <div v-if="passwordError"
          class="mb-4 px-4 py-3 bg-red-50 border border-red-200 rounded-lg text-red-600 text-sm">
          {{ passwordError }}
        </div>
        <div class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-[#444] mb-1.5">Current Password</label>
            <input v-model="passwordForm.current" type="password" placeholder="Enter current password"
              class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm
                     focus:outline-none focus:border-[#7a1c2e]" />
          </div>
          <div>
            <label class="block text-sm font-medium text-[#444] mb-1.5">New Password</label>
            <input v-model="passwordForm.newPass" type="password" placeholder="Min. 6 characters"
              class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm
                     focus:outline-none focus:border-[#7a1c2e]" />
          </div>
          <div>
            <label class="block text-sm font-medium text-[#444] mb-1.5">Confirm New Password</label>
            <input v-model="passwordForm.confirm" type="password" placeholder="Re-enter new password"
              class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm
                     focus:outline-none focus:border-[#7a1c2e]" />
          </div>
          <button @click="handleChangePassword" :disabled="passwordLoading"
            class="w-full py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                   rounded-lg hover:shadow-md transition-all duration-200 text-sm disabled:opacity-60">
            {{ passwordLoading ? 'Changing...' : 'Change Password' }}
          </button>
        </div>
      </div>
    </div>
    <!-- ── VIEW DAY DETAILS POPUP ── -->
<div v-if="viewingOrderDay" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
  <div class="bg-white rounded-2xl shadow-2xl w-full max-w-lg max-h-[80vh] overflow-y-auto">
    <div class="flex items-center justify-between px-6 py-4 border-b border-[#f0e8de] sticky top-0 bg-white">
      <div>
        <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
          {{ viewingOrderDay.day.name || 'Day ' + (viewingOrderDay.idx + 1) }}
        </h3>
        <p class="text-xs text-[#999] mt-0.5">{{ viewingOrderDay.order.functionType }}</p>
      </div>
      <button @click="viewingOrderDay = null" class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8]">
        <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>
    <div class="p-6 space-y-4">
      <!-- Meal wise details -->
      <div v-for="meal in ['Breakfast', 'Lunch', 'Evening Tiffin', 'Dinner']" :key="meal">
        <div v-if="viewingOrderDay.day.selectedItems?.[meal]?.length > 0"
          class="rounded-xl border border-[#e8ddd0] overflow-hidden">
          <div class="bg-[#f9f5f0] px-4 py-2.5 flex items-center justify-between">
            <span class="font-semibold text-sm text-[#7a1c2e]">{{ meal }}</span>
            <div class="flex items-center gap-3 text-xs text-[#777]">
              <span v-if="viewingOrderDay.day.mealDetails?.[meal]?.time">
                🕐 {{ viewingOrderDay.day.mealDetails[meal].time }}
              </span>
              <span v-if="viewingOrderDay.day.mealDetails?.[meal]?.guests">
                👥 {{ viewingOrderDay.day.mealDetails[meal].guests }} guests
              </span>
            </div>
          </div>
          <div class="px-4 py-3 bg-white space-y-1.5">
            <p v-if="viewingOrderDay.day.mealDetails?.[meal]?.address"
              class="text-xs text-[#777] flex items-center gap-1">
              📍 {{ viewingOrderDay.day.mealDetails[meal].address }}
            </p>
            <p class="text-xs text-[#555]">
              {{ viewingOrderDay.day.selectedItems[meal].join(', ') }}
            </p>
          </div>
        </div>
      </div>
      <!-- Comments -->
      <div v-if="viewingOrderDay.day.comments"
        class="bg-amber-50 border border-amber-200 rounded-xl px-4 py-3">
        <p class="text-xs font-semibold text-amber-700 mb-1">📝 Special Instructions</p>
        <p class="text-xs text-amber-600">{{ viewingOrderDay.day.comments }}</p>
      </div>
    </div>
  </div>
</div>
<!-- ── PAYMENT POPUP ── -->
<div v-if="paymentOrder" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
  <div class="bg-white rounded-2xl shadow-2xl w-full max-w-sm p-6">
    <div class="flex items-center justify-between mb-5">
      <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Pay Advance</h3>
      <button @click="paymentOrder = null" class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8]">
        <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>
    <div class="bg-[#f9f5f0] rounded-xl p-4 mb-4 space-y-2 text-sm">
  <div class="flex flex-col gap-0.5">
    <span class="text-[#777]">Function</span>
    <span class="font-medium">{{ paymentOrder.functionType }}</span>
  </div>
      <div class="flex justify-between">
        <span class="text-[#777]">Total Amount</span>
        <span class="font-medium">₹{{ paymentOrder.amount.toLocaleString('en-IN') }}</span>
      </div>
    </div>
    <div class="space-y-4">
      <div>
        <label class="block text-sm font-medium text-[#444] mb-1.5">Amount to Pay (₹)</label>
        <input v-model.number="paymentForm.amount_paid" type="number" min="0"
          class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm
                 focus:outline-none focus:border-[#7a1c2e]" />
      </div>
      <input type="hidden" v-model="paymentForm.payment_type" value="Gateway Payment" />
      <p v-if="paymentError" class="text-red-500 text-xs">{{ paymentError }}</p>
      <p v-if="paymentSuccess" class="text-green-600 text-xs">Payment successful! Order confirmed.</p>
      <div class="flex gap-3">
        <button @click="submitPayment" :disabled="paymentLoading"
          class="flex-1 py-2.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                 rounded-lg text-sm hover:shadow-md transition-all disabled:opacity-60">
          {{ paymentLoading ? 'Processing...' : 'Confirm Payment' }}
        </button>
        <button @click="paymentOrder = null"
          class="px-4 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0]">
          Cancel
        </button>
      </div>
    </div>
  </div>
</div>
  </div>
</template>


<script setup>
import { ref, computed, onMounted, reactive } from 'vue'
import { useAuth } from '../composables/useAuth'
import { useOrders } from '../composables/useOrders'
import { useRoute } from 'vue-router'
import menuData from '../data/data.json'

const API_BASE = 'http://127.0.0.1:8000'

const route = useRoute()
const { currentUser, authFetch } = useAuth()
const { updateOrderStatus } = useOrders()

// ── Build flat id→name lookup from new sub-category structure ──
const allMenuItems = (() => {
  const map = {}
  const meals = ['Breakfast', 'Lunch', 'Tiffin', 'Dinner']
  meals.forEach(meal => {
    const mealData = menuData.menuData?.[meal]
    if (!mealData) return
    // New structure: each key is a sub-category containing an array of items
    Object.values(mealData).forEach(items => {
      if (Array.isArray(items)) {
        items.forEach(item => { map[item.id] = item.name })
      }
    })
  })
  return map
})()

// ── State ──
const activeTab     = ref(route.query.tab === 'retail' ? 'retail' : 'estimates')
const selectedDraft = ref(null)
const orderToCancel = ref(null)
const viewingOrderDay = ref(null) // { order, day, idx }
const paymentOrder  = ref(null)
const paymentForm   = reactive({ amount_paid: 0, payment_type: 'Gateway Payment' })
const paymentLoading = ref(false)
const paymentError  = ref('')
const paymentSuccess = ref(false)

function openPayment(order) {
  paymentOrder.value  = order
  paymentForm.amount_paid = Math.round(order.amount * 0.2)
  paymentForm.payment_type = 'Gateway Payment'
  paymentError.value  = ''
  paymentSuccess.value = false
}

async function submitPayment() {
  paymentLoading.value = true
  paymentError.value   = ''
  try {
    const res = await authFetch(`${API_BASE}/api/catering/leads/${paymentOrder.value.id}/pay`, {
      method: 'POST',
      body: JSON.stringify({
        amount_paid:  paymentForm.amount_paid,
        payment_type: paymentForm.payment_type
      })
    })
    if (res && res.ok) {
      paymentSuccess.value = true
      // Update local state
      const order = backendOrders.value.find(o => o.id === paymentOrder.value.id)
      if (order) {
        order.paymentMade = true
        order.amountPaid  = paymentForm.amount_paid
        order.status      = 'confirmed'
      }
      setTimeout(() => { paymentOrder.value = null }, 2000)
    } else {
      const data = await res.json()
      paymentError.value = data.detail || 'Payment failed.'
    }
  } catch (e) {
    paymentError.value = 'Could not connect to server.'
  } finally {
    paymentLoading.value = false
  }
}
const backendOrders = ref([])
const loading       = ref(false)
const retailOrders  = ref([])
const retailLoading = ref(false)
const retailOrderToCancel = ref(null)
const retailCancelling    = ref(false)
const retailCancelError   = ref('')
// ── Change password state ──
const showChangePassword = ref(false)
const passwordForm = reactive({ current: '', newPass: '', confirm: '' })
const passwordError = ref('')
const passwordSuccess = ref(false)
const passwordLoading = ref(false)

async function handleChangePassword() {
  passwordError.value = ''
  passwordSuccess.value = false
  if (!passwordForm.current || !passwordForm.newPass || !passwordForm.confirm) {
    passwordError.value = 'Please fill in all fields.'
    return
  }
  if (passwordForm.newPass.length < 6) {
    passwordError.value = 'New password must be at least 6 characters.'
    return
  }
  if (passwordForm.newPass !== passwordForm.confirm) {
    passwordError.value = 'New passwords do not match.'
    return
  }
  passwordLoading.value = true
  try {
    const res = await authFetch(`${API_BASE}/api/auth/change-password`, {
      method: 'PUT',
      body: JSON.stringify({
        current_password: passwordForm.current,
        new_password: passwordForm.newPass,
      })
    })
    if (res && res.ok) {
      passwordSuccess.value = true
      passwordForm.current = ''
      passwordForm.newPass = ''
      passwordForm.confirm = ''
    } else {
      const data = await res.json()
      passwordError.value = data.detail || 'Failed to change password.'
    }
  } catch (e) {
    passwordError.value = 'Could not connect to server.'
  } finally {
    passwordLoading.value = false
  }
}

// ── Fetch orders from backend ──
onMounted(async () => {
  loading.value = true
  retailLoading.value = true

  // Fetch catering orders
  try {
    const res = await authFetch(`${API_BASE}/api/catering/my-orders`)
    const data = await res.json()
    if (res.ok && data.data) {
  backendOrders.value = data.data
    .map(o => ({
        id:           o.id || o.lead_id,
        customer:     o.customer_name || currentUser.value?.name || '',
        phone:        o.phone_number  || currentUser.value?.phone || '',
        type:         'Catering',
        functionType: o.function_name || o.function_type || '',
        startDate:    o.start_date    || o.dates_of_function?.[0] || '',
        endDate:      o.end_date      || o.dates_of_function?.at(-1) || '',
        amount:      o.total_estimate || o.total_amount || o.total_bill_amount || 0,
amountPaid:  o.amount_paid || 0,
paymentMade: o.payment_made || false,
        date:         o.created_at?.split('T')[0] || o.start_date || '',
        status: (() => {
  const s = o.status?.toLowerCase() || ''
if (s === 'new lead' || s === 'new_lead') return o.payment_made ? 'confirmed' : 'pending'
  if (s === 'estimation submitted') return o.payment_made ? 'confirmed' : 'draft'
  if (s === 'confirmed') return 'confirmed'
  if (s === 'completed') return 'completed'
  if (s === 'cancelled') return 'cancelled'
  if (s === 'draft') return 'draft'
  return 'pending'
})(),
        days:         o.menu_data?.days || o.days || [],
        orderId:      o.order_id || null,
        items:        o.items || '',
        guests:       o.guests || 0,
      }))
    }
  } catch (e) {
    console.warn('Backend unavailable, falling back to localStorage')
  } finally {
    loading.value = false
  }

  // Fetch retail/snacks orders
  try {
    const res = await authFetch(`${API_BASE}/api/retail/my-orders`)
    const data = await res.json()
    retailOrders.value = Array.isArray(data) ? data : []
  } catch (e) {
    console.warn('Could not load retail orders', e)
  } finally {
    retailLoading.value = false
  }
})

// ── Use backend orders if available, else fall back to localStorage ──
const { orders } = useOrders()

const myOrders = computed(() => {
  if (backendOrders.value.length > 0) return backendOrders.value
  // localStorage fallback
  if (!currentUser.value?.phone) return []
  const phone = currentUser.value.phone.replace(/\s+/g, '')
  return orders.value.filter(o => o.phone && o.phone.replace(/\s+/g, '') === phone)
})

const myEstimates = computed(() => myOrders.value.filter(o => o.type === 'Catering'))
const myHistory   = computed(() => myOrders.value.filter(o => o.type === 'Snack' || o.status === 'completed'))

const tabs = computed(() => [
  { key: 'estimates', label: 'Catering Estimates', count: myEstimates.value.length },
  { key: 'history',   label: 'Order History',      count: myHistory.value.length   },
  { key: 'retail',    label: 'Retail Orders',        count: retailOrders.value.length },
])

// ── helpers ──────────────────────────────────────────────

function statusClass(s) {
  return {
    'bg-gray-100 text-gray-600':       s === 'draft',
    'bg-amber-100 text-amber-700':     s === 'pending',
    'bg-blue-100 text-blue-700':       s === 'confirmed',
    'bg-emerald-100 text-emerald-700': s === 'completed',
    'bg-red-100 text-red-700':         s === 'cancelled',
  }
}

function totalGuests(order) {
  if (order.days && order.days.length > 0)
    return order.days.reduce((sum, d) => sum + (parseInt(d.guests) || 0), 0)
  return order.guests || 0
}

function dayMeals(day) {
  const result = {}
  const mealKeys = ['Breakfast', 'Lunch', 'Evening Tiffin', 'Dinner']
  for (const meal of mealKeys) {
    const ids = day.selectedItems?.[meal] ?? []
    if (ids.length > 0) {
      const names = ids.map(id => allMenuItems[id] || id).filter(Boolean)
      if (names.length) result[meal] = names.join(', ')
    }
  }
  return result
}

function hasMeals(day) {
  return Object.keys(dayMeals(day)).length > 0
}

function itemTags(items) {
  if (!items) return []
  if (items.includes('|')) return items.split('|').map(s => s.trim()).filter(Boolean).slice(0, 4)
  return items.split(',').map(s => s.trim()).filter(Boolean).slice(0, 4)
}

// ── actions ──────────────────────────────────────────────

function completeOrder(order) { selectedDraft.value = order }

function confirmDraftOrder() {
  if (!selectedDraft.value) return
  updateOrderStatus(selectedDraft.value.id, 'confirmed')
  selectedDraft.value = null
}

function daysUntilEvent(startDate) {
  if (!startDate) return 999
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const eventDate = new Date(startDate)
  eventDate.setHours(0, 0, 0, 0)
  return Math.ceil((eventDate - today) / (1000 * 60 * 60 * 24))
}

// ── Retail order cancel helpers ───────────────────────────
function isRetailCancellable(order) {
  return order.status === 'Order Placed' && !order.payment_made
}

function promptRetailCancel(order) {
  retailOrderToCancel.value = order
  retailCancelError.value = ''
}

async function confirmRetailCancel() {
  if (!retailOrderToCancel.value) return
  retailCancelling.value = true
  retailCancelError.value = ''
  try {
    const res = await authFetch(
      `${API_BASE}/api/retail/my-orders/${retailOrderToCancel.value.order_id}/cancel`,
      { method: 'PATCH' }
    )
    if (!res || !res.ok) {
      const err = await res?.json()
      throw new Error(err?.detail || 'Cancellation failed.')
    }
    retailOrders.value = retailOrders.value.filter(o => o.order_id !== retailOrderToCancel.value.order_id)
    retailOrderToCancel.value = null
  } catch (e) {
    retailCancelError.value = e.message
  } finally {
    retailCancelling.value = false
  }
}

function promptCancel(order) { orderToCancel.value = order }
async function confirmCancel() {
  if (!orderToCancel.value) return
  const order = orderToCancel.value

  // Update localStorage
  updateOrderStatus(order.id, 'cancelled')

  // Cancel on backend if numeric ID
  if (!String(order.id).startsWith('SR')) {
    try {
      if (order.orderId) {
        await authFetch(`${API_BASE}/api/catering/my-orders/${order.orderId}`, {
          method: 'DELETE'
        })
      } else {
        await authFetch(`${API_BASE}/api/catering/my-orders/${order.id}`, {
          method: 'DELETE'
        })
      }
    } catch (e) { console.warn('Cancel API unavailable', e) }
  }

  // Remove from UI immediately
  backendOrders.value = backendOrders.value.filter(o => o.id !== order.id)
  orderToCancel.value = null
}
</script>