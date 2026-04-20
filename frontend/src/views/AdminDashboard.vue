<template>
  <div class="min-h-screen bg-[#f5f0e8]">
    <div class="max-w-screen-2xl mx-auto px-6 py-8">

      <AnalyticsPanel v-if="activeTab === 'analytics'" :orders="allOrders" @back="activeTab = 'orders'" />
      <InvoicePanel v-else-if="activeTab === 'invoice'" :orders="allOrdersForInvoice" :initial-order-id="invoicePreselect" @back="activeTab = 'orders'; invoicePreselect = ''" />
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
              <div class="w-12 h-12 rounded-xl bg-[#7a1c2e] flex items-center justify-center shrink-0">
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
              <div class="w-12 h-12 rounded-xl bg-[#2d5a27] flex items-center justify-center shrink-0">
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
              <div class="w-12 h-12 rounded-xl bg-[#c47a1e] flex items-center justify-center shrink-0">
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
              <div class="w-12 h-12 rounded-xl bg-[#3a5a8a] flex items-center justify-center shrink-0">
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
          <button v-for="tab in actionTabs" :key="tab.key"
            @click="tab.key === 'production' ? $router.push('/admin/retail/production') : activeTab = tab.key"
            :class="activeTab === tab.key ? 'bg-[#7a1c2e] text-white' : 'bg-white text-[#555] border border-[#ddd] hover:border-[#bbb]'"
            class="px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200">
            {{ tab.label }}
          </button>
        </div>

        <!-- Archive Table -->
        <div v-if="activeTab === 'archive'" class="bg-white rounded-xl border border-[#e8ddd0] shadow-sm overflow-hidden">
          <div class="px-6 py-4 border-b border-[#f0e8de] flex items-center justify-between">
            <div>
              <h2 class="text-lg font-semibold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Archived Catering Orders</h2>
              <p class="text-xs text-[#999] mt-0.5">Read-only view of orders removed from the active dashboard</p>
            </div>
            <button @click="fetchArchivedOrders"
              class="flex items-center gap-1.5 px-3 py-1.5 text-xs text-[#555] border border-[#ddd] rounded-lg hover:bg-[#f5f0e8]">
              <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              Refresh
            </button>
          </div>
          <div class="overflow-x-auto">
            <table class="w-full text-sm">
              <thead>
                <tr class="bg-[#faf6f0] border-b border-[#f0e8de]">
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">ID</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Event Date</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Customer</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Function</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Amount</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Paid</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Actions</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-[#f5ede4]">
                <tr v-for="req in archivedOrders" :key="req.id" class="hover:bg-[#fdf9f5] transition-colors opacity-80">
                  <td class="px-4 py-4 font-medium text-[#555]">{{ req.id }}</td>
                  <td class="px-4 py-4 text-[#777]">
                    {{ req.startDate }}
                    <span v-if="req.endDate && req.endDate !== req.startDate"> → {{ req.endDate }}</span>
                  </td>
                  <td class="px-4 py-4">
                    <p class="font-medium text-[#555]">{{ req.customer }}</p>
                    <p class="text-xs text-[#999] mt-0.5">{{ req.phone }}</p>
                  </td>
                  <td class="px-4 py-4 text-[#666] text-xs">{{ req.functionType }}</td>
                  <td class="px-4 py-4 font-semibold text-[#555]">₹{{ req.amount.toLocaleString('en-IN') }}</td>
                  <td class="px-4 py-4">
                    <span :class="{
                      'bg-emerald-100 text-emerald-700': req.paymentStatus === 'paid',
                      'bg-blue-100 text-blue-700':      req.paymentStatus === 'partial',
                      'bg-gray-100 text-gray-500':      req.paymentStatus === 'unpaid',
                    }" class="px-2.5 py-1 rounded-full text-xs font-semibold">
                      {{ req.paymentStatus === 'paid' ? 'Paid' : req.paymentStatus === 'partial' ? 'Partial' : 'Unpaid' }}
                    </span>
                  </td>
                  <td class="px-4 py-4">
                    <div class="flex items-center gap-1.5">
                      <button @click="viewOrder(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#555]
                               border border-[#ddd] rounded-lg hover:bg-[#f5f0e8] transition-colors">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                        </svg>
                        View
                      </button>
                      <button v-if="req.orderId" @click="openArchiveInvoice(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#7a1c2e]
                               border border-[#e8c8ce] bg-[#fdf5f6] rounded-lg hover:bg-[#f9e8eb] transition-colors">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                        </svg>
                        Invoice
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
            <div v-if="archivedOrders.length === 0" class="text-center py-12 text-[#aaa] text-sm">No archived catering orders.</div>
          </div>

          <!-- Archived Retail Orders -->
          <div class="border-t border-[#f0e8de]">
            <div class="px-6 py-3 bg-[#faf6f0]">
              <h3 class="text-sm font-semibold text-[#555]">🍬 Archived Retail Orders ({{ archivedRetailOrders.length }})</h3>
            </div>
            <div class="overflow-x-auto">
              <table class="w-full text-sm">
                <thead>
                  <tr class="bg-[#faf6f0] border-b border-[#f0e8de]">
                    <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">ID</th>
                    <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Ordered</th>
                    <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Delivery</th>
                    <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Customer</th>
                    <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Items</th>
                    <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Amount</th>
                    <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Payment</th>
                    <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Actions</th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-[#f5ede4]">
                  <tr v-for="req in archivedRetailOrders" :key="req.id" class="hover:bg-[#fdf9f5] transition-colors opacity-80">
                    <td class="px-4 py-3 font-medium text-[#555]">{{ req.id }}</td>
                    <td class="px-4 py-3 text-[#777] text-xs">{{ req.date }}</td>
                    <td class="px-4 py-3 text-xs text-[#555]">{{ req.startDate || '—' }}</td>
                    <td class="px-4 py-3">
                      <p class="font-medium text-[#555]">{{ req.customer }}</p>
                      <p class="text-xs text-[#999]">{{ req.phone }}</p>
                    </td>
                    <td class="px-4 py-3 text-xs text-[#777] max-w-50 truncate" :title="req.items">{{ req.items }}</td>
                    <td class="px-4 py-3 font-semibold text-[#555]">₹{{ req.amount.toLocaleString('en-IN') }}</td>
                    <td class="px-4 py-3">
                      <span :class="{
                        'bg-emerald-100 text-emerald-700': req.paymentStatus === 'paid',
                        'bg-blue-100 text-blue-700':      req.paymentStatus === 'partial',
                        'bg-gray-100 text-gray-500':      req.paymentStatus === 'unpaid',
                      }" class="px-2.5 py-1 rounded-full text-xs font-semibold">
                        {{ req.paymentStatus === 'paid' ? 'Paid' : req.paymentStatus === 'partial' ? 'Partial' : 'Unpaid' }}
                      </span>
                    </td>
                    <td class="px-4 py-3">
                      <button @click="openArchiveInvoice(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#7a1c2e]
                               border border-[#e8c8ce] bg-[#fdf5f6] rounded-lg hover:bg-[#f9e8eb] transition-colors">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                        </svg>
                        Invoice
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <div v-if="archivedRetailOrders.length === 0" class="text-center py-8 text-[#aaa] text-sm">No archived retail orders.</div>
            </div>
          </div>
        </div>

        <!-- Orders Table -->
        <div v-if="activeTab === 'orders'" class="bg-white rounded-xl border border-[#e8ddd0] shadow-sm overflow-hidden">
          <!-- Header -->
          <div class="px-6 py-4 border-b border-[#f0e8de]">
            <div class="flex items-center justify-between mb-3">
              <h2 class="text-lg font-semibold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Service Requests</h2>
            </div>
            <!-- Sub-tabs + walk-in buttons -->
            <div class="flex gap-2 flex-wrap">
              <button @click="orderSubTab = 'catering'"
                :class="orderSubTab === 'catering' ? 'bg-[#7a1c2e] text-white' : 'bg-[#f5f0e8] text-[#7a1c2e] hover:bg-[#ede5db]'"
                class="px-4 py-1.5 rounded-lg text-sm font-medium transition-all">
                🍽️ Catering ({{ backendOrders.length }})
              </button>
              <button @click="orderSubTab = 'retail'"
                :class="orderSubTab === 'retail' ? 'bg-[#7a1c2e] text-white' : 'bg-[#f5f0e8] text-[#7a1c2e] hover:bg-[#ede5db]'"
                class="px-4 py-1.5 rounded-lg text-sm font-medium transition-all">
                🍬 Retail ({{ retailOrders.length }})
              </button>
              <!-- Catering walk-in -->
              <RouterLink v-if="orderSubTab === 'catering'" to="/estimate?walkin=true"
                class="ml-auto flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold text-white
                       bg-[#7a1c2e] rounded-lg hover:bg-[#8f2035] transition-colors">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
                </svg>
                New Catering Walk-in
              </RouterLink>
              <!-- Retail walk-in -->
              <button v-if="orderSubTab === 'retail'" @click="openWalkIn"
                class="ml-auto flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold text-white
                       bg-[#2d5a27] rounded-lg hover:bg-[#3a7034] transition-colors">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
                </svg>
                New Retail Walk-in
              </button>
            </div>
          </div>

          <!-- ── CATERING TAB ── -->
          <div v-if="orderSubTab === 'catering'" class="overflow-x-auto">
            <table class="w-full text-sm">
              <thead>
                <tr class="bg-[#faf6f0] border-b border-[#f0e8de]">
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">ID</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Event Date</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Customer</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Function</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Amount</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Status</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Actions</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-[#f5ede4]">
                <tr v-for="req in backendOrders" :key="req.id" class="hover:bg-[#fdf9f5] transition-colors">
                  <td class="px-4 py-4 font-medium text-[#333]">{{ req.id }}</td>
                  <td class="px-4 py-4 text-[#777]">
                    {{ req.startDate }}
                    <span v-if="req.endDate && req.endDate !== req.startDate"> → {{ req.endDate }}</span>
                  </td>
                  <td class="px-4 py-4">
                    <p class="font-medium text-[#333]">{{ req.customer }}</p>
                    <p class="text-xs text-[#999] mt-0.5">{{ req.phone }}</p>
                  </td>
                  <td class="px-4 py-4 text-[#555] text-xs">{{ req.functionType }}</td>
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
                    <div class="flex items-center gap-2 flex-wrap">
                      <!-- View -->
                      <button @click="viewOrder(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#555]
                               border border-[#ddd] rounded-lg hover:bg-[#f5f0e8] transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                        </svg>
                        View
                      </button>
                      <!-- Status dropdown -->
                      <select :value="req.status" @change="handleStatusUpdate(req.id, $event.target.value)"
                        class="text-xs px-2 py-1.5 rounded-lg border border-[#ddd] bg-white text-[#555]
                               focus:outline-none focus:border-[#7a1c2e] cursor-pointer">
                        <option value="draft">Draft</option>
                        <option value="pending">Pending</option>
                        <option value="confirmed">Confirmed</option>
                        <option value="completed">Completed</option>
                        <option value="cancelled">Cancelled</option>
                      </select>
                      <!-- Create Order -->
                      <RouterLink v-if="!req.orderId" :to="`/estimate?edit=${req.id}`"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#2d5a27]
                               border border-[#2d5a27]/30 rounded-lg hover:bg-[#2d5a27]/5 transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
                        </svg>
                        Create Order
                      </RouterLink>
                      <!-- Edit -->
                      <RouterLink v-if="req.orderId" :to="`/estimate?edit=${req.id}`"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#7a1c2e]
                               border border-[#7a1c2e]/30 rounded-lg hover:bg-[#7a1c2e]/5 transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                        </svg>
                        Edit
                      </RouterLink>
                      <!-- Procurement -->
                      <button v-if="req.orderId && (req.status === 'confirmed' || req.status === 'completed')"
                        @click="openProcurement(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#2d5a27]
                               border border-[#2d5a27]/30 rounded-lg hover:bg-[#2d5a27]/5 transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01" />
                        </svg>
                        Procurement
                      </button>
                      <!-- Payment -->
                      <button v-if="req.orderId && (req.status === 'pending' || req.status === 'confirmed' || req.status === 'completed')"
                        @click="openAdminPayment(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#3a5a8a]
                               border border-[#3a5a8a]/30 rounded-lg hover:bg-[#3a5a8a]/5 transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z" />
                        </svg>
                        Payment
                      </button>
                      <!-- Archive -->
                      <button v-if="req.orderId" @click="archiveOrder(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#888]
                               border border-[#ddd] rounded-lg hover:bg-[#f5f0e8] transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M5 8h14M5 8a2 2 0 110-4h14a2 2 0 110 4M5 8l1 12a2 2 0 002 2h8a2 2 0 002-2L19 8m-9 4v4m4-4v4" />
                        </svg>
                        Archive
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
            <div v-if="backendOrders.length === 0" class="text-center py-12 text-[#aaa] text-sm">No catering orders found.</div>
          </div>

          <!-- ── RETAIL TAB ── -->
          <div v-if="orderSubTab === 'retail'" class="overflow-x-auto">
            <table class="w-full text-sm">
              <thead>
                <tr class="bg-[#faf6f0] border-b border-[#f0e8de]">
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">ID</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Ordered</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Delivery</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Customer</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Items</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Amount</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Payment</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Status</th>
                  <th class="text-left px-4 py-3 text-xs font-semibold text-[#888] uppercase tracking-wider">Actions</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-[#f5ede4]">
                <tr v-for="req in sortedRetailOrders" :key="req.id" class="hover:bg-[#fdf9f5] transition-colors">
                  <td class="px-4 py-4 font-medium text-[#333]">{{ req.id }}</td>
                  <td class="px-4 py-4 text-[#777] text-xs">{{ req.date }}</td>
                  <td class="px-4 py-4 text-xs font-medium" :class="isDeliveryUrgent(req.startDate) ? 'text-red-600' : 'text-[#555]'">
                    {{ req.startDate || '—' }}
                  </td>
                  <td class="px-4 py-4">
                    <p class="font-medium text-[#333]">{{ req.customer }}</p>
                    <p class="text-xs text-[#999] mt-0.5">{{ req.phone }}</p>
                  </td>
                  <td class="px-4 py-4 text-xs text-[#777] max-w-[180px] truncate" :title="req.items">
                    {{ req.items || '—' }}
                  </td>
                  <td class="px-4 py-4 font-semibold text-[#333]">₹{{ req.amount.toLocaleString('en-IN') }}</td>
                  <td class="px-4 py-4">
                    <span :class="{
                      'bg-emerald-100 text-emerald-700': req.paymentStatus === 'paid',
                      'bg-blue-100 text-blue-700':      req.paymentStatus === 'partial',
                      'bg-amber-100 text-amber-700':    req.paymentStatus === 'unpaid',
                    }" class="px-2.5 py-1 rounded-full text-xs font-semibold">
                      {{ req.paymentStatus === 'paid' ? 'Prepaid' : req.paymentStatus === 'partial' ? 'Partial' : 'COD' }}
                    </span>
                  </td>
                  <td class="px-4 py-4">
                    <span :class="[
                      'px-2.5 py-1 rounded-full text-xs font-semibold',
                      (req.retailStatus === 'Order Placed' || req.retailStatus === 'New Order') ? 'bg-amber-100 text-amber-700' :
                      req.retailStatus === 'Confirmed'         ? 'bg-blue-100 text-blue-700' :
                      (req.retailStatus === 'Processing' || req.retailStatus === 'In Preparation') ? 'bg-purple-100 text-purple-700' :
                      req.retailStatus === 'Sent for Delivery' ? 'bg-indigo-100 text-indigo-700' :
                      (req.retailStatus === 'Delivered' || req.retailStatus === 'Completed') ? 'bg-emerald-100 text-emerald-700' :
                      req.retailStatus === 'Cancelled'         ? 'bg-red-100 text-red-700' :
                      'bg-gray-100 text-gray-600'
                    ]">
                      {{ req.retailStatus === 'Order Placed' ? 'New Order' : req.retailStatus }}
                    </span>
                  </td>
                  <td class="px-4 py-4">
                    <div class="flex items-center gap-2 flex-wrap">
                      <!-- Status dropdown -->
                      <select :value="req.retailStatus === 'Order Placed' ? 'New Order' : req.retailStatus"
                        @change="handleRetailStatusUpdate(req.id, $event.target.value)"
                        class="text-xs px-2 py-1.5 rounded-lg border border-[#ddd] bg-white text-[#555]
                               focus:outline-none focus:border-[#7a1c2e] cursor-pointer">
                        <option>New Order</option>
                        <option>Confirmed</option>
                        <option>Processing</option>
                        <option>Sent for Delivery</option>
                        <option>Delivered</option>
                        <option>Cancelled</option>
                      </select>
                      <!-- Payment button — unpaid or partial orders -->
                      <button v-if="req.paymentStatus !== 'paid' && req.retailStatus !== 'Cancelled'"
                        @click="openAdminPayment(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#3a5a8a]
                               border border-[#3a5a8a]/30 rounded-lg hover:bg-[#3a5a8a]/5 transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z" />
                        </svg>
                        Collect Payment
                      </button>
                      <!-- View button -->
                      <button @click="viewRetailOrder(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#555]
                               border border-[#ddd] rounded-lg hover:bg-[#f5f0e8] transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                        </svg>
                        View
                      </button>
                      <!-- Archive button -->
                      <button @click="archiveRetailOrder(req)"
                        class="flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-[#888]
                               border border-[#ddd] rounded-lg hover:bg-[#f5f0e8] transition-colors whitespace-nowrap">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="M5 8h14M5 8a2 2 0 110-4h14a2 2 0 110 4M5 8l1 12a2 2 0 002 2h8a2 2 0 002-2L19 8m-9 4v4m4-4v4" />
                        </svg>
                        Archive
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
            <div v-if="retailOrders.length === 0" class="text-center py-12 text-[#aaa] text-sm">No retail orders found.</div>

          </div>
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
<!-- ── RETAIL ORDER DETAIL POPUP ── -->
<div v-if="viewingRetailOrder" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
  <div class="bg-white rounded-2xl shadow-2xl w-full max-w-lg max-h-[85vh] flex flex-col">
    <div class="flex items-center justify-between px-6 py-4 border-b border-[#f0e8de] shrink-0">
      <div>
        <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
          Retail Order #{{ viewingRetailOrder.id }}
        </h3>
        <p class="text-xs text-[#999] mt-0.5">{{ viewingRetailOrder.customer }} · {{ viewingRetailOrder.phone }}</p>
      </div>
      <button @click="viewingRetailOrder = null" class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8]">
        <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>
    <div class="overflow-y-auto flex-1 p-6 space-y-4">
      <div v-if="retailDetailLoading" class="text-center py-8 text-[#aaa] text-sm">Loading order details…</div>
      <template v-else-if="retailDetail">
        <!-- Meta -->
        <div class="grid grid-cols-2 gap-3 text-sm">
          <div class="bg-[#f9f5f0] rounded-xl p-3">
            <p class="text-xs text-[#888] mb-0.5">Delivery Date</p>
            <p class="font-semibold text-[#333]">{{ retailDetail.delivery_date || '—' }}</p>
          </div>
          <div class="bg-[#f9f5f0] rounded-xl p-3">
            <p class="text-xs text-[#888] mb-0.5">Status</p>
            <p class="font-semibold text-[#333]">{{ viewingRetailOrder.retailStatus }}</p>
          </div>
          <div class="bg-[#f9f5f0] rounded-xl p-3 col-span-2">
            <p class="text-xs text-[#888] mb-0.5">Delivery Address</p>
            <p class="font-medium text-[#333]">{{ retailDetail.delivery_address || '—' }}</p>
          </div>
        </div>
        <!-- Items -->
        <div class="bg-white rounded-xl border border-[#e8ddd0] overflow-hidden">
          <div class="px-4 py-3 bg-[#faf6f0] border-b border-[#f0e8de]">
            <p class="text-sm font-semibold text-[#333]">Items Ordered</p>
          </div>
          <table class="w-full text-sm">
            <thead>
              <tr class="bg-[#faf6f0] border-b border-[#f0e8de]">
                <th class="text-left px-4 py-2 text-xs text-[#888] font-semibold uppercase">Item</th>
                <th class="text-left px-4 py-2 text-xs text-[#888] font-semibold uppercase">SKU</th>
                <th class="text-right px-4 py-2 text-xs text-[#888] font-semibold uppercase">Qty</th>
                <th class="text-right px-4 py-2 text-xs text-[#888] font-semibold uppercase">Price</th>
                <th class="text-right px-4 py-2 text-xs text-[#888] font-semibold uppercase">Total</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#f5ede4]">
              <tr v-for="item in retailDetail.items" :key="item.sku_code" class="hover:bg-[#fdf9f5]">
                <td class="px-4 py-2.5 font-medium text-[#333]">{{ item.item_name }}</td>
                <td class="px-4 py-2.5 text-xs text-[#888] font-mono">{{ item.sku_code }}</td>
                <td class="px-4 py-2.5 text-right text-[#555]">{{ item.quantity }} × {{ item.unit_measure }}</td>
                <td class="px-4 py-2.5 text-right text-[#555]">₹{{ item.unit_price?.toLocaleString('en-IN') }}</td>
                <td class="px-4 py-2.5 text-right font-semibold text-[#333]">₹{{ item.line_total?.toLocaleString('en-IN') }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <!-- Totals -->
        <div class="flex flex-col items-end gap-1 text-sm pr-1">
          <div class="flex justify-between w-48">
            <span class="text-[#777]">Total</span>
            <span class="font-bold text-[#1a1a1a]">₹{{ retailDetail.total_cost?.toLocaleString('en-IN') }}</span>
          </div>
          <div class="flex justify-between w-48">
            <span class="text-[#777]">Paid</span>
            <span class="font-semibold" :class="retailDetail.amount_paid > 0 ? 'text-emerald-600' : 'text-[#aaa]'">
              ₹{{ (retailDetail.amount_paid || 0).toLocaleString('en-IN') }}
            </span>
          </div>
          <div class="flex justify-between w-48 border-t border-[#e8ddd0] pt-1">
            <span class="font-medium text-[#555]">Balance</span>
            <span class="font-bold text-[#7a1c2e]">
              ₹{{ Math.max(0, (retailDetail.total_cost || 0) - (retailDetail.amount_paid || 0)).toLocaleString('en-IN') }}
            </span>
          </div>
        </div>
      </template>
    </div>
  </div>
</div>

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
    <div class="bg-[#f9f5f0] rounded-xl p-4 mb-4 text-sm space-y-2">
      <div class="flex flex-col gap-0.5 pb-2 border-b border-[#ede6dc]">
        <span class="text-[#777] text-xs uppercase tracking-wide">{{ adminPaymentOrder.type === 'Retail' ? 'Order' : 'Function' }}</span>
        <span class="font-medium text-[#333]">{{ adminPaymentOrder.functionType }}</span>
      </div>
      <div class="flex justify-between pt-1">
        <span class="text-[#777]">Total Amount</span>
        <span class="font-semibold text-[#333]">₹{{ adminPaymentOrder.amount.toLocaleString('en-IN') }}</span>
      </div>
      <div class="flex justify-between">
        <span class="text-[#777]">Advance Paid</span>
        <span class="font-semibold" :class="adminPaymentOrder.amountPaid > 0 ? 'text-emerald-600' : 'text-[#aaa]'">
          ₹{{ (adminPaymentOrder.amountPaid || 0).toLocaleString('en-IN') }}
        </span>
      </div>
      <div class="flex justify-between pt-1 border-t border-[#ede6dc]">
        <span class="font-medium text-[#555]">Balance Due</span>
        <span class="font-bold text-[#7a1c2e]">
          ₹{{ Math.max(0, adminPaymentOrder.amount - (adminPaymentOrder.amountPaid || 0)).toLocaleString('en-IN') }}
        </span>
      </div>
    </div>
    <div class="space-y-4">
      <div>
        <label class="block text-sm font-medium text-[#444] mb-1.5">Amount to Record Now (₹)</label>
        <input v-model.number="adminPaymentForm.amount_paid" type="number" min="0"
          placeholder="Enter amount received"
          class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm
                 focus:outline-none focus:border-[#7a1c2e] placeholder:text-[#bbb]" />
        <p class="text-xs text-[#aaa] mt-1">This amount will be added to the payment record.</p>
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
          class="flex-1 py-2.5 bg-linear-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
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

<!-- ── RETAIL WALK-IN MODAL ── -->
<div v-if="walkInOpen" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4 py-6">
  <div class="bg-white rounded-2xl shadow-2xl w-full max-w-2xl max-h-[90vh] flex flex-col">
    <!-- Header -->
    <div class="flex items-center justify-between px-6 py-4 border-b border-[#f0e8de] shrink-0">
      <div>
        <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">New Retail Walk-in Order</h3>
        <p class="text-xs text-[#999] mt-0.5">Create a retail order on behalf of a walk-in customer</p>
      </div>
      <button @click="walkInOpen = false" class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-[#f5f0e8]">
        <svg class="w-5 h-5 text-[#777]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>

    <!-- Scrollable body -->
    <div class="overflow-y-auto flex-1 p-6 space-y-5">

      <!-- Customer details -->
      <div>
        <label class="block text-sm font-semibold text-[#444] mb-1.5">Phone Number *</label>
        <div class="flex gap-2">
          <input v-model="walkInForm.phone_number" type="text" placeholder="e.g. 9876543210"
            class="flex-1 px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
          <button @click="lookupWalkInCustomer" :disabled="walkInLookupLoading"
            class="px-3 py-2 rounded-lg border border-[#7a1c2e]/40 text-[#7a1c2e] text-xs font-semibold
                   hover:bg-[#7a1c2e]/5 transition-colors disabled:opacity-50 shrink-0">
            {{ walkInLookupLoading ? '…' : 'Lookup' }}
          </button>
        </div>
        <p v-if="walkInLookupMsg" :class="walkInLookupFound ? 'text-emerald-600' : 'text-amber-600'"
          class="text-xs mt-1.5">{{ walkInLookupMsg }}</p>
      </div>
      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="block text-sm font-semibold text-[#444] mb-1.5">Customer Name *</label>
          <input v-model="walkInForm.name" type="text" placeholder="e.g. Ravi Kumar"
            class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
        </div>
        <div class="flex items-end">
          <p v-if="walkInLookupFound" class="text-xs text-emerald-700 bg-emerald-50 border border-emerald-200 rounded-lg px-3 py-2.5 w-full">
            ✓ Existing customer — details pre-filled
          </p>
          <p v-else-if="walkInForm.phone_number && !walkInLookupFound && walkInLookupMsg" class="text-xs text-amber-700 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2.5 w-full">
            New customer — will be registered
          </p>
        </div>
      </div>
      <div>
        <label class="block text-sm font-semibold text-[#444] mb-1.5">Delivery Address *</label>
        <input v-model="walkInForm.delivery_address" type="text" placeholder="Full delivery address"
          class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
      </div>
      <div>
        <label class="block text-sm font-semibold text-[#444] mb-1.5">Delivery Date</label>
        <input v-model="walkInForm.delivery_date" type="date"
          class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
      </div>

      <!-- Catalog -->
      <div>
        <label class="block text-sm font-semibold text-[#444] mb-2">Select Items</label>
        <div v-if="Object.keys(walkInCatalog).length === 0" class="text-sm text-[#aaa] text-center py-4">Loading catalog…</div>
        <div v-else class="space-y-4">
          <div v-for="(items, category) in walkInCatalog" :key="category">
            <p class="text-xs font-bold uppercase tracking-wider text-[#7a1c2e] mb-2">{{ category }}</p>
            <div class="grid grid-cols-1 gap-2">
              <div v-for="item in items" :key="item.id"
                class="flex items-center justify-between px-3 py-2.5 rounded-lg border border-[#e8ddd0] bg-[#fdf9f5]">
                <div class="flex-1 min-w-0">
                  <p class="text-sm font-medium text-[#333] truncate">{{ item.item_name }}</p>
                  <p class="text-xs text-[#999]">₹{{ item.price.toLocaleString('en-IN') }} / {{ item.unit_measure }}</p>
                </div>
                <div class="flex items-center gap-2 shrink-0 ml-3">
                  <button @click="walkInCart[item.id] = Math.max(0, (walkInCart[item.id] || 0) - 1)"
                    class="w-7 h-7 rounded-full border border-[#ddd] flex items-center justify-center text-[#555] hover:bg-[#f5f0e8] text-lg leading-none">−</button>
                  <span class="w-8 text-center text-sm font-semibold text-[#333]">{{ walkInCart[item.id] || 0 }}</span>
                  <button @click="walkInCart[item.id] = (walkInCart[item.id] || 0) + 1"
                    class="w-7 h-7 rounded-full border border-[#7a1c2e] flex items-center justify-center text-[#7a1c2e] hover:bg-[#7a1c2e]/10 text-lg leading-none">+</button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Cart summary -->
      <div v-if="walkInCartItems.length > 0" class="bg-[#f9f5f0] rounded-xl p-4">
        <p class="text-sm font-semibold text-[#444] mb-2">Cart Summary</p>
        <div v-for="ci in walkInCartItems" :key="ci.catalog_item_id" class="flex justify-between text-xs text-[#555] mb-1">
          <span>Item #{{ ci.catalog_item_id }} × {{ ci.quantity }}</span>
        </div>
        <div class="border-t border-[#e8ddd0] mt-2 pt-2 flex justify-between font-bold text-sm">
          <span>Estimated Total</span>
          <span class="text-[#7a1c2e]">₹{{ walkInTotal.toLocaleString('en-IN') }}</span>
        </div>
      </div>

      <!-- Payment -->
      <div class="flex items-center gap-3">
        <input type="checkbox" v-model="walkInForm.payment_made" id="wi-paid" class="accent-[#7a1c2e]" />
        <label for="wi-paid" class="text-sm font-medium text-[#444]">Payment collected now (Prepaid)</label>
      </div>
      <div v-if="walkInForm.payment_made">
        <label class="block text-sm font-medium text-[#444] mb-1.5">Amount Collected (₹)</label>
        <input v-model.number="walkInForm.amount_paid" type="number" min="0"
          class="w-full px-3 py-2.5 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm focus:outline-none focus:border-[#7a1c2e]" />
      </div>

      <p v-if="walkInError"   class="text-red-500 text-xs">{{ walkInError }}</p>
      <p v-if="walkInSuccess" class="text-emerald-600 text-xs font-medium">{{ walkInSuccess }}</p>
    </div>

    <!-- Footer -->
    <div class="flex gap-3 px-6 py-4 border-t border-[#f0e8de] shrink-0">
      <button @click="submitWalkIn" :disabled="walkInLoading"
        class="flex-1 py-2.5 bg-linear-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
               rounded-lg text-sm hover:shadow-md transition-all disabled:opacity-60">
        {{ walkInLoading ? 'Placing Order…' : 'Place Order' }}
      </button>
      <button @click="walkInOpen = false"
        class="px-5 py-2.5 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0]">
        Cancel
      </button>
    </div>
  </div>
</div>
</template>

<script setup> 
import { ref, computed, onMounted, watch } from 'vue'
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

const orderSubTab    = ref('catering')
const activeTab      = ref('orders')
const backendOrders  = ref([])
const retailOrders   = ref([])
const archivedOrders       = ref([])
const archivedRetailOrders = ref([])
const invoicePreselect     = ref('')
const loading        = ref(false)
const backendLoaded  = ref(false)

const actionTabs = [
  { key: 'orders',          label: '📋 Orders'          },
  { key: 'archive',         label: '🗄️ Archive'         },
  { key: 'analytics',       label: '📊 Analytics'       },
  { key: 'invoice',         label: '🧾 Invoice'         },
  { key: 'menu',            label: '🍽️ Menu'            },
  { key: 'snacks-catalog',  label: '🍬 Retail Catalog'  },
  { key: 'production',      label: '🏭 Production'      },
]

function normalizeRetailOrder(o) {
  const rawStatus  = o.status || 'Order Placed'
  const amountPaid = o.amount_paid  || 0
  const amount     = o.total_cost   || 0
  const status = rawStatus === 'Delivered' || rawStatus === 'Completed' ? 'completed'
    : rawStatus === 'Cancelled' ? 'cancelled'
    : 'pending'
  return {
    id:            o.order_id,
    customer:      o.customer_name || '',
    phone:         o.phone_number  || '',
    type:          'Retail',
    functionType:  'Retail Order',
    items:         o.items_summary || '—',
    amount,
    amountPaid,
    paymentMade:   amountPaid > 0,
    paymentStatus: paymentStatus(amountPaid, amount),
    date:         o.created_at?.split(' ')[0] || '',
    startDate:    o.delivery_date || '',
    endDate:      o.delivery_date || '',
    retailStatus: rawStatus,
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

// Includes archived orders so InvoicePanel can generate historical invoices
const allOrdersForInvoice = computed(() => {
  const active = allOrders.value
  const activeIds = { catering: new Set(active.filter(o => o.type === 'Catering').map(o => o.id)), retail: new Set(active.filter(o => o.type === 'Retail').map(o => o.id)) }
  return [
    ...active,
    ...archivedOrders.value.filter(a => !activeIds.catering.has(a.id)),
    ...archivedRetailOrders.value.filter(a => !activeIds.retail.has(a.id)),
  ]
})

const sortedRetailOrders = computed(() =>
  [...retailOrders.value].sort((a, b) => {
    if (!a.startDate) return 1
    if (!b.startDate) return -1
    return a.startDate.localeCompare(b.startDate)
  })
)

function isDeliveryUrgent(dateStr) {
  if (!dateStr) return false
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const delivery = new Date(dateStr)
  const diffDays = (delivery - today) / 86400000
  return diffDays <= 1
}

// ── Stats ──────────────────────────────────────────────────
const completedRevenue = computed(() =>
  allOrders.value.filter(o => o.status === 'completed').reduce((sum, o) => sum + (o.amount || 0), 0)
)
const pendingCount    = computed(() => allOrders.value.filter(o => o.status === 'pending').length)
const uniqueCustomers = computed(() => new Set(allOrders.value.map(o => o.phone)).size)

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
async function archiveOrder(order) {
  if (!confirm(`Archive order #${order.id}? It will be hidden from the active dashboard.`)) return
  try {
    await authFetch(`${API_BASE}/api/catering/leads/${order.id}/archive`, { method: 'PATCH' })
    backendOrders.value = backendOrders.value.filter(o => o.id !== order.id)
    // Keep archive list in sync if it was already loaded
    if (archivedOrders.value.length > 0 || activeTab.value === 'archive') {
      archivedOrders.value.unshift({ ...order, status: 'archived' })
    }
  } catch (e) { console.warn('Archive API unavailable', e) }
}

async function handleRetailStatusUpdate(orderId, newStatus) {
  const order = retailOrders.value.find(o => o.id === orderId)
  if (order) order.retailStatus = newStatus
  try {
    await authFetch(`${API_BASE}/api/retail/admin/orders/${orderId}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status: newStatus })
    })
  } catch (e) { console.warn('Retail status update failed', e) }
}

async function archiveRetailOrder(order) {
  if (!confirm(`Archive retail order #${order.id}? It will be hidden from the active dashboard.`)) return
  try {
    await authFetch(`${API_BASE}/api/retail/admin/orders/${order.id}/archive`, { method: 'PATCH' })
    retailOrders.value = retailOrders.value.filter(o => o.id !== order.id)
    if (archivedRetailOrders.value.length > 0 || activeTab.value === 'archive') {
      archivedRetailOrders.value.unshift({ ...order })
    }
  } catch (e) { console.warn('Retail archive failed', e) }
}

// ── Retail Walk-in ─────────────────────────────────────────
const walkInOpen          = ref(false)
const walkInLoading       = ref(false)
const walkInError         = ref('')
const walkInSuccess       = ref('')
const walkInCatalog       = ref({})
const walkInLookupLoading = ref(false)
const walkInLookupMsg     = ref('')
const walkInLookupFound   = ref(false)
const walkInForm          = ref({
  name: '', phone_number: '', delivery_address: '', delivery_date: '',
  payment_made: false, amount_paid: 0,
})
const walkInCart     = ref({})  // { catalog_item_id: quantity }

async function openWalkIn() {
  walkInOpen.value          = true
  walkInError.value         = ''
  walkInSuccess.value       = ''
  walkInLookupMsg.value     = ''
  walkInLookupFound.value   = false
  walkInForm.value          = { name: '', phone_number: '', delivery_address: '', delivery_date: '', payment_made: false, amount_paid: 0 }
  walkInCart.value          = {}
  if (Object.keys(walkInCatalog.value).length === 0) {
    try {
      const res  = await fetch(`${API_BASE}/api/retail/catalog`)
      const data = await res.json()
      walkInCatalog.value = data
    } catch (e) { console.warn('Could not load retail catalog', e) }
  }
}

async function lookupWalkInCustomer() {
  const phone = walkInForm.value.phone_number?.trim()
  if (!phone) return
  walkInLookupLoading.value = true
  walkInLookupMsg.value     = ''
  walkInLookupFound.value   = false
  try {
    const res = await authFetch(`${API_BASE}/api/auth/admin/customer-lookup?phone=${encodeURIComponent(phone)}`)
    if (res?.ok) {
      const data = await res.json()
      walkInForm.value.name             = data.name
      walkInForm.value.delivery_address = data.last_address || walkInForm.value.delivery_address
      walkInLookupFound.value = true
      walkInLookupMsg.value   = `Found: ${data.name}`
    } else {
      walkInLookupMsg.value = 'No existing customer found — will be registered as new.'
    }
  } catch (e) {
    walkInLookupMsg.value = 'Lookup failed.'
  } finally {
    walkInLookupLoading.value = false
  }
}

const walkInCartItems = computed(() =>
  Object.entries(walkInCart.value)
    .filter(([, qty]) => qty > 0)
    .map(([id, qty]) => ({ catalog_item_id: Number(id), quantity: qty }))
)

const walkInTotal = computed(() => {
  let total = 0
  for (const [id, qty] of Object.entries(walkInCart.value)) {
    if (!qty) continue
    for (const items of Object.values(walkInCatalog.value)) {
      const found = items.find(i => i.id === Number(id))
      if (found) { total += found.price * qty; break }
    }
  }
  return total
})

async function submitWalkIn() {
  if (!walkInForm.value.name.trim() || !walkInForm.value.phone_number.trim()) {
    walkInError.value = 'Customer name and phone are required.'
    return
  }
  if (walkInCartItems.value.length === 0) {
    walkInError.value = 'Please add at least one item.'
    return
  }
  if (!walkInForm.value.delivery_address.trim()) {
    walkInError.value = 'Delivery address is required.'
    return
  }
  walkInLoading.value = true
  walkInError.value   = ''
  try {
    const res = await authFetch(`${API_BASE}/api/retail/admin/walkin`, {
      method: 'POST',
      body: JSON.stringify({
        ...walkInForm.value,
        cart_items: walkInCartItems.value,
        amount_paid: walkInForm.value.payment_made ? walkInForm.value.amount_paid : 0,
      })
    })
    const data = await res.json()
    if (res.ok) {
      walkInSuccess.value = `Order #${data.order_id} created! Total: ₹${data.total_cost?.toLocaleString('en-IN')}`
      // Refresh retail orders
      const ordersRes  = await authFetch(`${API_BASE}/api/retail/admin/orders`)
      const ordersData = await ordersRes.json()
      if (ordersRes.ok && Array.isArray(ordersData)) {
        retailOrders.value = ordersData.map(normalizeRetailOrder)
      }
      setTimeout(() => { walkInOpen.value = false }, 2500)
    } else {
      walkInError.value = data.detail || 'Failed to create order.'
    }
  } catch (e) {
    walkInError.value = 'Could not connect to server.'
  } finally {
    walkInLoading.value = false
  }
}
const handleLogout = () => { logout(); router.push('/login') }

function paymentStatus(amountPaid, total) {
  if (!amountPaid || amountPaid <= 0) return 'unpaid'
  if (amountPaid < total)             return 'partial'
  return 'paid'
}

function normalizeCateringRow(o) {
  const amountPaid = o.amount_paid || 0
  const amount     = o.total_estimate || 0
  return {
    id:           o.id || o.lead_id,
    customer:     o.customer_name || '',
    phone:        o.phone         || '',
    functionType: o.function_type || '',
    amount,
    amountPaid,
    paymentMade:  amountPaid > 0,
    paymentStatus: paymentStatus(amountPaid, amount),
    startDate:    o.start_date     || '',
    endDate:      o.end_date       || '',
    orderId:      o.order_id       || null,
    menu_data:    o.menu_data      || null,
    status: (() => {
      const s = (o.status || '').toLowerCase()
      if (s === 'archived') return 'archived'
      if (s === 'new lead' || s === 'new_lead') return 'pending'
      if (s === 'estimation submitted' || s === 'estimation accepted') return o.payment_made ? 'confirmed' : 'draft'
      if (s === 'confirmed') return 'confirmed'
      if (s === 'completed') return 'completed'
      if (s === 'cancelled') return 'cancelled'
      if (s === 'draft') return 'draft'
      return 'pending'
    })(),
    days: o.menu_data?.days || [],
    stalls:   o.menu_data?.stalls   || [],
    services: o.menu_data?.services || [],
    seer:     o.menu_data?.seer     || '',
    guests:   o.guests || 0,
    type:     'Catering',
    items:    o.function_type || '',
  }
}

async function fetchArchivedOrders() {
  try {
    const [cateringRes, retailRes] = await Promise.all([
      authFetch(`${API_BASE}/api/catering/admin/leads/archived`),
      authFetch(`${API_BASE}/api/retail/admin/orders/archived`),
    ])
    const cateringData = await cateringRes.json()
    if (cateringRes.ok && cateringData.data) {
      archivedOrders.value = cateringData.data.map(normalizeCateringRow)
    }
    const retailData = await retailRes.json()
    if (retailRes.ok && Array.isArray(retailData)) {
      archivedRetailOrders.value = retailData.map(normalizeRetailOrder)
    }
  } catch (e) { console.warn('Could not fetch archived orders', e) }
}

watch(activeTab, (tab) => {
  if (tab === 'archive') fetchArchivedOrders()
})



const viewingOrder       = ref(null)
const viewingRetailOrder = ref(null)
const retailDetail       = ref(null)
const retailDetailLoading = ref(false)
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
  adminPaymentForm.value    = { amount_paid: null, payment_type: 'Cash' }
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
        const newAmountPaid    = (target.amountPaid || 0) + (adminPaymentForm.value.amount_paid || 0)
        target.amountPaid      = newAmountPaid
        target.paymentMade     = newAmountPaid > 0
        target.paymentStatus   = paymentStatus(newAmountPaid, target.amount)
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

function openArchiveInvoice(req) {
  // Ensure archived orders are available in the merged list
  if (!archivedOrders.value.length && !archivedRetailOrders.value.length) fetchArchivedOrders()
  const prefix = req.type === 'Retail' ? 'r-' : 'c-'
  const id     = req.type === 'Retail' ? req.id : (req.orderId || req.id)
  invoicePreselect.value = prefix + id
  activeTab.value = 'invoice'
}

async function viewRetailOrder(order) {
  viewingRetailOrder.value  = order
  retailDetail.value        = null
  retailDetailLoading.value = true
  try {
    const res  = await authFetch(`${API_BASE}/api/retail/admin/orders/${order.id}/details`)
    const data = await res?.json()
    if (res?.ok) retailDetail.value = data
  } catch (e) {
    console.warn('Could not load retail order detail', e)
  } finally {
    retailDetailLoading.value = false
  }
}

function hasAnyItems(day) {
  return ['Breakfast', 'Lunch', 'Tiffin', 'Dinner'].some(m => day.selectedItems?.[m]?.length > 0)
}
</script>