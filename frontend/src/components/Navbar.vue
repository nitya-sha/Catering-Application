<template>
  <nav class="bg-white border-b border-[#e8ddd0] sticky top-0 z-50 shadow-sm">
    <div class="max-w-7xl mx-auto px-6">
      <div class="flex items-center justify-between h-16">

        <!-- Logo -->
        <RouterLink to="/" class="flex items-center gap-3 group">
          <div class="w-10 h-10 rounded-full bg-[#7a1c2e] flex items-center justify-center shadow-sm
                      group-hover:scale-105 transition-transform duration-200">
            <span class="text-white text-sm font-bold" style="font-family: 'Georgia', serif;">SC</span>
          </div>
          <div class="leading-tight">
            <p class="text-[#7a1c2e] font-bold text-base tracking-tight" style="font-family: 'Georgia', serif;">
              Sri Caterers
            </p>
            <p class="text-[#aaa] text-[10px] uppercase tracking-widest font-medium">Catering That Cares</p>
          </div>
        </RouterLink>

        <!-- Desktop Nav Links -->
        <div class="hidden md:flex items-center gap-1">
          <RouterLink
            v-for="link in navLinks"
            :key="link.to"
            :to="link.to"
            class="px-3 py-2 rounded-lg text-sm font-medium text-[#555] hover:text-[#7a1c2e] hover:bg-[#f9f4ee]
                   transition-all duration-150 relative group"
            active-class="text-[#7a1c2e] bg-[#f9f4ee]"
          >
            {{ link.label }}
            <span class="absolute bottom-1 left-3 right-3 h-0.5 bg-[#7a1c2e] scale-x-0 group-hover:scale-x-100
                         transition-transform duration-200 origin-left rounded-full"></span>
          </RouterLink>

          <!-- Admin button -->
          <RouterLink to="/admin/login"
            class="ml-2 px-4 py-2 bg-[#7a1c2e] text-white text-sm font-semibold rounded-lg
                   hover:bg-[#8f2035] transition-colors duration-150 shadow-sm">
            Admin
          </RouterLink>
        </div>

        <!-- Phone -->
        <div class="hidden lg:flex items-center gap-2 text-sm text-[#555]">
          <svg class="w-4 h-4 text-[#7a1c2e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
          </svg>
          <span class="font-medium">+91 98765 43210</span>
        </div>

        <!-- Mobile menu button -->
        <button @click="mobileOpen = !mobileOpen"
          class="md:hidden p-2 rounded-lg text-[#555] hover:bg-[#f9f4ee] transition-colors">
          <svg v-if="!mobileOpen" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
          </svg>
          <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
    </div>

    <!-- Mobile Menu -->
    <div v-if="mobileOpen" class="md:hidden border-t border-[#f0e8de] bg-white px-4 py-3 space-y-1">
      <RouterLink
        v-for="link in navLinks"
        :key="link.to"
        :to="link.to"
        @click="mobileOpen = false"
        class="block px-3 py-2.5 rounded-lg text-sm font-medium text-[#555] hover:text-[#7a1c2e] hover:bg-[#f9f4ee] transition-colors"
        active-class="text-[#7a1c2e] bg-[#f9f4ee]"
      >
        {{ link.label }}
      </RouterLink>
      <RouterLink to="/admin/login" @click="mobileOpen = false"
        class="block px-3 py-2.5 rounded-lg text-sm font-semibold text-white bg-[#7a1c2e] text-center mt-2">
        Admin
      </RouterLink>
      <div class="flex items-center gap-2 px-3 py-2 text-sm text-[#777]">
        <svg class="w-4 h-4 text-[#7a1c2e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
        </svg>
        +91 98765 43210
      </div>
    </div>
  </nav>
</template>

<script setup>
import { ref } from 'vue'

const mobileOpen = ref(false)

const navLinks = [
  { label: 'Home', to: '/' },
  { label: 'Get Estimate', to: '/estimate' },
  { label: 'Customize Menu', to: '/customize-menu' },
  { label: 'Snacks & Sweets', to: '/snacks' },
  { label: 'My Orders', to: '/my-orders' },
]
</script>