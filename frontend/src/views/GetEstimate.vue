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

        <!-- STEP 1: Phone + OTP flow -->
        <div v-if="currentStep === 1">

          <!-- Sub-step A: Enter Phone -->
          <div v-if="otpSubStep === 'phone'">
            <h2 class="text-xl font-bold text-[#1a1a1a] mb-2" style="font-family: 'Georgia', serif;">Enter Your Phone Number</h2>
            <p class="text-sm text-[#888] mb-6">We'll send you a one-time password (OTP) to verify your number.</p>
            <div class="space-y-4">
              <div>
                <label class="block text-sm font-medium text-[#444] mb-1.5">Phone Number</label>
                <input v-model="form.phone" type="tel" placeholder="e.g. +91 98765 43210"
                  class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                         focus:outline-none focus:border-[#7a1c2e] focus:ring-2 focus:ring-[#7a1c2e]/10 transition-all" />
              </div>
              <p class="text-xs text-[#aaa]">
                By continuing, you agree to our
                <a href="#" class="text-[#7a1c2e] underline">Terms &amp; Conditions</a>.
              </p>
              <p v-if="stepError" class="text-red-500 text-sm">{{ stepError }}</p>
              <button @click="sendOtp" :disabled="otpLoading"
                class="w-full py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                       rounded-lg hover:shadow-md transition-all duration-200 text-sm disabled:opacity-60 flex items-center justify-center gap-2">
                <svg v-if="otpLoading" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
                </svg>
                {{ otpLoading ? 'Sending OTP...' : 'Send OTP' }}
              </button>
            </div>
          </div>

          <!-- Sub-step B: Verify OTP -->
          <div v-if="otpSubStep === 'verify'">
            <h2 class="text-xl font-bold text-[#1a1a1a] mb-2" style="font-family: 'Georgia', serif;">Verify OTP</h2>
            <p class="text-sm text-[#888] mb-1">OTP sent to <strong class="text-[#333]">{{ form.phone }}</strong></p>
            <p class="text-xs text-[#aaa] mb-6">
              (Demo: use <strong class="text-[#7a1c2e]">123456</strong> as OTP)
            </p>
            <div class="space-y-4">
              <div class="flex gap-3 justify-center mb-2">
                <input
                  v-for="(_, i) in otpDigits" :key="i"
                  :ref="el => otpRefs[i] = el"
                  v-model="otpDigits[i]"
                  @input="onOtpInput(i)"
                  @keydown.backspace="onOtpBackspace(i)"
                  type="text" inputmode="numeric" maxlength="1"
                  :class="[
                    'w-12 h-12 text-center text-xl font-bold rounded-lg border-2 transition-all duration-150 focus:outline-none',
                    otpError ? 'border-red-400 bg-red-50' : 'border-[#ddd] bg-[#fafafa] focus:border-[#7a1c2e] focus:ring-2 focus:ring-[#7a1c2e]/10'
                  ]" />
              </div>
              <p v-if="stepError" class="text-red-500 text-sm text-center">{{ stepError }}</p>
              <button @click="verifyOtp" :disabled="otpLoading"
                class="w-full py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                       rounded-lg hover:shadow-md transition-all duration-200 text-sm disabled:opacity-60 flex items-center justify-center gap-2">
                <svg v-if="otpLoading" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
                </svg>
                {{ otpLoading ? 'Verifying...' : 'Verify OTP' }}
              </button>
              <button @click="otpSubStep = 'phone'; stepError = ''; otpDigits.fill('')"
                class="w-full py-2 text-sm text-[#888] hover:text-[#555] transition-colors">
                ← Change number
              </button>
              <p class="text-center text-xs text-[#aaa]">
                Didn't receive?
                <button v-if="resendTimer === 0" @click="sendOtp" class="text-[#7a1c2e] underline">Resend OTP</button>
                <span v-else class="text-[#999]">Resend in {{ resendTimer }}s</span>
              </p>
            </div>
          </div>

          <!-- Sub-step C: New user — collect name -->
          <div v-if="otpSubStep === 'newuser'">
            <div class="flex items-center gap-3 mb-5">
              <div class="w-10 h-10 rounded-full bg-green-100 flex items-center justify-center flex-shrink-0">
                <svg class="w-5 h-5 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7" />
                </svg>
              </div>
              <div>
                <p class="text-sm font-semibold text-[#333]">Phone verified!</p>
                <p class="text-xs text-[#888]">Looks like you're new here. Tell us your name to continue.</p>
              </div>
            </div>
            <div class="space-y-4">
              <div>
                <label class="block text-sm font-medium text-[#444] mb-1.5">Full Name</label>
                <input v-model="form.name" type="text" placeholder="e.g. Ravi Kumar"
                  class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                         focus:outline-none focus:border-[#7a1c2e] focus:ring-2 focus:ring-[#7a1c2e]/10 transition-all" />
              </div>
              <p v-if="stepError" class="text-red-500 text-sm">{{ stepError }}</p>
              <button @click="completeNewUser"
                class="w-full py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                       rounded-lg hover:shadow-md transition-all duration-200 text-sm">
                Continue
              </button>
            </div>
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
                <option v-for="fn in functionsList" :key="fn.id"
                  :value="fn.function_name"
                  @click="form.functionId = fn.id">
                  {{ fn.function_name }}
                </option>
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

        <!-- STEP 3: Date Range -->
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
            <div v-if="form.startDate && form.endDate"
              class="bg-[#f9f5f0] border border-[#e8ddd0] rounded-lg px-4 py-3 flex items-center justify-between">
              <span class="text-sm text-[#555]">Number of Days</span>
              <span class="text-sm font-bold text-[#7a1c2e]">{{ calculatedDays }} day{{ calculatedDays !== 1 ? 's' : '' }}</span>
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

  <!-- Not Available — within 15 days or warning from backend -->
  <div v-if="inquiryWarning">
    <div class="w-16 h-16 rounded-full bg-amber-100 flex items-center justify-center mx-auto mb-5">
      <svg class="w-8 h-8 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5"
          d="M12 9v2m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z" />
      </svg>
    </div>
    <h2 class="text-2xl font-bold text-[#1a1a1a] mb-3" style="font-family: 'Georgia', serif;">
      Unavailable for Online Booking
    </h2>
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
    <button @click="currentStep = 3"
      class="text-sm text-[#888] hover:text-[#555] transition-colors mt-2">
      ← Try different dates
    </button>
  </div>

  <!-- Available -->
  <div v-else>
    <div class="w-16 h-16 rounded-full bg-[#fdf3dc] flex items-center justify-center mx-auto mb-5">
      <svg class="w-8 h-8 text-[#c47a1e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7" />
      </svg>
    </div>
    <h2 class="text-2xl font-bold text-[#1a1a1a] mb-2" style="font-family: 'Georgia', serif;">We're Available!</h2>
    <p class="text-[#777] text-sm mb-2">
      Great news — we can serve your <strong class="text-[#1a1a1a]">{{ form.functionType }}</strong> on your selected date(s).
    </p>
    <p class="text-[#777] text-sm mb-8">
      You have <strong class="text-[#1a1a1a]">{{ calculatedDays }} day{{ calculatedDays !== 1 ? 's' : '' }}</strong> to plan.
    </p>
    <button @click="goToCustomize"
      class="px-8 py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
             rounded-lg hover:shadow-md transition-all duration-200 text-sm">
      Customize Your Menu
    </button>
  </div>

</div>

        <!-- STEP 5: Customize Menu — Day-wise -->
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

          <!-- Day Tabs -->
          <div class="flex gap-1 mb-6 bg-[#f5f0e8] p-1 rounded-lg overflow-x-auto">
            <button v-for="(day, i) in days" :key="i" @click="activeDay = i"
              :class="activeDay === i ? 'bg-white text-[#7a1c2e] shadow-sm font-semibold' : 'text-[#888] hover:text-[#555]'"
              class="flex-shrink-0 px-3 py-2 rounded-md text-sm font-medium transition-all duration-150 whitespace-nowrap">
              {{ day.name || `Day ${i + 1}` }}
            </button>
          </div>

          <!-- Day Details -->
          <div class="bg-[#f9f5f0] border border-[#e8ddd0] rounded-xl p-4 mb-5">
            <div class="grid grid-cols-2 gap-3">
              <div>
                <label class="block text-xs font-medium text-[#444] mb-1">Day Name <span class="text-[#aaa]">(optional)</span></label>
                <input v-model="days[activeDay].name" type="text" placeholder="e.g. Haldi, Sangeet"
                  class="w-full px-3 py-2 rounded-lg border border-[#ddd] bg-white text-sm text-[#333]
                         focus:outline-none focus:border-[#7a1c2e]" />
              </div>
              <div>
                <label class="block text-xs font-medium text-[#444] mb-1">Guests for this day</label>
                <input v-model.number="days[activeDay].guests" type="number" placeholder="e.g. 100" min="1"
                  class="w-full px-3 py-2 rounded-lg border border-[#ddd] bg-white text-sm text-[#333]
                         focus:outline-none focus:border-[#7a1c2e]" />
              </div>
            </div>
          </div>

          <!-- Meal Tabs -->
          <div class="flex gap-1 mb-5 bg-[#f5f0e8] p-1 rounded-lg">
            <button v-for="meal in meals" :key="meal" @click="activeMeal = meal"
              :class="activeMeal === meal ? 'bg-white text-[#7a1c2e] shadow-sm font-semibold' : 'text-[#888] hover:text-[#555]'"
              class="flex-1 py-2 rounded-md text-sm font-medium transition-all duration-150">
              {{ meal }}
            </button>
          </div>

          <!-- Main Items -->
          <div class="mb-5">
            <h3 class="text-sm font-semibold text-[#444] uppercase tracking-wide mb-3">Main Items</h3>
            <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
              <label v-for="item in currentMealData.mainItems" :key="item.id"
                :class="isDayMealSelected(item.id) ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e0d8d0] bg-white'"
                class="flex items-center gap-2 px-3 py-2.5 rounded-lg border cursor-pointer
                       hover:border-[#7a1c2e]/50 transition-all duration-150">
                <input type="checkbox" :value="item.id" v-model="days[activeDay].selectedItems[activeMeal]"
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
                :class="isDayMealSelected(item.id) ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e0d8d0] bg-white'"
                class="flex items-center gap-2 px-3 py-2.5 rounded-lg border cursor-pointer
                       hover:border-[#7a1c2e]/50 transition-all duration-150">
                <input type="checkbox" :value="item.id" v-model="days[activeDay].selectedItems[activeMeal]"
                  class="accent-[#7a1c2e] w-4 h-4 flex-shrink-0" />
                <span class="text-[#333] text-xs">{{ item.name }}</span>
              </label>
            </div>
          </div>

          <!-- Day Cost Breakdown -->
          <div v-if="dayMealSubtotal > 0" class="bg-[#f9f5f0] border border-[#e8ddd0] rounded-lg p-4 mb-5">
            <p class="text-sm font-semibold text-[#333] mb-1">{{ activeMeal }} — {{ days[activeDay].name || `Day ${activeDay + 1}` }}</p>
            <p class="text-xs text-[#777]">Per plate: ₹{{ dayPerPlate }} × {{ days[activeDay].guests || 0 }} guests</p>
            <p class="text-sm font-bold text-[#7a1c2e] mt-1">Subtotal: ₹{{ dayMealSubtotal.toLocaleString('en-IN') }}</p>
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
                  <input type="checkbox" :value="stall.id" v-model="selectedStalls" class="accent-[#7a1c2e] w-4 h-4" />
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
            <h3 class="text-sm font-semibold text-[#444] uppercase tracking-wide mb-3">
              Outsourced Services <span class="text-[#aaa] font-normal">(Request Only)</span>
            </h3>
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
              <label v-for="svc in menuData.outsourcedServices" :key="svc.id"
                :class="selectedServices.includes(svc.id) ? 'border-[#7a1c2e] bg-[#fdf8f5]' : 'border-[#e0d8d0] bg-white'"
                class="flex items-start gap-2 px-3 py-2.5 rounded-lg border cursor-pointer
                       hover:border-[#7a1c2e]/50 transition-all duration-150">
                <input type="checkbox" :value="svc.id" v-model="selectedServices" class="accent-[#7a1c2e] w-4 h-4 mt-0.5" />
                <div>
                  <p class="text-xs font-medium text-[#333]">{{ svc.name }}</p>
                  <p class="text-[10px] text-[#aaa]">{{ svc.note }}</p>
                </div>
              </label>
            </div>
          </div>

          <button @click="goToReview"
            class="w-full py-3.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                   rounded-lg hover:shadow-lg transition-all duration-200 text-sm tracking-wide">
            Review &amp; Confirm — ₹{{ grandTotal.toLocaleString('en-IN') }}
          </button>
        </div>

        <!-- STEP 6: Review & Confirmation -->
        <div v-if="currentStep === 6 && !orderPlaced">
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
            <div v-for="(day, i) in days" :key="i" class="text-sm">
              <p class="font-semibold text-[#555]">{{ day.name || `Day ${i + 1}` }} — {{ day.guests || 0 }} guests</p>
              <p class="text-xs text-[#aaa]">₹{{ dayTotal(i).toLocaleString('en-IN') }}</p>
            </div>
            <div class="h-px bg-[#e8ddd0]"></div>
            <div class="flex justify-between text-sm">
              <span class="text-[#777]">Estimate Total</span>
              <span class="font-bold text-[#1a1a1a]">₹{{ grandTotal.toLocaleString('en-IN') }}</span>
            </div>
          </div>

          <!-- Hide advance section when admin is editing -->
          <div v-if="!(isAdmin && editOrderId)"
            class="bg-[#7a1c2e]/5 border border-[#7a1c2e]/20 rounded-xl p-5 mb-6">
            <p class="text-sm font-semibold text-[#7a1c2e] mb-1">Advance Payment (20%)</p>
            <p class="text-2xl font-bold text-[#7a1c2e]" style="font-family: 'Georgia', serif;">
              ₹{{ advanceAmount.toLocaleString('en-IN') }}
            </p>
            <p class="text-xs text-[#999] mt-1">Remaining ₹{{ remainingAmount.toLocaleString('en-IN') }} to be paid on the event day.</p>
          </div>

          <div class="space-y-3">
            <!-- Admin editing → Save Changes only -->
            <button v-if="isAdmin && editOrderId" @click="confirmOrder"
              class="w-full py-3.5 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                     rounded-lg hover:shadow-lg transition-all duration-200 text-sm flex items-center justify-center gap-2">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
              </svg>
              Save Changes
            </button>

            <!-- Customer → original two buttons -->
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

        <!-- ORDER PLACED / DRAFT SAVED / ADMIN SAVED -->
        <div v-if="orderPlaced" class="text-center py-6">
          <div class="w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-5 text-3xl"
            :class="isAdmin && editOrderId ? 'bg-blue-50' : isDraft ? 'bg-[#f5f0e8]' : 'bg-[#fdf3dc]'">
            {{ isAdmin && editOrderId ? '✅' : isDraft ? '📋' : '🎉' }}
          </div>
          <h2 class="text-2xl font-bold text-[#1a1a1a] mb-2" style="font-family: 'Georgia', serif;">
            {{ isAdmin && editOrderId ? 'Changes Saved!' : isDraft ? 'Draft Saved!' : 'Order Confirmed!' }}
          </h2>
          <p class="text-[#777] text-sm mb-1">
            {{ isAdmin && editOrderId
              ? 'The order has been updated successfully.'
              : isDraft ? 'Your estimate has been saved as a draft.'
              : 'Your order has been placed successfully.' }}
          </p>
          <p v-if="!isDraft && !(isAdmin && editOrderId)" class="text-[#777] text-sm mb-1">
            Advance paid: <strong class="text-[#7a1c2e]">₹{{ advanceAmount.toLocaleString('en-IN') }}</strong>
          </p>
          <p class="text-[#999] text-sm mb-8">
            {{ isAdmin && editOrderId
              ? 'The customer will see the updated menu in their orders.'
              : isDraft ? 'You can complete your order anytime from My Orders.'
              : `Our team will contact you at ${form.phone} shortly.` }}
          </p>
          <div class="flex flex-col sm:flex-row gap-3 justify-center">
            <RouterLink :to="isAdmin ? '/admin/dashboard' : '/my-orders'"
              class="px-6 py-2.5 bg-[#7a1c2e] text-white font-semibold rounded-lg text-sm hover:bg-[#8f2035] transition-colors">
              {{ isAdmin ? 'Back to Dashboard' : 'View My Orders' }}
            </RouterLink>
            <button v-if="!isAdmin" @click="resetForm"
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
import { ref, computed, reactive, watch, onMounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import menuData from '../data/data.json'
import { useOrders } from '../composables/useOrders'

const route = useRoute()
const { addOrder, orders, updateOrder } = useOrders()

const API_BASE  = 'http://127.0.0.1:8000'
const USERS_KEY = 'sricaterers_users'

const isAdmin = (() => {
  if (localStorage.getItem('adminAuth')) return true
  try { return JSON.parse(localStorage.getItem('sricaterers_session') || '{}').role === 'admin' }
  catch { return false }
})()

const steps = [
  { key: 'contact',      label: 'Contact'      },
  { key: 'function',     label: 'Function'     },
  { key: 'dates',        label: 'Dates & Days' },
  { key: 'availability', label: 'Availability' },
  { key: 'customize',    label: 'Customize'    },
  { key: 'confirm',      label: 'Confirm'      },
]

const meals        = ['Breakfast', 'Lunch', 'Tiffin', 'Dinner']
const currentStep  = ref(1)
const stepError    = ref('')
const orderPlaced  = ref(false)
const isDraft      = ref(false)
const activeMeal   = ref('Breakfast')
const activeDay    = ref(0)
const seerCount    = ref('')
const selectedStalls   = ref([])
const selectedServices = ref([])
const editOrderId  = ref(null)

// ── API state ──────────────────────────────────────────────
const functionsList = ref([])   // from GET /api/catering/functions
const leadId        = ref(null) // from POST /api/catering/inquiry
const inquiryWarning = ref(null)
// ── OTP state ──────────────────────────────────────────────
const otpSubStep  = ref('phone')
const otpLoading  = ref(false)
const otpError    = ref(false)
const otpDigits   = ref(['', '', '', '', '', ''])
const otpRefs     = ref([])
const resendTimer = ref(0)
let resendInterval = null

const form = reactive({
  name: '', phone: '', functionType: '', functionId: null, startDate: '', endDate: '',
})

// ── On mount ───────────────────────────────────────────────
onMounted(async () => {
  // 1. Load function types from backend
  try {
    const res  = await fetch(`${API_BASE}/api/catering/functions`)
    const data = await res.json()
    functionsList.value = data.data || []
  } catch {
    // Fallback to data.json if backend unreachable
    functionsList.value = (menuData.functionTypes || []).map((name, i) => ({
      id: i + 1, function_name: name
    }))
  }

  // 2. Edit mode — prefill form if ?edit=orderId in URL
  const editId = route.query.edit
  console.log('editId:', editId)
  if (!editId) return

  const order = orders.value.find(o => o.id === editId)
  console.log('order found:', order)
  if (!order) return


  editOrderId.value = editId
  isRestoring.value = true

  form.name         = order.customer     || ''
  form.phone        = order.phone        || ''
  form.functionType = order.functionType || ''
  form.startDate    = order.startDate    || ''
  form.endDate      = order.endDate      || ''

  if (order.days && order.days.length > 0) {
    days.value = order.days.map(d => ({
      name:   d.name   || '',
      guests: d.guests || null,
      selectedItems: {
        Breakfast: [...(d.selectedItems?.Breakfast || [])],
        Lunch:     [...(d.selectedItems?.Lunch     || [])],
        Tiffin:    [...(d.selectedItems?.Tiffin    || [])],
        Dinner:    [...(d.selectedItems?.Dinner    || [])],
      },
    }))
  } else {
    // Order has no day data — create one empty day as fallback
    days.value = [{ name: '', guests: order.guests || null, selectedItems: { Breakfast: [], Lunch: [], Tiffin: [], Dinner: [] } }]
  }

  await nextTick()
  isRestoring.value = false
  currentStep.value = 5
})

// ── OTP — real backend calls ───────────────────────────────
function startResendTimer() {
  resendTimer.value = 30
  clearInterval(resendInterval)
  resendInterval = setInterval(() => {
    resendTimer.value--
    if (resendTimer.value <= 0) clearInterval(resendInterval)
  }, 1000)
}

async function sendOtp() {
  stepError.value = ''
  if (!form.phone.trim()) { stepError.value = 'Please enter your phone number.'; return }
  otpLoading.value = true
  otpDigits.value  = ['', '', '', '', '', '']
  otpError.value   = false
  try {
    const res = await fetch(`${API_BASE}/api/auth/login`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ phone_number: form.phone }),
    })
    if (!res.ok) throw new Error('Failed')
    otpSubStep.value = 'verify'
    startResendTimer()
    setTimeout(() => otpRefs.value[0]?.focus(), 100)
  } catch {
    stepError.value = 'Could not send OTP. Please try again.'
  } finally {
    otpLoading.value = false
  }
}

function onOtpInput(i) {
  otpError.value  = false
  stepError.value = ''
  if (otpDigits.value[i] && i < 5) setTimeout(() => otpRefs.value[i + 1]?.focus(), 10)
  if (otpDigits.value.every(d => d !== '')) verifyOtp()
}

function onOtpBackspace(i) {
  if (!otpDigits.value[i] && i > 0) {
    otpDigits.value[i - 1] = ''
    setTimeout(() => otpRefs.value[i - 1]?.focus(), 10)
  }
}

async function verifyOtp() {
  const entered = otpDigits.value.join('')
  if (entered.length < 6) { stepError.value = 'Please enter the 6-digit OTP.'; return }
  otpLoading.value = true
  stepError.value  = ''
  try {
    const res = await fetch(`${API_BASE}/api/auth/verify-otp`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ phone_number: form.phone, otp: entered }),
    })
    if (!res.ok) {
      otpError.value  = true
      stepError.value = 'Incorrect OTP. Please try again.'
      otpDigits.value = ['', '', '', '', '', '']
      setTimeout(() => otpRefs.value[0]?.focus(), 100)
      return
    }
    // Check if existing user in localStorage
    const users      = JSON.parse(localStorage.getItem(USERS_KEY) || '[]')
    const cleanPhone = form.phone.replace(/\s+/g, '')
    const existing   = users.find(u => u.phone.replace(/\s+/g, '') === cleanPhone)
    if (existing) {
      form.name = existing.name
      currentStep.value = 2
    } else {
      otpSubStep.value = 'newuser'
    }
  } catch {
    stepError.value = 'Verification failed. Please try again.'
  } finally {
    otpLoading.value = false
  }
}

async function completeNewUser() {
  if (!form.name.trim()) { stepError.value = 'Please enter your full name.'; return }
  try {
    await fetch(`${API_BASE}/api/auth/update-profile`, {
      method:  'PUT',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ phone_number: form.phone, name: form.name }),
    })
  } catch { /* continue even if fails */ }
  const users = JSON.parse(localStorage.getItem(USERS_KEY) || '[]')
  users.push({ name: form.name, phone: form.phone })
  localStorage.setItem(USERS_KEY, JSON.stringify(users))
  currentStep.value = 2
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
  return { name: '', guests: null, selectedItems: { Breakfast: [], Lunch: [], Tiffin: [], Dinner: [] } }
}

watch(calculatedDays, (n) => {
  if (isRestoring.value) return
  const count   = Math.min(n, 10)
  const current = days.value.length
  if (count > current) for (let i = current; i < count; i++) days.value.push(createDay())
  else days.value = days.value.slice(0, count)
  if (activeDay.value >= count) activeDay.value = 0
})

// ── Menu helpers ───────────────────────────────────────────
const currentMealData = computed(() => menuData.menuData[activeMeal.value])

const allMealItems = computed(() => {
  const all = {}
  meals.forEach(meal => {
    const data = menuData.menuData[meal]
    ;[...data.mainItems, ...data.accompaniments].forEach(item => { all[item.id] = item })
  })
  return all
})

function isDayMealSelected(id) {
  return days.value[activeDay.value]?.selectedItems[activeMeal.value]?.includes(id) || false
}

const dayPerPlate = computed(() => {
  const day = days.value[activeDay.value]
  if (!day) return 0
  return (day.selectedItems[activeMeal.value] || [])
    .map(id => allMealItems.value[id]).filter(Boolean)
    .reduce((sum, item) => sum + item.pricePerPlate, 0)
})

const dayMealSubtotal = computed(() =>
  dayPerPlate.value * (days.value[activeDay.value]?.guests || 0)
)

function dayTotal(dayIndex) {
  const day = days.value[dayIndex]
  if (!day) return 0
  return meals.reduce((sum, meal) => {
    const pp = (day.selectedItems[meal] || [])
      .map(id => allMealItems.value[id]).filter(Boolean)
      .reduce((s, item) => s + item.pricePerPlate, 0)
    return sum + pp * (day.guests || 0)
  }, 0)
}

const grandTotal = computed(() => {
  let total = days.value.reduce((sum, _, i) => sum + dayTotal(i), 0)
  selectedStalls.value.forEach(id => {
    const stall = menuData.addOnStalls.find(s => s.id === id)
    if (stall) total += stall.price
  })
  return total
})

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
  if (currentStep.value === 2) {
    if (!form.functionType) { stepError.value = 'Please select a function type.'; return }
    // Store functionId from selected function
    const match = functionsList.value.find(f => f.function_name === form.functionType)
    if (match) form.functionId = match.id
  }
  if (currentStep.value === 3) {
    if (!form.startDate || !form.endDate) {
      stepError.value = 'Please fill in both start and end dates.'; return
    }
    // Call inquiry API to check availability and get lead_id
    try {
      const res  = await fetch(`${API_BASE}/api/catering/inquiry`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({
          phone_number:      form.phone,
          function_id:       form.functionId,
          dates_of_function: getDateRange(),
        }),
      })
      const data = await res.json()
if (data.status === 'warning') {
  inquiryWarning.value = data.message
  leadId.value = null
} else {
  inquiryWarning.value = null
  leadId.value = data.lead_id ?? data.data?.lead_id ?? null
}
    } catch {
      console.warn('Inquiry API unavailable, continuing offline')
    }
  }
  currentStep.value++
}

function goToReview() { currentStep.value = 6 }

function goToCustomize() {
  if (days.value.length === 0) {
    const count = Math.min(calculatedDays.value, 10)
    for (let i = 0; i < count; i++) days.value.push(createDay())
  }
  currentStep.value = 5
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
    days:         days.value.map(d => ({
      name: d.name, guests: d.guests,
      selectedItems: { ...d.selectedItems },
    })),
    guests:       days.value.reduce((sum, d) => sum + (d.guests || 0), 0),
    startDate:    form.startDate,
    endDate:      form.endDate,
    numberOfDays: calculatedDays.value,
    amount:       grandTotal.value,
    status,
  }
}

// ── Save actions ───────────────────────────────────────────
async function confirmOrder() {
  const status = (isAdmin && editOrderId.value)
    ? orders.value.find(o => o.id === editOrderId.value)?.status || 'confirmed'
    : 'confirmed'
  if (!editOrderId.value) {
    try {
      await fetch(`${API_BASE}/api/catering/submit-estimation`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({
          lead_id:           leadId.value,
          total_bill_amount: grandTotal.value,
          menu_data:         { days: days.value },
          payment_made:      true,
          amount_paid:       advanceAmount.value,
        }),
      })
    } catch { console.warn('Submit API unavailable, saving locally') }
  }
  const payload = buildPayload(status)
  editOrderId.value ? updateOrder(editOrderId.value, payload) : addOrder(payload)
  isDraft.value = false; orderPlaced.value = true
}

async function saveDraft() {
  if (!editOrderId.value) {
    try {
      await fetch(`${API_BASE}/api/catering/submit-estimation`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({
          lead_id:           leadId.value,
          total_bill_amount: grandTotal.value,
          menu_data:         { days: days.value },
          payment_made:      false,
          amount_paid:       0,
        }),
      })
    } catch { console.warn('Submit API unavailable, saving locally') }
  }
  const payload = buildPayload('draft')
  editOrderId.value ? updateOrder(editOrderId.value, payload) : addOrder(payload)
  isDraft.value = true; orderPlaced.value = true
}

function resetForm() {
  Object.assign(form, { name: '', phone: '', functionType: '', functionId: null, startDate: '', endDate: '' })
  days.value = []; selectedStalls.value = []; selectedServices.value = []
  seerCount.value = ''; activeDay.value = 0; activeMeal.value = 'Breakfast'
  currentStep.value = 1; otpSubStep.value = 'phone'
  otpDigits.value = ['', '', '', '', '', '']; otpError.value = false
  orderPlaced.value = false; isDraft.value = false
  editOrderId.value = null; leadId.value = null
  inquiryWarning.value = null
}
</script>