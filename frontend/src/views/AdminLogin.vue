<template>
  <div class="min-h-screen flex items-center justify-center bg-[#f5f0e8] relative overflow-hidden">
    <!-- Background decorative elements -->
    <div class="absolute inset-0 pointer-events-none">
      <div class="absolute top-0 left-0 w-72 h-72 bg-[#7a1c2e]/5 rounded-full -translate-x-1/2 -translate-y-1/2"></div>
      <div class="absolute bottom-0 right-0 w-96 h-96 bg-[#2d5a27]/5 rounded-full translate-x-1/3 translate-y-1/3"></div>
      <div class="absolute top-1/2 left-1/4 w-48 h-48 bg-[#7a1c2e]/3 rounded-full"></div>
    </div>

    <div class="w-full max-w-md px-4 z-10">
      <!-- Card -->
      <div class="bg-white rounded-2xl shadow-xl border border-[#e8ddd0] overflow-hidden">
        <!-- Top accent bar -->
        <div class="h-1.5 bg-gradient-to-r from-[#7a1c2e] via-[#a52840] to-[#2d5a27]"></div>

        <div class="px-8 py-10">
          <!-- Icon -->
          <div class="flex justify-center mb-6">
            <div class="w-16 h-16 rounded-full bg-[#2d5a27] flex items-center justify-center shadow-lg">
              <svg class="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
              </svg>
            </div>
          </div>

          <!-- Title -->
          <div class="text-center mb-8">
            <h1 class="text-2xl font-bold text-[#1a1a1a] tracking-tight" style="font-family: 'Georgia', serif;">
              Admin Login
            </h1>
            <p class="text-sm text-[#888] mt-1">VR Group Management Portal</p>
          </div>

          <!-- Error Message -->
          <div v-if="error" class="mb-4 px-4 py-3 bg-red-50 border border-red-200 rounded-lg text-red-600 text-sm">
            {{ error }}
          </div>

          <!-- Form -->
          <div class="space-y-5">
            <div>
              <label class="block text-sm font-medium text-[#444] mb-1.5">Email</label>
              <input
                v-model="email"
                type="email"
                placeholder="admin@vrgroup.in"
                class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-[#333] text-sm
                       focus:outline-none focus:border-[#7a1c2e] focus:ring-2 focus:ring-[#7a1c2e]/10
                       transition-all duration-200 placeholder-[#bbb]"
                @keyup.enter="handleLogin"
              />
            </div>

            <div>
              <label class="block text-sm font-medium text-[#444] mb-1.5">Password</label>
              <div class="relative">
                <input
                  v-model="password"
                  :type="showPassword ? 'text' : 'password'"
                  placeholder="••••••••"
                  class="w-full px-4 py-3 rounded-lg border border-[#ddd] bg-[#fafafa] text-[#333] text-sm
                         focus:outline-none focus:border-[#7a1c2e] focus:ring-2 focus:ring-[#7a1c2e]/10
                         transition-all duration-200 placeholder-[#bbb] pr-12"
                  @keyup.enter="handleLogin"
                />
                <button
                  type="button"
                  @click="showPassword = !showPassword"
                  class="absolute right-3 top-1/2 -translate-y-1/2 text-[#aaa] hover:text-[#666] transition-colors"
                >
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

            <button
              @click="handleLogin"
              :disabled="loading"
              class="w-full py-3 px-4 bg-gradient-to-r from-[#7a1c2e] to-[#a52840] text-white font-semibold
                     rounded-lg shadow-md hover:shadow-lg hover:from-[#8f2035] hover:to-[#b83048]
                     active:scale-[0.99] transition-all duration-200 flex items-center justify-center gap-2
                     disabled:opacity-60 disabled:cursor-not-allowed text-sm tracking-wide"
            >
              <svg v-if="!loading" class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h7a3 3 0 013 3v1" />
              </svg>
              <svg v-else class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
              </svg>
              {{ loading ? 'Signing in...' : 'Sign In' }}
            </button>
          </div>

          <!-- Demo hint -->
          <p class="text-center text-xs text-[#aaa] mt-6">
            Demo: admin@vrgroup.in / admin123
          </p>
        </div>
      </div>

      <!-- Brand footer -->
      <p class="text-center text-xs text-[#999] mt-4">
        Sri Caterers · Catering That Cares
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const email = ref('')
const password = ref('')
const showPassword = ref(false)
const loading = ref(false)
const error = ref('')

const handleLogin = async () => {
  error.value = ''
  if (!email.value || !password.value) {
    error.value = 'Please enter both email and password.'
    return
  }
  loading.value = true
  // Simulate async check
  await new Promise(r => setTimeout(r, 700))
  if (email.value === 'admin@vrgroup.in' && password.value === 'admin123') {
    localStorage.setItem('adminAuth', 'true')
    router.push('/admin/dashboard')
  } else {
    error.value = 'Invalid email or password. Please try again.'
  }
  loading.value = false
}
</script>