<template>
  <div class="min-h-screen bg-[#f5f0e8]">
    <div class="max-w-screen-2xl mx-auto px-6 py-8">

      <AnalyticsPanel v-if="activeTab === 'analytics'" :orders="allOrders" @back="activeTab = 'orders'" />
      <InvoicePanel v-else-if="activeTab === 'invoice'" :orders="allOrders" @back="activeTab = 'orders'" />
      <MenuPanel           v-else-if="activeTab === 'menu'"           @back="activeTab = 'orders'" />
      <SnacksCatalogPanel  v-else-if="activeTab === 'snacks-catalog'" @back="activeTab = 'orders'" />

      <template v-else>
        <!-- Header -->
        <div class="flex items-start justify-between mb-8">
          <div>
            <h1 class="text-3xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Admin Dashboard</h1>
            <p class="text-[#888] text-sm mt-1">Manage orders, analytics &amp; invoices</p>
          </div>
          <button @click="handleLogout"
            class="flex items-center gap-2 px-4 py-2 bg-white border border-[#ddd] rounded-lg text-sm
                   text-[#555] hover:bg-[#f8f8f8] transition-all shadow-sm">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
            </svg>
            Logout
          </button>
        </div>

        <!-- Stat Cards -->
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <div class="bg-white rounded-xl border border-[#e8ddd0] p-5 shadow-sm">
            <div class="flex items-center gap-4">
              <div class="w-12 h-12 rounded-xl bg-[#7a1c2e] flex items-center justify-center flex-shrink-0">
                <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M9 8h6m-5 0a3 3 0 110 6H9l3 3m-3-6h6m6 1a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div>
                <p class="text-xs text-[#999] font-medium uppercase tracking-wide">Revenue</p>
                <p class="text-xl font-bold text-[#1a1a1a] mt-0.5">₹{{ completedRevenue.toLocaleString('en-IN') }}</p>
              </div>
            </div>
          </div>
          <div class="bg-white rounded-xl border border-[#e8ddd0] p-5 shadow-sm">
            <div class="flex items-center gap-4">
              <div class="w-12 h-12 rounded-xl bg-[#2d5a27] flex items-center justify-center flex-shrink-0">
                <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                </svg>
              </div>
              <div>
                <p class="text-xs text-[#999] font-medium uppercase tracking-wide">Total Requests</p>
                <p class="text-xl font-bold text-[#1a1a1a] mt-0.5">{{ allOrders.length }}</p>
              </div>
            </div>
          </div>
          <div class="bg-white rounded-xl border border-[#e8ddd0] p-5 shadow-sm">
            <div class="flex items-center gap-4">
              <div class="w-12 h-12 rounded-xl bg-[#c47a1e] flex items-center justify-center flex-shrink-0">
                <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div>
                <p class="text-xs text-[#999] font-medium uppercase tracking-wide">Pending</p>
                <p class="text-xl font-bold text-[#1a1a1a] mt-0.5">{{ pendingCount }}</p>
              </div>
            </div>
          </div>
          <div class="bg-white rounded-xl border border-[#e8ddd0] p-5 shadow-sm">
            <div class="flex items-center gap-4">
              <div class="w-12 h-12 rounded-xl bg-[#3a5a8a] flex items-center justify-center flex-shrink-0">
                <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
              </div>
              <div>
                <p class="text-xs text-[#999] font-medium uppercase tracking-wide">Customers</p>
                <p class="text-xl font-bold text-[#1a1a1a] mt-0.5">{{ uniqueCustomers }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Tabs -->
        <div class="flex gap-2 mb-6 flex-wrap">
          <button v-for="tab in actionTabs" :key="tab.key" @click="activeTab = tab.key"
            :class="activeTab === tab.key ? 'bg-[#7a1c2e] text-white' : 'bg-white text-[#555] border border-[#ddd] hover:border-[#bbb]'"
            class="px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200">
            {{ tab.label }}
          </button>
        </div>

        <!-- Orders Table -->
        <div v-if="activeTab === 'orders'" class="bg-white rounded-xl border border-[#e8ddd0] shadow-sm overflow-hidden">
        <div class="px-6 py-4 border-b border-[#f0e8de] flex items-center justify-between gap-4">
           <div class="flex items-center justify-between w-full">
  <h2 class="text-lg font-semibold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">All Service Requests</h2>
  <RouterLink to="/estimate?walkin=true"
    class="flex items-center gap-1.5 px-3 py-2 text-xs font-semibold text-white
           bg-[#7a1c2e] rounded-lg hover:bg-[#8f2035] transition-colors">
    <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
    </svg>
    New Walk-in Order
  </RouterLink>
</div> 
            <div class="flex gap-2">
              <button v-for="filter in ['All', 'Catering', 'Retail']" :key="filter"
                @click="activeFilter = filter"
                :class="activeFilter === filter ? 'bg-[#f5f0e8] text-[#7a1c2e] font-semibold border border-[#ddd]' : 'text-[#888] hover:text-[#555]'"
                class="px-3 py-1.5 rounded-lg text-sm transition-all duration-150">
                {{ filter }}
              </button>
            </div>
          </div>
          <div class="overflow-x-auto">
            <table class="w-full text-sm">
              <thead>
                <tr class="bg-[#faf6f0] border-b border-[#f0e8de]">
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">ID</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Event Date</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Customer</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Type</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Amount</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Status</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Action</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-[#f5ede4]">
                <tr v-for="req in filteredRequests" :key="req.id" class="hover:bg-[#fdf9f5] transition-colors">
                  <td class="px-4 py-4 font-medium text-[#333]">{{ req.id }}</td>
                  <td class="px-4 py-4 text-[#777]">
  {{ req.startDate }}
  <span v-if="req.endDate && req.endDate !== req.startDate"> → {{ req.endDate }}</span>
</td>
                  <td class="px-4 py-4">
                    <p class="font-medium text-[#333]">{{ req.customer }}</p>
                    <p class="text-xs text-[#999] mt-0.5">{{ req.phone }}</p>
                  </td>
                  <td class="px-4 py-4">
                    <span :class="req.type === 'Catering' ? 'bg-[#7a1c2e]/10 text-[#7a1c2e]' : 'bg-[#1a1a1a]/10 text-[#333]'"
                      class="px-2.5 py-1 rounded-md text-xs font-semibold">{{ req.type }}</span>
                  </td>
                  <td class="px-4 py-4 font-semibold text-[#333]">₹{{ req.amount.toLocaleString('en-IN') }}</td>
                  <td class="px-4 py-4">
                    <span :class="{
                      'bg-gray-100 text-gray-600':       req.status === 'draft',
                      'bg-amber-100 text-amber-700':     req.status === 'pending',
                      'bg-blue-100 text-blue-700':       req.status === 'confirmed',
                      'bg-emerald-100 text-emerald-700': req.status === 'completed',
                      'bg-red-100 text-red-700':         req.status === 'cancelled',
                    }" class="px-2.5 py-1 rounded-full text-xs font-semibold capitalize">
                      {{ req.status }}
                    </span>
                  </td>
                  <td class="px-4 py-4">
                    <div class="flex items-center gap-2">
                      <!-- View button — catering only (popup shows catering-specific day/meal data) -->
                      <button v-if="req.type === 'Catering'" @click="viewOrder(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#555]
                               border border-[#ddd] rounded-lg hover:bg-[#f5f0e8] transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                        </svg>
                        View
                      </button>
                      <!-- Items summary for snacks rows -->
                      <span v-if="req.type === 'Retail'" class="text-xs text-[#777] max-w-[200px] truncate" :title="req.items">
                        {{ req.items || '—' }}
                      </span>
                      <!-- Status dropdown — catering only -->
                      <select v-if="req.type === 'Catering'" :value="req.status" @change="handleStatusUpdate(req.id, $event.target.value)"
                        class="text-xs px-2 py-1.5 rounded-lg border border-[#ddd] bg-white text-[#555]
                               focus:outline-none focus:border-[#7a1c2e] cursor-pointer">
                        <option value="draft">Draft</option>
                        <option value="pending">Pending</option>
                        <option value="confirmed">Confirmed</option>
                        <option value="completed">Completed</option>
                        <option value="cancelled">Cancelled</option>
                      </select>
                      <!-- Create Order button — for incomplete leads with no order_id -->
<RouterLink v-if="req.type === 'Catering' && !req.orderId" :to="`/estimate?edit=${req.id}`"
  class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#2d5a27]
         border border-[#2d5a27]/30 rounded-lg hover:bg-[#2d5a27]/5 transition-colors whitespace-nowrap">
  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
  </svg>
  Create Order
</RouterLink>
<!-- Edit button — for orders with order_id -->
<RouterLink v-if="req.type === 'Catering' && req.orderId" :to="`/estimate?edit=${req.id}`"
  class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#7a1c2e]
         border border-[#7a1c2e]/30 rounded-lg hover:bg-[#7a1c2e]/5 transition-colors whitespace-nowrap">
  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
      d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
  </svg>
  Edit
</RouterLink>
                      <!-- Delete button — only for catering orders -->
                      <button v-if="req.type === 'Catering' && req.orderId" @click="deleteOrder(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-red-500
                               border border-red-200 rounded-lg hover:bg-red-50 transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                        </svg>
                        Delete
                      </button>
                      <!-- Procurement button — only for confirmed/completed orders with orderId -->
                      <button v-if="req.type === 'Catering' && req.orderId && (req.status === 'confirmed' || req.status === 'completed')"
                        @click="openProcurement(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#2d5a27]
                               border border-[#2d5a27]/30 rounded-lg hover:bg-[#2d5a27]/5 transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01" />
                        </svg>
                        Procurement
                   </button>
                      <!-- Payment button — catering orders -->
                     <button v-if="req.type === 'Catering' && req.orderId && (req.status === 'pending' || req.status === 'confirmed' || req.status === 'completed')"
  @click="openAdminPayment(req)"
  class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#3a5a8a]
         border border-[#3a5a8a]/30 rounded-lg hover:bg-[#3a5a8a]/5 transition-colors whitespace-nowrap cursor-pointer">
  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
      d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z" />
  </svg>
  Payment
</button>
                      <!-- Payment button — snacks orders (unpaid only) -->
                      <button v-if="req.type === 'Retail' && !req.paymentMade && req.status !== 'cancelled'"
  @click="openAdminPayment(req)"
  class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#3a5a8a]
         border border-[#3a5a8a]/30 rounded-lg hover:bg-[#3a5a8a]/5 transition-colors whitespace-nowrap cursor-pointer">
  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
      d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z" />
  </svg>
  Payment
</button>
                    </div>
                  </td>
                </tr>
              </tbody> 
              </table>
          </div>
          <div v-if="filteredRequests.length === 0" class="text-center py-12 text-[#aaa] text-sm">No service requests found.</div>
        </div>

      </template>
    </div>

    <!-- ── ORDER DETAILS POPUP ── -->
    <div v-if="viewingOrder" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-lg max-h-[80vh] overflow-y-auto">
        <div class="flex items-center justify-between px-6 py-4 border-b border-[#f0e8de] sticky top-0 bg-white">
          <div>
            <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
              Order #{{ viewingOrder.id }} — {{ viewingOrder.customer }}
            </h3>
            <p class="text-xs text-[#999] mt-0.5">
              {{ viewingOrder.functionType }} ·
              {{ viewingOrder.startDate }}{{ viewingOrder.endDate !== viewingOrder.startDate ? ' → ' + viewingOrder.endDate : '' }}
            </p>
          </div>
          <button @click="viewingOrder = null" class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8]">
            <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
        <div class="p-6">
          <!-- Day wise breakdown -->
          <div v-if="viewingOrder.days && viewingOrder.days.length > 0" class="space-y-4">
            <div v-for="(day, i) in viewingOrder.days" :key="i"
              class="rounded-xl border border-[#e8ddd0] overflow-hidden">
              <div class="bg-[#f9f5f0] px-4 py-2.5 flex items-center justify-between">
                <div class="flex items-center gap-2">
                  <span class="w-5 h-5 rounded-full bg-[#7a1c2e] text-white text-[10px] font-bold flex items-center justify-center">
                    {{ i + 1 }}
                  </span>
                  <span class="font-semibold text-sm text-[#1a1a1a]">{{ day.name || 'Day ' + (i + 1) }}</span>
                </div>
              </div>
              <div class="px-4 py-3 bg-white space-y-1.5">
                <div v-for="meal in ['Breakfast', 'Lunch', 'Evening Tiffin', 'Dinner']" :key="meal">
  <div v-if="day.selectedItems?.[meal]?.length > 0" class="mb-2">
    <div class="flex items-center justify-between mb-0.5">
      <span class="text-xs font-semibold text-[#7a1c2e]">{{ meal }}</span>
      <div class="flex items-center gap-2 text-xs text-[#777]">
        <span v-if="day.mealDetails?.[meal]?.time">🕐 {{ day.mealDetails[meal].time }}</span>
        <span v-if="day.mealDetails?.[meal]?.guests">👥 {{ day.mealDetails[meal].guests }} guests</span>
      </div>
    </div>
    <p v-if="day.mealDetails?.[meal]?.address" class="text-xs text-[#777] mb-0.5">
      📍 {{ day.mealDetails[meal].address }}
    </p>
    <span class="text-xs text-[#555]">
      {{ day.selectedItems[meal].map(id => allMenuItems[id] || id).join(', ') }}
    </span>
  </div>
</div>
                <p v-if="!hasAnyItems(day)" class="text-xs text-[#ccc] italic">No items selected</p>
              </div>
            </div>
          </div>
          <!-- Fallback for orders without day data -->
          <div v-else>
            <p class="text-sm text-[#555]">{{ viewingOrder.items || 'No item details available' }}</p>
          </div>
          <!-- Stalls, Services, Seer -->
          <div v-if="viewingOrder.stalls?.length > 0 || viewingOrder.services?.length > 0 || viewingOrder.seer"
            class="mt-4 rounded-xl border border-[#e8ddd0] overflow-hidden">
            <div class="bg-[#f9f5f0] px-4 py-2.5">
              <p class="text-xs font-semibold text-[#7a1c2e] uppercase tracking-wide">Additional Services <span class="normal-case font-normal text-[#888]">(Quoted Separately)</span></p>
            </div>
            <div class="px-4 py-3 bg-white space-y-2">
              <div v-if="viewingOrder.stalls?.length > 0" class="flex items-center justify-between text-xs">
                <span class="text-[#777]">Add-on Stalls</span>
                <span class="text-[#555] font-medium">{{ viewingOrder.stalls.map(id => menuData.addOnStalls?.find(s => s.id === id)?.name || id).join(', ') }}</span>
              </div>
              <div v-if="viewingOrder.services?.length > 0" class="flex items-center justify-between text-xs">
                <span class="text-[#777]">Outsourced Services</span>
                <span class="text-[#555] font-medium">{{ viewingOrder.services.map(id => menuData.outsourcedServices?.find(s => s.id === id)?.name || id).join(', ') }}</span>
              </div>
              <div v-if="viewingOrder.seer" class="flex items-center justify-between text-xs">
                <span class="text-[#777]">Seer Bakshanam</span>
                <span class="text-[#555] font-medium">{{ viewingOrder.seer }} sets</span>
              </div>
            </div>
          </div>

          <!-- Payment summary -->
          <div class="grid grid-cols-3 gap-3 mt-5">
            <div class="bg-[#f9f5f0] rounded-lg p-3 text-center">
              <p class="text-xs text-[#999] mb-0.5">Total</p>
              <p class="font-bold text-sm text-[#1a1a1a]">₹{{ viewingOrder.amount.toLocaleString('en-IN') }}</p>
            </div>
            <div class="bg-emerald-50 border border-emerald-200 rounded-lg p-3 text-center">
  <p class="text-xs text-emerald-600 mb-0.5">Advance</p>
  <p class="font-bold text-sm text-emerald-700">
    ₹{{ viewingOrder.paymentMade ? (viewingOrder.amountPaid || Math.round(viewingOrder.amount * 0.2)).toLocaleString('en-IN') : '0' }}
  </p>
</div>
<div class="bg-amber-50 border border-amber-200 rounded-lg p-3 text-center">
  <p class="text-xs text-amber-600 mb-0.5">Remaining</p>
  <p class="font-bold text-sm text-amber-700">
    ₹{{ viewingOrder.status === 'completed' ? '0' : viewingOrder.paymentMade ? (viewingOrder.amount - (viewingOrder.amountPaid || Math.round(viewingOrder.amount * 0.2))).toLocaleString('en-IN') : viewingOrder.amount.toLocaleString('en-IN') }}
  </p>
</div>
          </div>
        </div>
      </div>
    </div>
<!-- ── PROCUREMENT POPUP ── -->
    <div v-if="procurementOrder" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-lg">
        <div class="flex items-center justify-between px-6 py-4 border-b border-[#f0e8de]">
          <div>
            <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
              Procurement — Order #{{ procurementOrder.id }}
            </h3>
            <p class="text-xs text-[#999] mt-0.5">
              {{ procurementOrder.customer }} · {{ procurementOrder.functionType }} · {{ procurementOrder.startDate }}
            </p>
          </div>
          <button @click="procurementOrder = null" class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8]">
            <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
        <div class="p-6 space-y-4">
          <!-- Shopping List -->
          <div>
            <label class="block text-sm font-semibold text-[#444] mb-1.5">Shopping List</label>
            <textarea v-model="procurementForm.shopping_list_text" rows="5"
              placeholder="e.g. 50kg Rice, 20kg Dal, 10L Ghee..."
              class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                     focus:outline-none focus:border-[#7a1c2e] resize-none"></textarea>
          </div>
          <!-- Total Material Cost -->
          <div>
            <label class="block text-sm font-semibold text-[#444] mb-1.5">Total Material Cost (₹)</label>
            <input v-model.number="procurementForm.total_material_cost" type="number" min="0"
              placeholder="e.g. 5000"
              class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                     focus:outline-none focus:border-[#7a1c2e]" />
          </div>
          <!-- Delivery Status -->
          <div>
            <label class="block text-sm font-semibold text-[#444] mb-2">Delivery Status</label>
            <div class="flex gap-4">
              <label class="flex items-center gap-2 cursor-pointer">
                <input type="radio" v-model="procurementForm.delivery_status" value="Pending"
                  class="accent-[#7a1c2e]" />
                <span class="text-sm text-[#555]">Pending</span>
              </label>
              <label class="flex items-center gap-2 cursor-pointer">
                <input type="radio" v-model="procurementForm.delivery_status" value="Delivered"
                  class="accent-[#2d5a27]" />
                <span class="text-sm text-[#555]">Delivered</span>
              </label>
            </div>
          </div>
          <!-- Error/Success -->
          <p v-if="procurementError" class="text-red-500 text-xs">{{ procurementError }}</p>
          <p v-if="procurementSuccess" class="text-green-600 text-xs">Procurement details saved successfully!</p>
          <!-- Buttons -->
          <div class="flex gap-3 pt-2">
            <button @click="saveProcurement" :disabled="procurementLoading"
              class="flex-1 py-2.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                     rounded-lg text-sm hover:shadow-md transition-all disabled:opacity-60">
              {{ procurementLoading ? 'Saving...' : 'Save' }}
            </button>
            <button @click="procurementOrder = null"
              class="px-4 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0]">
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
 </div>
<!-- ── ADMIN PAYMENT POPUP ── -->
<div v-if="adminPaymentOrder" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
  <div class="bg-white rounded-2xl shadow-2xl w-full max-w-sm p-6">
    <div class="flex items-center justify-between mb-5">
      <div>
        <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Log Payment</h3>
        <p class="text-xs text-[#999] mt-0.5">Order #{{ adminPaymentOrder.id }} · {{ adminPaymentOrder.customer }}</p>
      </div>
      <button @click="adminPaymentOrder = null" class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8]">
        <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>
    <div class="bg-[#f9f5f0] rounded-xl p-4 mb-4 space-y-2 text-sm">
      <div class="flex flex-col gap-0.5">
        <span class="text-[#777]">Function</span>
        <span class="font-medium">{{ adminPaymentOrder.functionType }}</span>
      </div>
      <div class="flex justify-between">
        <span class="text-[#777]">Total Amount</span>
        <span class="font-medium">₹{{ adminPaymentOrder.amount.toLocaleString('en-IN') }}</span>
      </div>
    </div>
    <div class="space-y-4">
      <div>
        <label class="block text-sm font-medium text-[#444] mb-1.5">Amount Paid (₹)</label>
        <input v-model.number="adminPaymentForm.amount_paid" type="number" min="0"
          class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm
                 focus:outline-none focus:border-[#7a1c2e]" />
      </div>
      <div>
        <label class="block text-sm font-medium text-[#444] mb-1.5">Payment Type</label>
        <select v-model="adminPaymentForm.payment_type"
          class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm
                 focus:outline-none focus:border-[#7a1c2e]">
          <option>Gateway Payment</option>
          <option>Cash</option>
          <option>UPI</option>
          <option>Bank Transfer</option>
        </select>
      </div>
      <p v-if="adminPaymentError" class="text-red-500 text-xs">{{ adminPaymentError }}</p>
      <p v-if="adminPaymentSuccess" class="text-green-600 text-xs">Payment logged successfully!</p>
      <div class="flex gap-3">
        <button @click="submitAdminPayment" :disabled="adminPaymentLoading"
          class="flex-1 py-2.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                 rounded-lg text-sm hover:shadow-md transition-all disabled:opacity-60">
          {{ adminPaymentLoading ? 'Saving...' : 'Log Payment' }}
        </button>
        <button @click="adminPaymentOrder = null"
          class="px-4 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0]">
          Cancel
        </button>
      </div>
    </div>
  </div>
</div>
</template>

<script setup> 
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useOrders } from '../composables/useOrders'
import { useAuth } from '../composables/useAuth'
import AnalyticsPanel from '../components/AnalyticsPanel.vue'
import InvoicePanel from '../components/InvoicePanel.vue'
import MenuPanel from '../components/MenuPanel.vue'
import SnacksCatalogPanel from '../components/SnacksCatalogPanel.vue' // file kept as-is; heading updated inside
import menuData from '../data/data.json'
const API_BASE = 'http://127.0.0.1:8000'

const router = useRouter()
const { orders, updateOrderStatus } = useOrders()
const { logout, authFetch } = useAuth()

const activeFilter   = ref('All')
const activeTab      = ref('orders')
const backendOrders  = ref([])
const retailOrders   = ref([])
const loading        = ref(false)
const backendLoaded  = ref(false)

const actionTabs = [
  { key: 'orders',          label: '📋 Orders'          },
  { key: 'analytics',       label: '📊 Analytics'       },
  { key: 'invoice',         label: '🧾 Invoice'         },
  { key: 'menu',            label: '🍽️ Menu'            },
  { key: 'snacks-catalog',  label: '🍬 Retail Catalog'  },
]

function normalizeRetailOrder(o) {
  const rawStatus = o.status || ''
  const status = rawStatus === 'Order Placed' ? 'pending'
    : rawStatus === 'Delivered'  ? 'completed'
    : rawStatus === 'Cancelled'  ? 'cancelled'
    : 'pending'
  return {
    id:           o.order_id,
    customer:     o.customer_name || '',
    phone:        o.phone_number  || '',
    type:         'Retail',
    functionType: 'Retail Order',
    items:        o.items_summary || '—',
    amount:       o.total_cost    || 0,
    amountPaid:   o.amount_paid   || 0,
    paymentMade:  o.payment_made  || false,
    date:         o.created_at?.split(' ')[0] || '',
    startDate:    o.delivery_date || '',
    endDate:      o.delivery_date || '',
    status,
    orderId:      null,
    days:         [],
    guests:       0,
  }
}

// ── Fetch all leads from backend ───────────────────────────
onMounted(async () => {
  loading.value = true
  try {
    const [cateringRes, retailRes] = await Promise.all([
      authFetch(`${API_BASE}/api/catering/admin/leads`),
      authFetch(`${API_BASE}/api/retail/admin/orders`),
    ])

    const retailData = await retailRes?.json()
    if (retailRes?.ok && Array.isArray(retailData)) {
      retailOrders.value = retailData.map(normalizeRetailOrder)
    }

    const res = cateringRes
    const data = await res.json()
    if (res.ok && data.data) {
  backendLoaded.value = true
  backendOrders.value = data.data
    .map(o => ({
        id:           o.id || o.lead_id,
        customer:     o.customer_name  || o.name || '',
        phone:        o.phone_number   || o.phone || '',
        type:         'Catering',
        functionType: o.function_name  || o.function_type || '',
        items:        o.items          || o.function_name || '',
        amount:      o.total_estimate || o.total_amount || o.total_bill_amount || 0,
amountPaid:  o.amount_paid || 0,
paymentMade: o.payment_made || false,
        date:         o.created_at?.split('T')[0] || o.start_date || '',
        startDate:    o.start_date     || o.dates_of_function?.[0] || '',
        endDate:      o.end_date       || o.dates_of_function?.at(-1) || '',
        status: (() => {
  const s = o.status?.toLowerCase() || ''
  if (s === 'new lead' || s === 'new_lead') return 'pending'
if (s === 'estimation submitted') return o.payment_made ? 'confirmed' : 'draft'
if (s === 'confirmed') return 'confirmed'
  if (s === 'completed') return 'completed'
  if (s === 'cancelled') return 'cancelled'
  if (s === 'draft') return 'draft'
  return 'pending'
})(),
        orderId:   o.order_id || null,
stalls:    o.menu_data?.stalls   || [],
services:  o.menu_data?.services || [],
seer:      o.menu_data?.seer     || '',
days: (() => {
  if (o.menu_data?.days?.length > 0) return o.menu_data.days
  const localOrder = orders.value.find(lo =>
    (lo.phone?.replace(/\s+/g, '') === (o.phone || o.phone_number)?.replace(/\s+/g, '')) &&
    lo.functionType === (o.function_type || o.function_name) &&
    lo.startDate === o.start_date
  )
  return localOrder?.days || []
})(),
        guests:       o.guests || 0,
     }))
    console.log('Raw backend orders:', JSON.stringify(data.data.map(o => ({ id: o.id, payment_made: o.payment_made, amount_paid: o.amount_paid, status: o.status }))))
    }
  } catch (e) {
    console.warn('Backend unavailable, using localStorage orders')
  } finally {
    loading.value = false
  }

  // Refetch when admin returns from editing
  window.addEventListener('focus', async () => {
    try {
      const res = await authFetch(`${API_BASE}/api/catering/admin/leads`)
      const data = await res.json()
      if (res.ok && data.data) {
        backendLoaded.value = true
        backendOrders.value = data.data
          .filter(o => (o.total_estimate || o.total_amount || o.total_bill_amount || 0) > 0)
          .map(o => ({
            id:           o.id || o.lead_id,
            customer:     o.customer_name  || o.name || '',
            phone:        o.phone_number   || o.phone || '',
            type:         'Catering',
            functionType: o.function_name  || o.function_type || '',
            items:        o.items          || o.function_name || '',
            amount:       o.total_estimate || o.total_amount || o.total_bill_amount || 0,
            amountPaid:   o.amount_paid || 0,
            paymentMade:  o.payment_made || false,
            date:         o.created_at?.split('T')[0] || o.start_date || '',
            startDate:    o.start_date     || o.dates_of_function?.[0] || '',
            endDate:      o.end_date       || o.dates_of_function?.at(-1) || '',
            status: (() => {
              const s = o.status?.toLowerCase() || ''
              if (s === 'new lead' || s === 'new_lead') return 'pending'
              if (s === 'estimation submitted') return o.payment_made ? 'confirmed' : 'draft'
              if (s === 'confirmed') return 'confirmed'
              if (s === 'completed') return 'completed'
              if (s === 'cancelled') return 'cancelled'
              if (s === 'draft') return 'draft'
              return 'pending'
            })(),
            orderId:   o.order_id || null,
stalls:    o.menu_data?.stalls   || [],
services:  o.menu_data?.services || [],
seer:      o.menu_data?.seer     || '',
            days: (() => {
              if (o.menu_data?.days?.length > 0) return o.menu_data.days
              return o.days || []
            })(),
            guests: o.guests || 0,
          }))
      }
    } catch (e) { console.warn('Refetch failed', e) }
  })
})



// ── Use backend orders if available, else localStorage ─────
const allOrders = computed(() =>
  backendLoaded.value
    ? [...backendOrders.value, ...retailOrders.value]
    : orders.value
)

// ── Stats ──────────────────────────────────────────────────
const completedRevenue = computed(() =>
  allOrders.value.filter(o => o.status === 'completed').reduce((sum, o) => sum + (o.amount || 0), 0)
)
const pendingCount    = computed(() => allOrders.value.filter(o => o.status === 'pending').length)
const uniqueCustomers = computed(() => new Set(allOrders.value.map(o => o.phone)).size)

// ── Filtered table ─────────────────────────────────────────
const filteredRequests = computed(() => {
  if (activeFilter.value === 'All')      return allOrders.value
  if (activeFilter.value === 'Catering') return allOrders.value.filter(o => o.type === 'Catering')
  return allOrders.value.filter(o => o.type === 'Retail')
})
async function handleStatusUpdate(leadId, newStatus) {
  const statusMap = {
    'pending':   'New Lead',
    'confirmed': 'Confirmed',
    'completed': 'Completed',
    'cancelled': 'Cancelled',
    'draft':     'New Lead',
  }
  const backendStatus = statusMap[newStatus] || 'New Lead'

  // Update localStorage
  updateOrderStatus(leadId, newStatus)

  // Update local backendOrders immediately so UI reflects change
  const order = backendOrders.value.find(o => o.id === leadId)
  if (order) order.status = newStatus

  // Update backend if it's a numeric ID (backend order)
  if (!String(leadId).startsWith('SR')) {
    try {
      await authFetch(`${API_BASE}/api/catering/leads/${leadId}/status`, {
        method: 'PUT',
        body: JSON.stringify({ status: backendStatus })
      })
    } catch (e) { console.warn('Status update API unavailable', e) }
  }
}
async function deleteOrder(order) {
  if (!confirm(`Are you sure you want to delete order #${order.id}? This cannot be undone.`)) return
  
  if (!String(order.id).startsWith('SR')) {
    try {
   const deleteEndpoint = order.orderId 
  ? `${API_BASE}/api/catering/orders/${order.orderId}`
  : `${API_BASE}/api/catering/my-orders/${order.id}`

const deleteRes = await authFetch(deleteEndpoint, { method: 'DELETE' })  
console.log('Delete status:', deleteRes?.status)
const deleteData = await deleteRes?.json()
console.log('Delete response:', deleteData)
      // Refetch orders from backend to get updated list
      const res = await authFetch(`${API_BASE}/api/catering/admin/leads`)
      const data = await res.json()
      if (res.ok && data.data) {
        backendOrders.value = data.data
          .map(o => ({
            id:           o.id || o.lead_id,
            customer:     o.customer_name  || o.name || '',
            phone:        o.phone_number   || o.phone || '',
            type:         'Catering',
            functionType: o.function_name  || o.function_type || '',
            items:        o.items          || o.function_name || '',
            amount:      o.total_estimate || o.total_amount || o.total_bill_amount || 0,
amountPaid:  o.amount_paid || 0,
paymentMade: o.payment_made || false,
            date:         o.created_at?.split('T')[0] || o.start_date || '',
            startDate:    o.start_date     || o.dates_of_function?.[0] || '',
            endDate:      o.end_date       || o.dates_of_function?.at(-1) || '',
            status: (() => {
              const s = o.status?.toLowerCase() || ''
              if (s === 'new lead' || s === 'new_lead') return 'pending'
if (s === 'estimation submitted') return o.payment_made ? 'confirmed' : 'draft'
if (s === 'confirmed') return 'confirmed'
              if (s === 'completed') return 'completed'
              if (s === 'cancelled') return 'cancelled'
              if (s === 'draft') return 'draft'
              return 'pending'
            })(),
            orderId:     o.order_id || null,
            days: (() => {
              if (o.menu_data?.days?.length > 0) return o.menu_data.days
              return o.days || []
            })(),
            guests:      o.guests || 0,
          }))
      }
    } catch (e) { console.warn('Delete API unavailable', e) }
  } else {
    // localStorage order — just remove locally
    backendOrders.value = backendOrders.value.filter(o => o.id !== order.id)
  }
}
const handleLogout = () => { logout(); router.push('/login') }



const viewingOrder = ref(null)
// ── Procurement ────────────────────────────────────────────
const procurementOrder   = ref(null)
const procurementLoading = ref(false)
const procurementError   = ref('')
const procurementSuccess = ref(false)
const procurementForm    = ref({
  shopping_list_text:  '',
  total_material_cost: 0,
  delivery_status:     'Pending'
})

async function openProcurement(order) {
  console.log('openProcurement called, orderId:', order.orderId)
  procurementOrder.value   = order
  procurementError.value   = ''
  procurementSuccess.value = false
  procurementForm.value    = { shopping_list_text: '', total_material_cost: 0, delivery_status: 'Pending' }

  if (order.orderId) {
    try {
      const res = await authFetch(`${API_BASE}/api/catering/orders/${order.orderId}/procurement`)
      console.log('Procurement fetch status:', res?.status)
      const data = await res.json()
      console.log('Procurement raw response:', JSON.stringify(data))
      if (res && res.ok && data) {
        procurementForm.value = {
          shopping_list_text:  data.shopping_list_text  || '',
          total_material_cost: data.total_material_cost || 0,
          delivery_status:     data.delivery_status     || 'Pending'
        }
      }
    } catch (e) { console.warn('Could not fetch procurement data', e) }
  }
}

async function saveProcurement() {
  if (!procurementForm.value.shopping_list_text.trim()) {
    procurementError.value = 'Please enter a shopping list.'
    return
  }
  procurementLoading.value = true
  procurementError.value   = ''
  procurementSuccess.value = false
  try {
    // Try PUT first (update), then POST (create)
    let res = await authFetch(`${API_BASE}/api/catering/orders/${procurementOrder.value.orderId}/procurement`, {
      method: 'PUT',
      body: JSON.stringify(procurementForm.value)
    })
    if (!res || !res.ok) {
      res = await authFetch(`${API_BASE}/api/catering/orders/${procurementOrder.value.orderId}/procurement`, {
        method: 'POST',
        body: JSON.stringify(procurementForm.value)
      })
    }
    if (res && res.ok) {
      procurementSuccess.value = true
      setTimeout(() => { procurementSuccess.value = false }, 3000)
    } else {
      procurementError.value = 'Failed to save. Please try again.'
    }
  } catch (e) {
    procurementError.value = 'Could not connect to server.'
  } finally {
    procurementLoading.value = false
  }
}
// Build flat id→name lookup
const allMenuItems = (() => {
  const map = {}
  const meals = ['Breakfast', 'Lunch', 'Tiffin', 'Dinner']
  meals.forEach(meal => {
    const mealData = menuData.menuData?.[meal]
    if (!mealData) return
    Object.values(mealData).forEach(items => {
      if (Array.isArray(items)) items.forEach(item => { map[item.id] = item.name })
    })
  })
  return map
})()

// ── Admin Payment ───────────────────────────────────────────
const adminPaymentOrder   = ref(null)
const adminPaymentLoading = ref(false)
const adminPaymentError   = ref('')
const adminPaymentSuccess = ref(false)
const adminPaymentForm    = ref({ amount_paid: 0, payment_type: 'Cash' })

function openAdminPayment(order) {
  adminPaymentOrder.value   = order
  adminPaymentForm.value    = { amount_paid: Math.round(order.amount * 0.2), payment_type: 'Cash' }
  adminPaymentError.value   = ''
  adminPaymentSuccess.value = false
}

async function submitAdminPayment() {
  adminPaymentLoading.value = true
  adminPaymentError.value   = ''
  try {
    const o = adminPaymentOrder.value
    const endpoint = o.type === 'Retail'
      ? `${API_BASE}/api/retail/admin/orders/${o.id}/pay`
      : `${API_BASE}/api/catering/admin/leads/${o.id}/payment`

    const res = await authFetch(endpoint, {
      method: 'POST',
      body: JSON.stringify(adminPaymentForm.value)
    })
    if (res && res.ok) {
      adminPaymentSuccess.value = true
      // Update local state so UI reflects change immediately
      const target = (o.type === 'Retail' ? retailOrders : backendOrders).value.find(r => r.id === o.id)
      if (target) {
        target.paymentMade = true
        target.amountPaid  = adminPaymentForm.value.amount_paid
      }
      setTimeout(() => { adminPaymentOrder.value = null }, 2000)
    } else {
      const data = await res?.json()
      adminPaymentError.value = data?.detail || 'Failed to log payment.'
    }
  } catch (e) {
    adminPaymentError.value = 'Could not connect to server.'
  } finally {
    adminPaymentLoading.value = false
  }
}

function viewOrder(order) { viewingOrder.value = order }

function hasAnyItems(day) {
  return ['Breakfast', 'Lunch', 'Tiffin', 'Dinner'].some(m => day.selectedItems?.[m]?.length > 0)
}
</script>