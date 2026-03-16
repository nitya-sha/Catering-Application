<template>
  <div class="min-h-screen bg-[#f5f0e8] flex items-center justify-center px-4 py-12 relative overflow-hidden">
    <!-- Decorative blobs -->
    <div class="absolute top-0 left-0 w-72 h-72 bg-[#7a1c2e]/5 rounded-full -translate-x-1/2 -translate-y-1/2 pointer-events-none"></div>
    <div class="absolute bottom-0 right-0 w-96 h-96 bg-[#2d5a27]/5 rounded-full translate-x-1/3 translate-y-1/3 pointer-events-none"></div>

    <div class="w-full max-w-md z-10">
      <!-- Card -->
      <div class="bg-white rounded-2xl shadow-xl border border-[#e8ddd0] overflow-hidden">
        <div class="h-1.5 bg-gradient-to-r from-[#7a1c2e] via-[#a52840] to-[#2d5a27]"></div>

        <div class="px-8 py-10">
          <!-- Icon & Title -->
          <div class="text-center mb-8">
            <div class="w-14 h-14 rounded-full bg-[#2d5a27] flex items-center justify-center mx-auto mb-4 shadow-md">
              <svg class="w-7 h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
            </div>
            <h1 class="text-2xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Welcome Back</h1>
            <p class="text-sm text-[#888] mt-1">Sri Caterers — Sign in to continue</p>
          </div>

          <!-- Error -->
          <div v-if="error" class="mb-4 px-4 py-3 bg-red-50 border border-red-200 rounded-lg text-red-600 text-sm">
            {{ error }}
          </div>

          <!-- Form -->
          <div class="space-y-4">
            <!-- Identifier input -->
            <div>
              <label class="block text-sm font-medium text-[#444] mb-1.5">
                Email or Phone Number
              </label>
              <div class="relative">
                <input
                  v-model="identifier"
                  type="text"
                  placeholder="admin@vrgroup.in or 9876543210"
                  class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                         focus:outline-none focus:border-[#7a1c2e] focus:ring-2 focus:ring-[#7a1c2e]/10
                         transition-all duration-200 placeholder-[#bbb]"
                  @keyup.enter="handleLogin"
                />
                <!-- Auto-detect badge -->
                <span v-if="identifier.length > 2"
                  :class="isEmailInput ? 'bg-blue-100 text-blue-600' : 'bg-green-100 text-green-600'"
                  class="absolute right-3 top-1/2 -translate-y-1/2 text-[10px] font-semibold px-2 py-0.5 rounded-full">
                  {{ isEmailInput ? 'Admin' : 'Customer' }}
                </span>
              </div>
              <p class="text-[10px] text-[#bbb] mt-1">We'll detect if you're an admin or customer automatically</p>
            </div>

            <!-- Password -->
            <div>
              <label class="block text-sm font-medium text-[#444] mb-1.5">Password</label>
              <div class="relative">
                <input
                  v-model="password"
                  :type="showPassword ? 'text' : 'password'"
                  placeholder="••••••••"
                  class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-sm text-[#333]
                         focus:outline-none focus:border-[#7a1c2e] focus:ring-2 focus:ring-[#7a1c2e]/10
                         transition-all duration-200 pr-12"
                  @keyup.enter="handleLogin"
                />
                <button type="button" @click="showPassword = !showPassword"
                  class="absolute right-3 top-1/2 -translate-y-1/2 text-[#aaa] hover:text-[#666] transition-colors">
                  <svg v-if="!showPassword" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                      d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                      d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                  </svg>
                  <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                      d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21" />
                  </svg>
                </button>
              </div>
            </div>

            <!-- Sign In Button -->
            <button @click="handleLogin" :disabled="loading"
              class="w-full py-3 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                     rounded-lg shadow-md hover:shadow-lg transition-all duration-200 flex items-center
                     justify-center gap-2 disabled:opacity-60 disabled:cursor-not-allowed text-sm">
              <svg v-if="loading" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
              </svg>
              <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h7a3 3 0 013 3v1" />
              </svg>
              {{ loading ? 'Signing in...' : 'Sign In' }}
            </button>
          </div>

          <!-- Divider -->
          <div class="flex items-center gap-3 my-6">
            <div class="flex-1 h-px bg-[#eee]"></div>
            <span class="text-xs text-[#ccc]">New here?</span>
            <div class="flex-1 h-px bg-[#eee]"></div>
          </div>

          <!-- Register link -->
          <RouterLink to="/register"
            class="block w-full py-2.5 border-2 border-[#7a1c2e] text-[#7a1c2e] font-semibold rounded-lg
                   text-center text-sm hover:bg-[#7a1c2e] hover:text-white transition-all duration-200">
            Create an Account
          </RouterLink>

          <!-- Demo hint -->
          <p class="text-center text-xs text-[#bbb] mt-5">
            Admin demo: admin@vrgroup.in / admin123
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../composables/useAuth'

const router = useRouter()
const { login } = useAuth()

const identifier = ref('')
const password = ref('')
const showPassword = ref(false)
const loading = ref(false)
const error = ref('')

const isEmailInput = computed(() => identifier.value.includes('@'))

const handleLogin = async () => {
  error.value = ''
  if (!identifier.value.trim() || !password.value) {
    error.value = 'Please fill in all fields.'
    return
  }
  loading.value = true
  await new Promise(r => setTimeout(r, 600))
  const result = login(identifier.value.trim(), password.value)
  loading.value = false

  if (result.success) {
    if (result.role === 'admin') {
      router.push('/admin/dashboard')
    } else {
      router.push('/my-orders')
    }
  } else {
    error.value = result.message
  }
}
</script>