<template>
  <div class="min-h-screen bg-[#f5f0e8]">

    <!-- Page Hero -->
    <div class="bg-[#7a1c2e] text-white py-12 px-6 text-center relative overflow-hidden">
      <div class="absolute inset-0 opacity-10"
        style="background-image: repeating-linear-gradient(45deg, #fff 0, #fff 1px, transparent 0, transparent 50%); background-size: 12px 12px;">
      </div>
      <div class="relative z-10">
        <p class="text-xs font-bold uppercase tracking-[0.25em] text-[#e8b86d] mb-2">Sri Caterers</p>
        <h1 class="text-4xl font-bold mb-2" style="font-family: 'Georgia', serif;">Our Menu</h1>
        <p class="text-white/70 text-sm max-w-md mx-auto">
          Authentic South Indian cuisine crafted with tradition. Browse our full menu and pricing.
        </p>
        <RouterLink to="/estimate"
          class="inline-flex items-center gap-2 mt-5 px-5 py-2.5 bg-white text-[#7a1c2e] text-sm
                 font-semibold rounded-lg hover:bg-[#f9f4ee] transition-colors shadow-sm">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
          </svg>
          Get Estimate for Your Event
        </RouterLink>
      </div>
    </div>

    <div class="max-w-5xl mx-auto px-6 py-10">

      <!-- Meal Category Tabs -->
      <div class="flex gap-2 flex-wrap mb-8 justify-center">
        <button
          v-for="cat in categories"
          :key="cat.key"
          @click="activeCategory = cat.key"
          :class="activeCategory === cat.key
            ? 'bg-[#7a1c2e] text-white shadow-sm'
            : 'bg-white text-[#555] border border-[#e8ddd0] hover:border-[#7a1c2e]/30 hover:text-[#7a1c2e]'"
          class="flex items-center gap-2 px-5 py-2.5 rounded-full text-sm font-medium transition-all duration-200">
          <span>{{ cat.icon }}</span>
          {{ cat.label }}
        </button>
      </div>

      <!-- Catering Meal Sections -->
      <div v-if="activeCategory !== 'addons'">
        <div v-for="meal in visibleMeals" :key="meal" class="mb-8">
          <div class="bg-white rounded-2xl border border-[#e8ddd0] overflow-hidden shadow-sm">

            <!-- Meal Header -->
            <div class="px-6 py-4 border-b border-[#f0e8de] flex items-center justify-between bg-[#faf6f0]">
              <div class="flex items-center gap-3">
                <span class="text-xl">{{ mealIcons[meal] }}</span>
                <h2 class="font-bold text-[#1a1a1a] text-lg" style="font-family: 'Georgia', serif;">{{ meal }}</h2>
              </div>
              <span class="text-xs text-[#aaa] font-medium">Price per plate</span>
            </div>

            <!-- Main Items -->
            <div class="px-6 pt-4 pb-2">
              <p class="text-xs font-bold uppercase tracking-wider text-[#aaa] mb-3">Main Items</p>
              <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
                <div v-for="item in menuData.menuData[meal].mainItems" :key="item.id"
                  class="flex items-center justify-between px-3 py-2.5 rounded-lg bg-[#faf6f0]
                         border border-[#f0e8de] hover:border-[#7a1c2e]/20 transition-colors group">
                  <span class="text-sm text-[#333] font-medium">{{ item.name }}</span>
                  <span class="text-xs font-bold text-[#7a1c2e] ml-2 flex-shrink-0">₹{{ item.pricePerPlate }}</span>
                </div>
              </div>
            </div>

            <!-- Accompaniments -->
            <div class="px-6 pt-3 pb-5">
              <p class="text-xs font-bold uppercase tracking-wider text-[#aaa] mb-3">Accompaniments</p>
              <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
                <div v-for="item in menuData.menuData[meal].accompaniments" :key="item.id"
                  class="flex items-center justify-between px-3 py-2.5 rounded-lg bg-[#f5f0e8]
                         border border-[#ece4d8] hover:border-[#7a1c2e]/20 transition-colors">
                  <span class="text-sm text-[#555]">{{ item.name }}</span>
                  <span class="text-xs font-bold text-[#c47a1e] ml-2 flex-shrink-0">₹{{ item.pricePerPlate }}</span>
                </div>
              </div>
            </div>

          </div>
        </div>
      </div>

      <!-- Add-ons & Extras -->
      <div v-if="activeCategory === 'addons'">

        <!-- Add-on Stalls -->
        <div class="bg-white rounded-2xl border border-[#e8ddd0] overflow-hidden shadow-sm mb-6">
          <div class="px-6 py-4 border-b border-[#f0e8de] bg-[#faf6f0]">
            <h2 class="font-bold text-[#1a1a1a] text-lg flex items-center gap-2" style="font-family: 'Georgia', serif;">
              🎪 Add-on Stalls
            </h2>
            <p class="text-xs text-[#aaa] mt-0.5">Fixed price per stall for the event</p>
          </div>
          <div class="p-6 grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div v-for="stall in menuData.addOnStalls" :key="stall.id"
              class="flex items-center justify-between px-4 py-3 rounded-xl bg-[#faf6f0]
                     border border-[#f0e8de] hover:border-[#7a1c2e]/20 transition-colors">
              <span class="text-sm font-medium text-[#333]">{{ stall.name }}</span>
              <span class="text-sm font-bold text-[#7a1c2e]">₹{{ stall.price.toLocaleString('en-IN') }}</span>
            </div>
          </div>
        </div>

        <!-- Outsourced Services -->
        <div class="bg-white rounded-2xl border border-[#e8ddd0] overflow-hidden shadow-sm">
          <div class="px-6 py-4 border-b border-[#f0e8de] bg-[#faf6f0]">
            <h2 class="font-bold text-[#1a1a1a] text-lg flex items-center gap-2" style="font-family: 'Georgia', serif;">
              🤝 Outsourced Services
            </h2>
            <p class="text-xs text-[#aaa] mt-0.5">Quoted separately on request</p>
          </div>
          <div class="p-6 grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div v-for="svc in menuData.outsourcedServices" :key="svc.id"
              class="px-4 py-3 rounded-xl bg-[#faf6f0] border border-[#f0e8de] text-center">
              <p class="text-sm font-medium text-[#333]">{{ svc.name }}</p>
              <p class="text-xs text-[#aaa] mt-1">{{ svc.note }}</p>
            </div>
          </div>
        </div>

      </div>

      <!-- CTA -->
      <div class="mt-10 bg-[#7a1c2e] rounded-2xl p-8 text-center text-white relative overflow-hidden">
        <div class="absolute inset-0 opacity-10"
          style="background-image: repeating-linear-gradient(45deg, #fff 0, #fff 1px, transparent 0, transparent 50%); background-size: 12px 12px;">
        </div>
        <div class="relative z-10">
          <h3 class="text-xl font-bold mb-2" style="font-family: 'Georgia', serif;">Ready to Plan Your Event?</h3>
          <p class="text-white/70 text-sm mb-5">Get a custom estimate with your preferred menu items in minutes.</p>
          <RouterLink to="/estimate"
            class="inline-flex items-center gap-2 px-6 py-3 bg-white text-[#7a1c2e] font-semibold
                   rounded-lg hover:bg-[#f9f4ee] transition-colors text-sm shadow-sm">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
            Get Catering Estimate
          </RouterLink>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import menuData from '../data/data.json'

const activeCategory = ref('all')

const categories = [
  { key: 'all', label: 'All Meals', icon: '🍽️' },
  { key: 'breakfast', label: 'Breakfast', icon: '🌅' },
  { key: 'lunch', label: 'Lunch', icon: '☀️' },
  { key: 'tiffin', label: 'Tiffin', icon: '🫙' },
  { key: 'dinner', label: 'Dinner', icon: '🌙' },
  { key: 'addons', label: 'Add-ons & Extras', icon: '✨' },
]

const mealIcons = {
  Breakfast: '🌅',
  Lunch: '☀️',
  Tiffin: '🫙',
  Dinner: '🌙',
}

const visibleMeals = computed(() => {
  const all = ['Breakfast', 'Lunch', 'Tiffin', 'Dinner']
  if (activeCategory.value === 'all') return all
  const map = { breakfast: 'Breakfast', lunch: 'Lunch', tiffin: 'Tiffin', dinner: 'Dinner' }
  return map[activeCategory.value] ? [map[activeCategory.value]] : []
})
</script>