<template>
  <div class="min-h-screen bg-[#f5f0e8]">
    <div class="max-w-4xl mx-auto px-4 py-12">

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
              currentStep > i + 1 ? 'bg-[#c47a1e] text-white'
                : currentStep === i + 1 ? 'bg-[#7a1c2e] text-white shadow-md'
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

        <!-- STEP 1: Function Type + Date Range (merged) -->
        <div v-if="currentStep === 1">
          <h2 class="text-xl font-bold text-[#1a1a1a] mb-6" style="font-family: 'Georgia', serif;">Select Function & Dates</h2>
          <div class="space-y-5">

            <!-- Walk-in customer details -->
<template v-if="isWalkin">
  <div>
    <label class="block text-sm font-medium text-[#444] mb-1.5">Customer Phone</label>
    <div class="flex gap-2">
      <input v-model="form.phone" type="text" placeholder="Enter customer phone number"
        class="flex-1 px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
               focus:outline-none focus:border-[#7a1c2e]" />
      <button type="button" @click="lookupCateringCustomer" :disabled="walkinLookupLoading"
        class="px-4 py-3 rounded-lg border border-[#7a1c2e]/40 text-[#7a1c2e] text-sm font-semibold
               hover:bg-[#7a1c2e]/5 transition-colors disabled:opacity-50 shrink-0">
        {{ walkinLookupLoading ? '…' : 'Lookup' }}
      </button>
    </div>
    <p v-if="walkinLookupMsg" :class="walkinLookupFound ? 'text-emerald-600' : 'text-amber-600'"
      class="text-xs mt-1.5">{{ walkinLookupMsg }}</p>
  </div>
  <div>
    <label class="block text-sm font-medium text-[#444] mb-1.5">Customer Name</label>
    <input v-model="form.name" type="text" placeholder="Enter customer name"
      class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
             focus:outline-none focus:border-[#7a1c2e]" />
  </div>
</template>

            <!-- Function Type -->
            <div>
              <label class="block text-sm font-medium text-[#444] mb-1.5">Function Type</label>
              <div class="relative">
                <select v-model="form.functionType" @change="onFunctionChange"
                  class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                         focus:outline-none focus:border-[#7a1c2e] appearance-none cursor-pointer">
                  <option value="" disabled>Choose function type</option>
                  <option v-for="fn in functionsList" :key="fn.id" :value="fn.function_name">
                    {{ fn.function_name }}
                  </option>
                </select>
                <svg class="w-4 h-4 text-[#aaa] absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none"
                  fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </div>

            <!-- Date Range -->
            <div class="grid grid-cols-2 gap-3">
              <div>
                <label class="block text-sm font-medium text-[#444] mb-1.5">Start Date</label>
                <div class="relative">
                  <svg class="w-4 h-4 text-[#aaa] absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none"
                    fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                      d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                  </svg>
                  <input v-model="form.startDate" type="date"
                    class="w-full pl-10 pr-3 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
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
                  <input v-model="form.endDate" type="date" :min="form.startDate"
  :disabled="!form.startDate"
  class="w-full pl-10 pr-3 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
         focus:outline-none focus:border-[#7a1c2e] disabled:opacity-50 disabled:cursor-not-allowed" />
                </div>
              </div>
            </div>

            <!-- Auto-calculated days -->
            <div v-if="form.startDate && form.endDate"
              class="bg-[#f9f5f0] border border-[#e8ddd0] rounded-lg px-4 py-3 flex items-center justify-between">
              <span class="text-sm text-[#555]">Number of Days</span>
              <span class="text-sm font-bold text-[#7a1c2e]">{{ calculatedDays }} day{{ calculatedDays !== 1 ? 's' : '' }}</span>
            </div>

            <p v-if="stepError" class="text-red-500 text-sm">{{ stepError }}</p>
            <button @click="nextStep" :disabled="stepLoading"
              class="w-full py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                     rounded-lg hover:shadow-md transition-all duration-200 text-sm disabled:opacity-60
                     flex items-center justify-center gap-2">
              <svg v-if="stepLoading" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
              </svg>
              {{ stepLoading ? 'Checking availability...' : 'Check Availability' }}
            </button>
          </div>
        </div>

        <!-- STEP 2: Availability (only shown when NOT available) -->
        <div v-if="currentStep === 2" class="text-center py-4">
          <div v-if="inquiryWarning">
            <div class="w-16 h-16 rounded-full bg-amber-100 flex items-center justify-center mx-auto mb-5">
              <svg class="w-8 h-8 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5"
                  d="M12 9v2m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z" />
              </svg>
            </div>
            <h2 class="text-2xl font-bold text-[#1a1a1a] mb-3" style="font-family: 'Georgia', serif;">Unavailable for Online Booking</h2>
            <p class="text-[#777] text-sm mb-6">{{ inquiryWarning }}</p>
            <a href="tel:+919876543210"
              class="inline-flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840]
                     text-white font-semibold rounded-lg hover:shadow-md transition-all duration-200 text-sm mb-3">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
              </svg>
              Call Sri Caterers
            </a>
            <br/>
            <button @click="currentStep = 1" class="text-sm text-[#888] hover:text-[#555] transition-colors mt-2">
              ← Try different dates
            </button>
          </div>
        </div>

        <!-- STEP 3: Customize Menu -->
        <div v-if="currentStep === 3">
          <div class="flex items-start justify-between mb-6">
          <button @click="isAdmin && editOrderId ? router.push('/admin/dashboard') : editOrderId ? router.push('/my-orders') : currentStep = 1"
  class="flex items-center gap-1.5 text-sm text-[#555] hover:text-[#7a1c2e] transition-colors mb-4">
  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
  </svg>
  {{ isAdmin && editOrderId ? 'Back to Dashboard' : editOrderId ? 'Back to My Orders' : 'Back' }}
</button>
            <h2 class="text-xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Customize Your Menu</h2>
            <div class="text-right">
              <p class="text-xs text-[#999]">Estimated Total</p>
              <p class="text-2xl font-bold text-[#7a1c2e]" style="font-family: 'Georgia', serif;">
                ₹{{ grandTotal.toLocaleString('en-IN') }}
              </p>
            </div>
          </div>

          <!-- Day Tabs -->
          <div class="flex gap-1 mb-6 bg-[#f5f0e8] p-1 rounded-lg overflow-x-auto">
            <button v-for="(day, i) in days" :key="i" @click="activeDay = i"
              :class="activeDay === i ? 'bg-white text-[#7a1c2e] shadow-sm font-semibold' : 'text-[#888] hover:text-[#555]'"
              class="flex-shrink-0 px-3 py-2 rounded-md text-sm font-medium transition-all duration-150 whitespace-nowrap">
              {{ day.name || `Day ${i + 1}` }}
            </button>
          </div>

          <!-- Day Details -->
<!-- Day Details -->
<div class="bg-[#f9f5f0] border border-[#e8ddd0] rounded-xl p-4 mb-5">
  <div class="mb-3">
    <label class="block text-xs font-medium text-[#444] mb-1">Day Name <span class="text-[#aaa]">(optional)</span></label>
    <input v-model="days[activeDay].name" type="text" placeholder="e.g. Haldi, Sangeet"
      class="w-full px-3 py-2 rounded-lg border border-[#ddd] bg-white text-sm focus:outline-none focus:border-[#7a1c2e]" />
  </div>
  <div>
    <label class="block text-xs font-medium text-[#444] mb-1">Special Instructions <span class="text-[#aaa]">(optional)</span></label>
    <textarea v-model="days[activeDay].comments" rows="2" placeholder="e.g. Less spicy, no garlic, extra plates needed..."
      class="w-full px-3 py-2 rounded-lg border border-[#ddd] bg-white text-sm focus:outline-none focus:border-[#7a1c2e]"
      style="resize: vertical; min-height: 60px; field-sizing: content;"></textarea>
  </div>
</div>
          
          <!-- Meal Tabs -->
<div class="flex gap-1 mb-5 bg-[#f5f0e8] p-1 rounded-lg overflow-x-auto">
 <button v-for="tab in allTabs" :key="tab" @click="activeMeal = tab"
  :class="activeMeal === tab ? 'bg-white text-[#7a1c2e] shadow-sm font-semibold' : 'text-[#888] hover:text-[#555]'"
  class="flex-shrink-0 px-3 py-2 rounded-md text-sm font-medium transition-all duration-150">
  {{ tab }}
            </button>
          </div>
<!-- Meal-wise details — only for meal tabs -->
<div v-if="meals.includes(activeMeal)" class="bg-[#f9f5f0] border border-[#e8ddd0] rounded-xl p-4 mb-5">
  <p class="text-xs font-semibold text-[#555] uppercase tracking-wide mb-3">{{ activeMeal }} Details</p>
  <div class="grid grid-cols-3 gap-3">
    <div>
      <label class="block text-xs font-medium text-[#444] mb-1">Guests</label>
      <input v-model.number="days[activeDay].mealDetails[activeMeal].guests" type="number"
        placeholder="e.g. 100" min="1"
        class="w-full px-2 py-1.5 rounded-lg border border-[#ddd] bg-white text-sm focus:outline-none focus:border-[#7a1c2e]" />
    </div>
    <div>
      <label class="block text-xs font-medium text-[#444] mb-1">Time</label>
      <input v-model="days[activeDay].mealDetails[activeMeal].time" type="time"
        class="w-full px-2 py-1.5 rounded-lg border border-[#ddd] bg-white text-sm focus:outline-none focus:border-[#7a1c2e]" />
    </div>
    <div>
      <label class="block text-xs font-medium text-[#444] mb-1">Venue/Address</label>
      <input v-model="days[activeDay].mealDetails[activeMeal].address" type="text"
        placeholder="e.g. Chennai Hall"
        class="w-full px-2 py-1.5 rounded-lg border border-[#ddd] bg-white text-sm focus:outline-none focus:border-[#7a1c2e]" />
    </div>
  </div>
</div>
          <!-- Sub-category sections — only for meal tabs -->
<div v-if="meals.includes(activeMeal)">
<div v-for="(items, subCategory) in currentMealData" :key="subCategory" class="mb-5">
            <h3 class="text-sm font-semibold text-[#444] uppercase tracking-wide mb-3">{{ subCategory }}</h3>
            <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
              <label v-for="item in items" :key="item.id"
                :class="isDayMealSelected(item.id) ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e0d8d0] bg-white'"
                class="flex items-center gap-2 px-3 py-2.5 rounded-lg border cursor-pointer hover:border-[#7a1c2e]/50 transition-all">
                <input type="checkbox" :value="item.id" v-model="days[activeDay].selectedItems[activeMeal]"
                  class="accent-[#7a1c2e] w-4 h-4 flex-shrink-0" />
                <span class="text-[#333] text-xs">{{ item.name }}</span>
              </label>
            </div>
          </div>
            <!-- Meal Price Breakdown -->
          <div class="bg-[#f9f5f0] border border-[#e8ddd0] rounded-lg p-4 mb-5">
            <p class="text-xs font-semibold text-[#555] uppercase tracking-wide mb-3">Price Breakdown — {{ days[activeDay].name || `Day ${activeDay + 1}` }}</p>
            <div class="space-y-2">
              <div v-for="meal in meals" :key="meal" class="flex items-center justify-between text-xs">
                <div class="flex items-center gap-2">
                  <span :class="activeMeal === meal ? 'text-[#7a1c2e] font-semibold' : 'text-[#777]'">{{ meal }}</span>
                  <span class="text-[#aaa]">({{ (days[activeDay].selectedItems[meal] || []).length }} items)</span>
                </div>
                <span :class="activeMeal === meal ? 'text-[#7a1c2e] font-bold' : 'text-[#555]'">
                  ₹{{ calcMealPrice(meal, days[activeDay].selectedItems[meal] || []) }}/head
                  × {{ days[activeDay].mealDetails?.[meal]?.guests || 0 }}
= ₹{{ (calcMealPrice(meal, days[activeDay].selectedItems[meal] || []) * (days[activeDay].mealDetails?.[meal]?.guests || 0)).toLocaleString('en-IN') }}
                </span>
              </div>
            </div>
            <div class="border-t border-[#e8ddd0] mt-3 pt-3 flex justify-between">
              <span class="text-sm font-semibold text-[#333]">Day Total</span>
              <span class="text-sm font-bold text-[#7a1c2e]">₹{{ dayTotal(activeDay).toLocaleString('en-IN') }}</span>
            </div>
          </div>
          </div>

          <!-- Add-on Stalls tab -->
<div v-if="activeMeal === 'Add-on Stalls'" class="mb-5">
  <p class="text-xs text-[#aaa] mb-4">All stalls are quoted separately and not included in the estimate.</p>
  <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
    <label v-for="stall in menuData.addOnStalls" :key="stall.id"
      :class="days[activeDay].selectedStalls?.includes(stall.id) ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e0d8d0] bg-white'"
      class="flex items-center justify-between px-3 py-2.5 rounded-lg border cursor-pointer hover:border-[#7a1c2e]/50 transition-all">
      <div class="flex items-center gap-2">
        <input type="checkbox" :value="stall.id" v-model="days[activeDay].selectedStalls" class="accent-[#7a1c2e] w-4 h-4" />
        <span class="text-xs text-[#333]">{{ stall.name }}</span>
      </div>
      <span class="text-xs font-semibold text-[#aaa]">Quoted separately</span>
    </label>
  </div>
</div>

<!-- Seer Bakshanam tab -->
<div v-if="activeMeal === 'Seer Bakshanam'" class="mb-5">
  <p class="text-xs text-[#aaa] mb-4">Quoted separately and not included in the estimate.</p>
  <div class="relative w-48">
    <select v-model="days[activeDay].seerCount"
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

<!-- Outsourced Services tab -->
<div v-if="activeMeal === 'Outsourced Services'" class="mb-5">
  <p class="text-xs text-[#aaa] mb-4">All services are quoted separately and not included in the estimate.</p>
  <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
    <label v-for="svc in menuData.outsourcedServices" :key="svc.id"
    :class="days[activeDay].selectedServices?.includes(svc.id) ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e0d8d0] bg-white'"
      class="flex items-start gap-2 px-3 py-2.5 rounded-lg border cursor-pointer hover:border-[#7a1c2e]/50 transition-all">
      <input type="checkbox" :value="svc.id" v-model="days[activeDay].selectedServices" class="accent-[#7a1c2e] w-4 h-4 mt-0.5" />
      <div>
        <p class="text-xs font-medium text-[#333]">{{ svc.name }}</p>
        <p class="text-[10px] text-[#aaa]">Quoted separately</p>
      </div>
    </label>
  </div>
</div>

          <button @click="goToReview"
            class="w-full py-3.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                   rounded-lg hover:shadow-lg transition-all duration-200 text-sm tracking-wide">
            Review &amp; Confirm
          </button>
        </div>

        <!-- STEP 4: Review & Confirmation -->
        <div v-if="currentStep === 4 && !orderPlaced">
          <button @click="currentStep = 3"
  class="flex items-center gap-1.5 text-sm text-[#555] hover:text-[#7a1c2e] transition-colors mb-4">
  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
  </svg>
  Back
</button>
          <h2 class="text-xl font-bold text-[#1a1a1a] mb-1" style="font-family: 'Georgia', serif;">Review Your Order</h2>
          <p class="text-sm text-[#888] mb-6">Please review your details before confirming.</p>

          <div class="bg-[#f9f5f0] rounded-xl border border-[#e8ddd0] p-5 mb-4 space-y-3">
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
              <span class="font-medium text-[#333]">
                {{ form.startDate }}{{ form.endDate && form.endDate !== form.startDate ? ' → ' + form.endDate : '' }}
              </span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-[#777]">Number of Days</span>
              <span class="font-medium text-[#333]">{{ calculatedDays }}</span>
            </div>
            <div class="h-px bg-[#e8ddd0]"></div>
            <div v-for="(day, i) in days" :key="i" class="rounded-xl border border-[#e8ddd0] overflow-hidden mb-3">
  <!-- Day Header -->
  <div class="bg-[#f9f5f0] px-4 py-2.5 flex items-center justify-between">
    <span class="font-semibold text-sm text-[#1a1a1a]">{{ day.name || `Day ${i + 1}` }}</span>
    <span class="text-sm font-bold text-[#7a1c2e]">₹{{ dayTotal(i).toLocaleString('en-IN') }}</span>
  </div>
  <!-- Meal rows -->
  <div class="px-4 py-3 space-y-2 bg-white">
    <div v-for="meal in meals" :key="meal">
      <div v-if="day.selectedItems?.[meal]?.length > 0" class="flex items-start justify-between text-xs">
        <div>
          <span class="font-semibold text-[#7a1c2e]">{{ meal }}</span>
          <span class="text-[#777]">
            <span v-if="day.mealDetails?.[meal]?.address"> · {{ day.mealDetails[meal].address }}</span>
            <span v-if="day.mealDetails?.[meal]?.time"> · {{ day.mealDetails[meal].time }}</span>
            <span v-if="day.mealDetails?.[meal]?.guests"> · {{ day.mealDetails[meal].guests }} guests</span>
          </span>
        </div>
        <span class="text-[#555] font-medium ml-4 flex-shrink-0">
          ₹{{ (calcMealPrice(meal, day.selectedItems[meal]) * (day.mealDetails?.[meal]?.guests || 0)).toLocaleString('en-IN') }}
        </span>
      </div>
    </div>
    <!-- Comments -->
    <p v-if="day.comments" class="text-xs text-[#888] italic border-t border-[#f0e8de] pt-2 mt-2">
      📝 {{ day.comments }}
    </p>
  </div>
</div>
            <div class="h-px bg-[#e8ddd0]"></div>
            <div class="flex justify-between text-sm">
              <span class="text-[#777]">Estimate Total</span>
              <span class="font-bold text-[#1a1a1a]">₹{{ grandTotal.toLocaleString('en-IN') }}</span>
            </div>
          </div>
          <template v-if="days.some(d => d.selectedStalls?.length > 0 || d.selectedServices?.length > 0 || d.seerCount)" class="block mt-4">
  <div class="h-px bg-[#e8ddd0] mt-4"></div>
  <p class="text-xs font-semibold text-[#7a1c2e] uppercase tracking-wide mt-4">
  Additional Services <span class="normal-case font-normal text-[#888]">(Quoted Separately)</span>
</p>
  <template v-for="(day, i) in days" :key="i">
  <template v-if="day.selectedStalls?.length > 0 || day.selectedServices?.length > 0 || day.seerCount">
    <p class="text-xs text-[#aaa] mt-2">{{ day.name || 'Day ' + (i+1) }}</p>
    <div v-for="stallId in day.selectedStalls" :key="stallId" class="flex justify-between text-sm mt-1">
      <span class="text-[#777]">{{ menuData.addOnStalls.find(s => s.id === stallId)?.name }}</span>
      <span class="text-xs text-[#aaa] self-center">Price on request</span>
    </div>
    <div v-for="svcId in day.selectedServices" :key="svcId" class="flex justify-between text-sm">
      <span class="text-[#777]">{{ menuData.outsourcedServices.find(s => s.id === svcId)?.name }}</span>
      <span class="text-xs text-[#aaa] self-center">Price on request</span>
    </div>
    <div v-if="day.seerCount" class="flex justify-between text-sm">
      <span class="text-[#777]">Seer Bakshanam ({{ day.seerCount }} sets)</span>
      <span class="text-xs text-[#aaa] self-center">Price on request</span>
    </div>
  </template>
</template>
</template>

          <div v-if="!(isAdmin && editOrderId) && !editOrderId"
  class="bg-[#7a1c2e]/5 border border-[#7a1c2e]/20 rounded-xl p-5 mb-6 mt-4">
            <p class="text-sm font-semibold text-[#7a1c2e] mb-1">Advance Payment (20%)</p>
            <p class="text-2xl font-bold text-[#7a1c2e]" style="font-family: 'Georgia', serif;">
              ₹{{ advanceAmount.toLocaleString('en-IN') }}
            </p>
            <p class="text-xs text-[#999] mt-1">Remaining ₹{{ remainingAmount.toLocaleString('en-IN') }} to be paid on the event day.</p>
          </div>

          <div class="space-y-3">
            <button v-if="isAdmin && editOrderId" @click="confirmOrder"
              class="w-full py-3.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                     rounded-lg hover:shadow-lg transition-all duration-200 text-sm flex items-center justify-center gap-2">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
              </svg>
              Save Changes
            </button>
            <template v-else-if="editOrderId">
 <button @click="saveDraft"
  class="w-full py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold rounded-lg
         hover:shadow-md transition-all duration-200 text-sm mt-4">
  Save Changes
</button> 
</template>
<template v-else-if="isWalkin">
  <!-- Walk-in payment box -->
  <div v-if="showWalkinPayment" class="bg-[#f9f5f0] border border-[#e8ddd0] rounded-xl p-4 mb-4 space-y-3">
    <p class="text-sm font-semibold text-[#444]">Record Payment</p>
    <div>
      <label class="block text-xs font-medium text-[#444] mb-1">Amount Paid (₹)</label>
      <input v-model.number="walkinPaymentForm.amount_paid" type="number" min="0"
        class="w-full px-3 py-2 rounded-lg border border-[#ddd] bg-white text-sm focus:outline-none focus:border-[#7a1c2e]" />
    </div>
    <div>
      <label class="block text-xs font-medium text-[#444] mb-1">Payment Type</label>
      <select v-model="walkinPaymentForm.payment_type"
        class="w-full px-3 py-2 rounded-lg border border-[#ddd] bg-white text-sm focus:outline-none focus:border-[#7a1c2e]">
        <option>Cash</option>
        <option>UPI</option>
        <option>Bank Transfer</option>
        <option>Gateway Payment</option>
      </select>
    </div>
    <button @click="confirmOrder"
      class="w-full py-2.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
             rounded-lg text-sm hover:shadow-md transition-all">
      Confirm & Save Payment
    </button>
    <button @click="showWalkinPayment = false"
      class="w-full py-2 border border-[#ddd] text-[#555] rounded-lg text-sm hover:bg-[#f9f5f0]">
      Cancel
    </button>
  </div>
  <template v-else>
    <button @click="showWalkinPayment = true"
      class="w-full py-3.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
             rounded-lg hover:shadow-lg transition-all duration-200 text-sm flex items-center justify-center gap-2">
      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
          d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z" />
      </svg>
      Record Payment
    </button>
    <button @click="saveDraft"
      class="w-full py-3 border-2 border-[#ddd] text-[#555] font-semibold rounded-lg
             hover:bg-[#f9f5f0] transition-all duration-200 text-sm">
      Save as Draft — Decide Later
    </button>
  </template>
</template>
<template v-else>
  <button @click="confirmOrder"
    class="w-full py-3.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
           rounded-lg hover:shadow-lg transition-all duration-200 text-sm flex items-center justify-center gap-2">
    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
    </svg>
    Confirm &amp; Pay Advance ₹{{ advanceAmount.toLocaleString('en-IN') }}
  </button>
  <button @click="saveDraft"
    class="w-full py-3 border-2 border-[#ddd] text-[#555] font-semibold rounded-lg
           hover:bg-[#f9f5f0] transition-all duration-200 text-sm">
    Save as Draft — Decide Later
  </button>
</template>
          </div>
        </div>

        <!-- ORDER PLACED / DRAFT SAVED -->
        <div v-if="orderPlaced" class="text-center py-6">
          <div class="w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-5 text-3xl"
            :class="isAdmin && editOrderId ? 'bg-blue-50' : isDraft ? 'bg-[#f5f0e8]' : 'bg-[#fdf3dc]'">
            {{ isAdmin && editOrderId ? '✅' : isDraft ? '📋' : '🎉' }}
          </div>
          <h2 class="text-2xl font-bold text-[#1a1a1a] mb-2" style="font-family: 'Georgia', serif;">
            {{ isAdmin && editOrderId ? 'Changes Saved!' : isDraft ? 'Draft Saved!' : 'Order Confirmed!' }}
          </h2>
         <p v-if="!isWalkin" class="text-[#777] text-sm mb-1">
  {{ isAdmin && editOrderId ? 'The order has been updated successfully.'
     : isDraft ? 'Your estimate has been saved as a draft.'
     : 'Your order has been placed successfully.' }}
</p>
<p v-if="!isWalkin && !isDraft && !(isAdmin && editOrderId)" class="text-[#777] text-sm mb-1">
  Advance paid: <strong class="text-[#7a1c2e]">₹{{ advanceAmount.toLocaleString('en-IN') }}</strong>
</p>
<p v-if="!isWalkin" class="text-[#999] text-sm mb-8">
  {{ isAdmin && editOrderId ? 'The customer will see the updated menu in their orders.'
     : isDraft ? 'You can complete your order anytime from My Orders.'
     : `Our team will contact you at ${form.phone} shortly.` }}
</p>
<p v-if="isWalkin" class="text-[#999] text-sm mb-8">Walk-in order has been recorded successfully.</p>
         <div class="flex flex-col sm:flex-row gap-3 justify-center">
  <RouterLink :to="isAdmin ? '/admin/dashboard' : '/my-orders'"
    class="px-6 py-2.5 bg-[#7a1c2e] text-white font-semibold rounded-lg text-sm hover:bg-[#8f2035] transition-colors">
    {{ isAdmin ? 'Back to Dashboard' : 'View My Orders' }}
  </RouterLink>
  <button v-if="isWalkin" @click="printEstimation"
    class="px-6 py-2.5 bg-[#2d5a27] text-white font-semibold rounded-lg text-sm hover:bg-[#3a7033] transition-colors flex items-center gap-2">
    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
        d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z" />
    </svg>
    Print Estimation
  </button>
  <button v-if="!isAdmin" @click="resetForm"
    class="px-6 py-2.5 border border-[#ddd] rounded-lg text-sm text-[#555] hover:bg-[#f9f5f0] transition-colors">
    New Estimate
  </button>
</div>
        </div>

      </div>
    </div>
  </div>

  <!-- ── FUNCTION REMARKS POPUP ── -->
  <div v-if="remarksPopup.show" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center px-4">
    <div class="bg-white rounded-2xl shadow-2xl w-full max-w-md p-6">
      <div class="flex items-start justify-between mb-4">
        <h3 class="text-lg font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">
          {{ remarksPopup.functionName }}
        </h3>
        <button @click="remarksPopup.show = false" class="text-[#aaa] hover:text-[#555] ml-3 flex-shrink-0">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
      <p class="text-sm text-[#666] leading-relaxed mb-6 whitespace-pre-line">{{ remarksPopup.remarks }}</p>
      <button @click="remarksPopup.show = false"
        class="w-full py-2.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
               rounded-lg text-sm hover:shadow-md transition-all">
        Got it, select my dates
      </button>
    </div>
  </div>
</template>
<script setup>
import { ref, computed, reactive, watch, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import menuData from '../data/data.json'
import { useOrders } from '../composables/useOrders'
import { useAuth } from '../composables/useAuth'

const route  = useRoute()
const router = useRouter()
const { addOrder, orders, updateOrder } = useOrders()
const { currentUser, isAdmin: isAdminFn, isLoggedIn, authFetch } = useAuth()

const API_BASE = 'http://127.0.0.1:8000'

const isAdmin = (() => {
  try { return JSON.parse(localStorage.getItem('sricaterers_session') || '{}').role?.toLowerCase() === 'admin' }
  catch { return false }
})()

const steps = [
  { key: 'function',     label: 'Function & Date' },
  { key: 'availability', label: 'Availability'    },
  { key: 'customize',    label: 'Customize'       },
  { key: 'confirm',      label: 'Confirm'         },
]

const meals        = ['Breakfast', 'Lunch', 'Evening Tiffin', 'Dinner']
const allTabs      = [...meals, 'Seer Bakshanam', 'Add-on Stalls', 'Outsourced Services']
const currentStep  = ref(1)
const stepError    = ref('')
const stepLoading  = ref(false)
const orderPlaced  = ref(false)
const isDraft      = ref(false)
const activeMeal   = ref('Breakfast')
const activeDay    = ref(0)
const editOrderId  = ref(null)
const hasExistingOrder = ref(false)
const isWalkin = computed(() => route.query.walkin === 'true')
const walkinLookupLoading = ref(false)
const walkinLookupMsg     = ref('')
const walkinLookupFound   = ref(false)
const walkinPaymentDone = ref(false)
const walkinPaymentForm = reactive({ amount_paid: 0, payment_type: 'Cash' })
const showWalkinPayment = ref(false)


// ── API state ──────────────────────────────────────────────
const functionsList  = ref([])
const leadId         = ref(null)
const inquiryWarning = ref(null)
const localCatalog   = ref({})

// ── Remarks popup ──────────────────────────────────────────
const remarksPopup = reactive({ show: false, functionName: '', remarks: '' })

const form = reactive({
  name: '', phone: '', functionType: '', functionId: null, startDate: '', endDate: '',
})

// ── On mount ───────────────────────────────────────────────
onMounted(async () => {
  // Redirect to login if not logged in
  if (!isLoggedIn()) {
    router.push('/login')
    return
  }

  // Pre-fill name and phone from session
  const session = JSON.parse(localStorage.getItem('sricaterers_session') || '{}')
  form.name  = session.name  || ''
  form.phone = session.phone || ''

  // Load function types from backend
  try {
    const res = await authFetch(`${API_BASE}/api/catering/functions`)
    const data = await res.json()
    functionsList.value = data.data || []
  } catch {
    functionsList.value = (menuData.functionTypes || []).map((name, i) => ({ id: i + 1, function_name: name }))
  }
try {
    const catRes = await authFetch(`${API_BASE}/api/catering/catalog`)
    const catData = await catRes.json()
    if (catRes.ok && catData.data) {
      catData.data
        .filter(item => meals.includes(item.course_category) && item.is_available)
        .forEach(item => {
          const cat = item.course_category
          const sub = item.sub_category || 'Main'
      if (!localCatalog.value[cat]) localCatalog.value[cat] = {}
      if (!localCatalog.value[cat][sub]) localCatalog.value[cat][sub] = []
      localCatalog.value[cat][sub].push({ id: item.id, name: item.item_name, price: item.price })  
    })
    }
  } catch { console.warn('Catalog API unavailable, using data.json') }

  // Edit mode
  const editId = route.query.edit
  if (!editId) return

  let order = orders.value.find(o => String(o.id) === String(editId))

  // If not in localStorage, fetch from backend
  if (!order) {
    try {
      if (isAdmin) {
        // Admin: fetch from admin leads
        const res = await authFetch(`${API_BASE}/api/catering/admin/leads`)
        const data = await res.json()
        if (res.ok && data.data) {
          const found = data.data.find(o => String(o.id) === String(editId) || String(o.lead_id) === String(editId))
          if (found) {
            hasExistingOrder.value = !!found.order_id
            leadId.value = found.id || found.lead_id
            order = {
              id:           found.id || found.lead_id,
              customer:     found.customer_name  || '',
              phone:        found.phone          || found.phone_number || '',
              functionType: found.function_type  || found.function_name || '',
              startDate:    found.start_date     || found.dates_of_function?.[0] || '',
              endDate:      found.end_date       || found.dates_of_function?.at(-1) || '',
              days:         found.menu_data?.days || found.days || [],
              stalls:       found.menu_data?.stalls   || [],
              services:     found.menu_data?.services || [],
              seer:         found.menu_data?.seer     || '',
              guests:       found.guests         || 0,
              status: (() => {
                const s = found.status?.toLowerCase() || ''
                if (s === 'new lead' || s === 'new_lead') return 'pending'
                if (s === 'confirmed') return 'confirmed'
                if (s === 'completed') return 'completed'
                if (s === 'cancelled') return 'cancelled'
                if (s === 'draft') return 'draft'
                return 'pending'
              })(),
            }
          }
        }
      } else {
        // Customer: fetch from my-orders
        const res = await authFetch(`${API_BASE}/api/catering/my-orders`)
        const data = await res.json()
        if (res.ok && data.data) {
          const found = data.data.find(o => String(o.id) === String(editId) || String(o.lead_id) === String(editId))
          if (found) {
            hasExistingOrder.value = !!found.order_id
            leadId.value = found.id || found.lead_id
            order = {
              id:           found.id || found.lead_id,
              customer:     found.customer_name || '',
              phone:        found.phone         || found.phone_number || '',
              functionType: found.function_type || found.function_name || '',
              startDate:    found.start_date    || '',
              endDate:      found.end_date      || '',
              days:         found.menu_data?.days || found.days || [],
              stalls:       found.menu_data?.stalls   || [],
              services:     found.menu_data?.services || [],
              seer:         found.menu_data?.seer     || '',
              guests:       found.guests        || 0,
              status:       found.status?.toLowerCase() || 'pending',
            }
          }
        }
      }
    } catch (e) { console.warn('Could not fetch order from backend', e) }
  }

  if (!order) return

  editOrderId.value = editId
  isRestoring.value = true

  form.name         = order.customer     || ''
  form.phone        = order.phone        || ''
  form.functionType = order.functionType || ''
  form.startDate    = order.startDate    || ''
  form.endDate      = order.endDate      || ''

  // Try to get days from localStorage if backend doesn't have them
  if (!order.days || order.days.length === 0) {
    const localOrder = orders.value.find(o =>
      String(o.id) === String(editId) ||
      (o.phone?.replace(/\s+/g, '') === order.phone?.replace(/\s+/g, '') &&
       o.functionType === order.functionType &&
       o.startDate === order.startDate)
    )
    if (localOrder?.days) order.days = localOrder.days
  }

  if (order.days && order.days.length > 0) {
    // Build name→id lookup from catalog
    const nameToId = {}
    Object.values(localCatalog.value).forEach(subCats => {
      Object.values(subCats).forEach(items => {
        items.forEach(item => { nameToId[item.name] = item.id })
      })
    })

    function restoreIds(arr) {
      return (arr || []).map(val => {
        if (typeof val === 'number') return val
        if (!isNaN(val)) return Number(val)
        return nameToId[val] ?? val
      }).filter(v => typeof v === 'number')
    }

    days.value = order.days.map(d => ({
  name:     d.name     || '',
  comments: d.comments || '',
  selectedStalls:   d.selectedStalls   || [],
  selectedServices: d.selectedServices || [],
  seerCount:        d.seerCount        || '',
  selectedItems: {
    Breakfast:        restoreIds(d.selectedItems?.Breakfast),
    Lunch:            restoreIds(d.selectedItems?.Lunch),
    'Evening Tiffin': restoreIds(d.selectedItems?.['Evening Tiffin'] || d.selectedItems?.Tiffin),
    Dinner:           restoreIds(d.selectedItems?.Dinner),
  },
  mealDetails: {
    Breakfast:        d.mealDetails?.Breakfast        || { guests: null, address: '', time: '' },
    Lunch:            d.mealDetails?.Lunch            || { guests: null, address: '', time: '' },
    'Evening Tiffin': d.mealDetails?.['Evening Tiffin'] || { guests: null, address: '', time: '' },
    Dinner:           d.mealDetails?.Dinner           || { guests: null, address: '', time: '' },
  }
}))
    
  } else {
    // No days data — create fresh days based on date range
    const count = Math.min(calculatedDays.value || 1, 10)
    for (let i = 0; i < count; i++) days.value.push(createDay())
  }


  await nextTick()
  isRestoring.value = false
  currentStep.value = 3
})
// ── Function selection — show remarks popup ────────────────
async function lookupCateringCustomer() {
  const phone = form.phone?.trim()
  if (!phone) return
  walkinLookupLoading.value = true
  walkinLookupMsg.value     = ''
  walkinLookupFound.value   = false
  try {
    const res = await authFetch(`${API_BASE}/api/auth/admin/customer-lookup?phone=${encodeURIComponent(phone)}`)
    if (res?.ok) {
      const data = await res.json()
      form.name = data.name
      walkinLookupFound.value = true
      walkinLookupMsg.value   = `Found: ${data.name}`
    } else {
      walkinLookupMsg.value = 'No existing customer — will be registered as new.'
    }
  } catch (e) {
    walkinLookupMsg.value = 'Lookup failed.'
  } finally {
    walkinLookupLoading.value = false
  }
}

function onFunctionChange() {
  const match = functionsList.value.find(f => f.function_name === form.functionType)
  if (match) {
    form.functionId = match.id
    if (match.remarks) {
      remarksPopup.functionName = match.function_name
      remarksPopup.remarks      = match.remarks
      remarksPopup.show         = true
    }
  }
}

// ── Days ───────────────────────────────────────────────────
const calculatedDays = computed(() => {
  if (!form.startDate || !form.endDate) return 1
  const diff = Math.round((new Date(form.endDate) - new Date(form.startDate)) / 86400000) + 1
  return diff > 0 ? diff : 1
})

const days        = ref([])
const isRestoring = ref(false)

function createDay() {
  return {
    name: '',
    comments: '',
    selectedItems: { Breakfast: [], Lunch: [], 'Evening Tiffin': [], Dinner: [] },
    mealDetails: {
      Breakfast:       { guests: null, address: '', time: '' },
      Lunch:           { guests: null, address: '', time: '' },
      'Evening Tiffin': { guests: null, address: '', time: '' },
      Dinner:          { guests: null, address: '', time: '' },
    },
    selectedStalls:   [],
    selectedServices: [],
    seerCount:        ''
  }
}
watch(calculatedDays, (n) => {
  if (isRestoring.value) return
  const count   = Math.min(n, 10)
  const current = days.value.length
  if (count > current) for (let i = current; i < count; i++) days.value.push(createDay())
  else days.value = days.value.slice(0, count)
  if (activeDay.value >= count) activeDay.value = 0
})

watch(() => form.startDate, (newDate) => {
  if (form.endDate && form.endDate < newDate) {
    form.endDate = newDate
  }
})

// ── Menu helpers ───────────────────────────────────────────
const currentMealData = computed(() => 
  Object.keys(localCatalog.value).length > 0 
    ? localCatalog.value[activeMeal.value] || {} 
    : menuData.menuData?.[activeMeal.value] || {}
)
const allMealItems = computed(() => {
  const all = {}
  const source = Object.keys(localCatalog.value).length > 0 ? localCatalog.value : menuData.menuData
  meals.forEach(meal => {
    const mealData = source[meal]
    if (!mealData) return
    Object.values(mealData).forEach(items => {
      if (Array.isArray(items)) items.forEach(item => { all[item.id] = item })
    })
  })
  return all
})

function isDayMealSelected(id) {
  return days.value[activeDay.value]?.selectedItems[activeMeal.value]?.includes(id) || false
}

function calcMealPrice(meal, selectedIds) {
  const count = selectedIds.length
  if (count === 0) return 0

  if (meal === 'Breakfast') {
    if (count <= 5) return 200
    const hasPongal = selectedIds.some(id => allMealItems.value[id]?.name === 'Pongal')
    let price = 200
    if (hasPongal) {
      price += 50
      const otherExtras = count - 5 - 1
      if (otherExtras > 0) price += otherExtras * 30
    } else {
      price += (count - 5) * 30
    }
    return price
  }
  if (meal === 'Lunch')   return count <= 19 ? 400 : 400 + (count - 19) * 25
  if (meal === 'Tiffin' || meal === 'Evening Tiffin') return count <= 4 ? 125 : 125 + (count - 4) * 20
  if (meal === 'Dinner')  return count <= 19 ? 550 : 550 + (count - 19) * 30
  return 0
}

const dayPerPlate = computed(() => {
  const day = days.value[activeDay.value]
  if (!day) return 0
  return calcMealPrice(activeMeal.value, day.selectedItems[activeMeal.value] || [])
})

const dayMealSubtotal = computed(() =>
  dayPerPlate.value * (days.value[activeDay.value]?.guests || 0)
)

function dayTotal(dayIndex) {
  const day = days.value[dayIndex]
  if (!day) return 0
  return meals.reduce((sum, meal) => {
    const pp = calcMealPrice(meal, day.selectedItems[meal] || [])
    const guests = day.mealDetails?.[meal]?.guests || day.guests || 0
    return sum + pp * guests
  }, 0)
}

const grandTotal = computed(() =>
  days.value.reduce((sum, _, i) => sum + dayTotal(i), 0)
)
const advanceAmount   = computed(() => Math.round(grandTotal.value * 0.2))
const remainingAmount = computed(() => grandTotal.value - advanceAmount.value)

// ── Step navigation ────────────────────────────────────────
function getDateRange() {
  const dates = []
  const start = new Date(form.startDate)
  const end   = new Date(form.endDate)
  for (let d = new Date(start); d <= end; d.setDate(d.getDate() + 1))
    dates.push(new Date(d).toISOString().split('T')[0])
  return dates
}

async function nextStep() {
  stepError.value = ''
  if (currentStep.value === 1) {
     if (isWalkin.value && !form.name) { stepError.value = 'Please enter customer name.'; return }
if (isWalkin.value && !form.phone) { stepError.value = 'Please enter customer phone.'; return }
if (!form.functionType) { stepError.value = 'Please select a function type.'; return }
if (!form.startDate || !form.endDate) { stepError.value = 'Please select both start and end dates.'; return }
    stepLoading.value = true
    try {
      let res
 if (leadId.value) {
  // Lead already exists — update dates instead of creating new (both customer and walk-in)
  res = await authFetch(`${API_BASE}/api/catering/leads/${leadId.value}`, {
    method: 'PUT',
    body: JSON.stringify({
      phone_number: form.phone,
      function_id: form.functionId,
      dates_of_function: getDateRange()
    })
  })
}else {
  const inquiryEndpoint = isWalkin.value
    ? `${API_BASE}/api/catering/admin/inquiry`
    : `${API_BASE}/api/catering/inquiry`
  const inquiryBody = isWalkin.value
    ? { name: form.name, phone_number: form.phone, function_id: form.functionId, dates_of_function: getDateRange() }
    : { phone_number: form.phone, function_id: form.functionId, dates_of_function: getDateRange() }
  res = await authFetch(inquiryEndpoint, {
    method: 'POST',
    body: JSON.stringify(inquiryBody),
  })
}
      const data = await res.json()

// Handle 409 — already booked
if (res.status === 409) {
  inquiryWarning.value = data.detail
  leadId.value = null
  currentStep.value++
  return
}

// Handle 400 — date within 15 days or validation error
if (res.status === 400) {
  inquiryWarning.value = data.detail || 'This date is not available for online booking. Please call us.'
  leadId.value = null
  currentStep.value++
  return
}

if (data.status === 'warning') {
  inquiryWarning.value = data.message
  leadId.value = null
  currentStep.value++
  return
} else {
  inquiryWarning.value = null
  // For PUT (existing lead), leadId is already set — only update for POST
  if (!leadId.value) {
    leadId.value = data.lead_id ?? data.data?.lead_id ?? null
  }
  // Skip availability step, go directly to customize
  goToCustomize()
  return
}
    } catch {
      console.warn('Inquiry API unavailable, continuing offline')
      inquiryWarning.value = null
    } finally {
      stepLoading.value = false
    }
  }
  currentStep.value++
}

function goToReview() { currentStep.value = 4 }

async function goToCustomize() {
  if (days.value.length === 0) {
    const count = Math.min(calculatedDays.value, 10)
    for (let i = 0; i < count; i++) days.value.push(createDay())
  }
  try {
    const catRes = await authFetch(`${API_BASE}/api/catering/catalog`)
    const catData = await catRes.json()
    if (catData.data) {
      const newCatalog = {}
      catData.data
        .filter(item => meals.includes(item.course_category) && item.is_available)
        .forEach(item => {
          const cat = item.course_category
          const sub = item.sub_category || 'Main'
          if (!newCatalog[cat]) newCatalog[cat] = {}
          if (!newCatalog[cat][sub]) newCatalog[cat][sub] = []
          newCatalog[cat][sub].push({ id: item.id, name: item.item_name, price: item.price })
        })
      localCatalog.value = newCatalog
      console.log('Catalog refreshed:', JSON.stringify(Object.keys(newCatalog)))
      console.log('Breakfast Main items:', JSON.stringify(newCatalog['Breakfast']?.['Main']?.map(i => i.name)))
    }
  } catch { console.warn('Catalog refetch failed') }
  currentStep.value = 3
}
// ── Payload builder ────────────────────────────────────────
function buildItemsSummary() {
  return days.value.map((day, i) => {
    const label     = day.name || `Day ${i + 1}`
    const mealParts = meals.map(meal => {
      const names = (day.selectedItems[meal] || [])
        .map(id => allMealItems.value[id]?.name).filter(Boolean)
      return names.length ? `${meal}: ${names.join(', ')}` : null
    }).filter(Boolean)
    return `${label} (${day.guests || 0} guests) — ${mealParts.join(' | ') || 'No items'}`
  }).join(' || ')
}

function buildPayload(status) {
  return {
    customer:     form.name,
    phone:        form.phone,
    functionType: form.functionType,
    items:        buildItemsSummary(),
    days:         days.value.map(d => ({ name: d.name, guests: d.guests, selectedItems: { ...d.selectedItems } })),
    guests:       days.value.reduce((sum, d) => sum + (d.guests || 0), 0),
    startDate:    form.startDate,
    endDate:      form.endDate,
    numberOfDays: calculatedDays.value,
    amount:       grandTotal.value,
    status,
  }
}
function buildMenuData() {
  // Collect unique stalls/services across all days
  const allStalls = [...new Set(days.value.flatMap(d => d.selectedStalls || []))]
  const allServices = [...new Set(days.value.flatMap(d => d.selectedServices || []))]
  const allSeer = days.value.find(d => d.seerCount)?.seerCount || ''
  return {
    stalls:   allStalls.map(id => menuData.addOnStalls?.find(s => s.id === id)?.name || id),
    services: allServices.map(id => menuData.outsourcedServices?.find(s => s.id === id)?.name || id),
    seer:     allSeer,
    days: days.value.map(day => ({
  name:             day.name,
  comments:         day.comments,
  mealDetails:      day.mealDetails,
  selectedStalls:   day.selectedStalls || [],
  selectedServices: day.selectedServices || [],
  seerCount:        day.seerCount || '',
      selectedItems: Object.fromEntries(
        Object.entries(day.selectedItems).map(([meal, ids]) => [
          meal,
          ids.map(id => allMealItems.value[id]?.name || id)
        ])
      )
    }))
  }
}

// ── Save actions ───────────────────────────────────────────
async function confirmOrder() {
  // Find order in localStorage by backend ID or by phone+function match
  const localOrder = orders.value.find(o => 
    String(o.id) === String(editOrderId.value) ||
    (o.phone?.replace(/\s+/g, '') === form.phone?.replace(/\s+/g, '') &&
     o.functionType === form.functionType &&
     o.startDate === form.startDate)
  )
  const localId = localOrder?.id || editOrderId.value
  const status = (isAdmin && editOrderId.value)
    ? localOrder?.status || 'confirmed'
    : 'confirmed'
 if (!editOrderId.value || !hasExistingOrder.value) {
    try {
      console.log('grandTotal at submission:', grandTotal.value)
      console.log('advanceAmount:', advanceAmount.value)
      const submitEndpoint = isWalkin.value
        ? `${API_BASE}/api/catering/admin/submit-estimation`
        : `${API_BASE}/api/catering/submit-estimation`
      const submitRes = await authFetch(submitEndpoint, {
        method:  'POST',
        body:    JSON.stringify({
          lead_id: leadId.value, total_bill_amount: grandTotal.value,
          menu_data: buildMenuData(),
          payment_made: isWalkin.value ? walkinPaymentForm.amount_paid > 0 : isAdmin ? false : true,
          amount_paid: isWalkin.value ? walkinPaymentForm.amount_paid : isAdmin ? 0 : advanceAmount.value,
          payment_type: isWalkin.value ? walkinPaymentForm.payment_type : undefined,
        }),
      })
const submitData = await submitRes?.json()
console.log('Submit estimation response:', submitData)
    } catch { console.warn('Submit API unavailable') }
  }
  const payload = buildPayload(status)
editOrderId.value ? updateOrder(localId, payload) : addOrder(payload)

// Update menu on backend for both admin and customer edits
if (editOrderId.value && hasExistingOrder.value && !String(editOrderId.value).startsWith('SR')) {
  try {
    const menuPayload = {
      total_bill_amount: grandTotal.value,
      menu_data: buildMenuData()
    }
    const menuEndpoint = isAdmin
      ? `${API_BASE}/api/catering/leads/${editOrderId.value}/menu`
      : `${API_BASE}/api/catering/my-leads/${editOrderId.value}/menu`
    console.log('Sending menu update to:', menuEndpoint)
    const menuRes = await authFetch(menuEndpoint, {
      method: 'PUT',
      body: JSON.stringify(menuPayload)
    })
    console.log('Menu update response status:', menuRes?.status)
    const menuData = await menuRes?.json()
    console.log('Menu update response:', menuData)
  } catch (e) { console.warn('Menu update API unavailable', e) }
}

isDraft.value = false; orderPlaced.value = true
}

async function saveDraft() {
  const localOrder = orders.value.find(o => 
    String(o.id) === String(editOrderId.value) ||
    (o.phone?.replace(/\s+/g, '') === form.phone?.replace(/\s+/g, '') &&
     o.functionType === form.functionType &&
     o.startDate === form.startDate)
  )
  const localId = localOrder?.id || editOrderId.value

  if (!editOrderId.value || !hasExistingOrder.value) {
    try {
    const submitEndpoint = isWalkin.value
  ? `${API_BASE}/api/catering/admin/submit-estimation`
  : `${API_BASE}/api/catering/submit-estimation`
const submitRes = await authFetch(submitEndpoint, {
  method: 'POST',
  body: JSON.stringify({
    lead_id: leadId.value, total_bill_amount: grandTotal.value,
    menu_data: buildMenuData(), payment_made: false, amount_paid: 0,
  }),
})
const submitData = await submitRes?.json()
console.log('Draft submit response:', submitData)
    } catch { console.warn('Submit API unavailable') }
  }
const payload = buildPayload('draft')
editOrderId.value ? updateOrder(localId, payload) : addOrder(payload)

// Update menu on backend for both admin and customer edits
if (editOrderId.value && hasExistingOrder.value && !String(editOrderId.value).startsWith('SR')) {
  try {
    const menuEndpoint = isAdmin
      ? `${API_BASE}/api/catering/leads/${editOrderId.value}/menu`
      : `${API_BASE}/api/catering/my-leads/${editOrderId.value}/menu`
    await authFetch(menuEndpoint, {
      method: 'PUT',
      body: JSON.stringify({
        total_bill_amount: grandTotal.value,
        menu_data: buildMenuData()
      })
    })
  } catch (e) { console.warn('Menu update API unavailable', e) }
}

isDraft.value = true; orderPlaced.value = true
}

function resetForm() {
  Object.assign(form, { name: '', phone: '', functionType: '', functionId: null, startDate: '', endDate: '' })
  days.value = []; activeDay.value = 0; activeMeal.value = 'Breakfast'
  currentStep.value = 1; orderPlaced.value = false; isDraft.value = false
  editOrderId.value = null; leadId.value = null; inquiryWarning.value = null
  // Re-fill from session
  const session = JSON.parse(localStorage.getItem('sricaterers_session') || '{}')
  form.name  = session.name  || ''
  form.phone = session.phone || ''
}
function printEstimation() {
  const printContent = `
    <html>
    <head>
      <title>Estimation — ${form.name}</title>
      <style>
        body { font-family: Georgia, serif; padding: 30px; color: #1a1a1a; }
        h1 { font-size: 24px; margin-bottom: 4px; }
        p { font-size: 13px; color: #666; margin: 2px 0; }
        .section { margin-top: 20px; border: 1px solid #e8ddd0; border-radius: 8px; overflow: hidden; }
        .section-header { background: #f9f5f0; padding: 10px 16px; font-size: 13px; font-weight: bold; }
        .section-body { padding: 12px 16px; font-size: 12px; }
        .meal { margin-bottom: 8px; }
        .meal-name { color: #7a1c2e; font-weight: bold; }
        .row { display: flex; justify-content: space-between; font-size: 12px; margin: 4px 0; }
        .total { font-size: 16px; font-weight: bold; margin-top: 16px; }
        .divider { border-top: 1px solid #e8ddd0; margin: 12px 0; }
      </style>
    </head>
    <body>
      <h1>Sri Caterers — Estimation</h1>
      <p>Customer: <strong>${form.name}</strong> · ${form.phone}</p>
      <p>Function: ${form.functionType}</p>
      <p>Date: ${form.startDate}${form.endDate !== form.startDate ? ' → ' + form.endDate : ''}</p>
      
      ${days.value.map((day, i) => `
        <div class="section">
          <div class="section-header">${day.name || 'Day ' + (i + 1)}</div>
          <div class="section-body">
            ${meals.filter(meal => day.selectedItems?.[meal]?.length > 0).map(meal => `
              <div class="meal">
                <span class="meal-name">${meal}</span>
                ${day.mealDetails?.[meal]?.address ? ` · ${day.mealDetails[meal].address}` : ''}
                ${day.mealDetails?.[meal]?.time ? ` · ${day.mealDetails[meal].time}` : ''}
                ${day.mealDetails?.[meal]?.guests ? ` · ${day.mealDetails[meal].guests} guests` : ''}
                <br/>
                ${day.selectedItems[meal].map(id => allMealItems.value[id]?.name || id).join(', ')}
              </div>
            `).join('')}
            ${day.comments ? `<p style="font-style:italic;color:#888;">📝 ${day.comments}</p>` : ''}
          </div>
        </div>
      `).join('')}

      <div class="divider"></div>
      <div class="row"><span>Estimate Total</span><span>₹${grandTotal.value.toLocaleString('en-IN')}</span></div>
      ${walkinPaymentForm.amount_paid > 0 ? `
        <div class="row"><span>Amount Paid (${walkinPaymentForm.payment_type})</span><span>₹${walkinPaymentForm.amount_paid.toLocaleString('en-IN')}</span></div>
        <div class="row"><span>Remaining</span><span>₹${(grandTotal.value - walkinPaymentForm.amount_paid).toLocaleString('en-IN')}</span></div>
      ` : ''}
    </body>
    </html>
  `
  const printWindow = window.open('', '_blank')
  printWindow.document.write(printContent)
  printWindow.document.close()
  printWindow.focus()
  setTimeout(() => {
    printWindow.print()
    printWindow.close()
  }, 500)
}
</script>