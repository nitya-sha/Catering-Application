<template>
  <div class="bg-[#f5f0e8]">

    <!-- ===================== HERO ===================== -->
    <section class="relative h-screen min-h-[600px] flex items-center overflow-hidden">
      <!-- Background image using a warm food photo from unsplash -->
      <div class="absolute inset-0 z-0">
        <img
          :src="'/herofood.jpg'"
          alt="Sri Caterers spread"
          class="w-full h-full object-cover"
        />
        <div class="absolute inset-0 bg-gradient-to-r from-black/70 via-black/40 to-transparent"></div>
      </div>

      <!-- Hero Content -->
      <div class="relative z-10 max-w-7xl mx-auto px-6 w-full">
        <div class="max-w-xl" :class="heroVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'"
          style="transition: all 0.8s ease;">
          <p class="text-[#c47a1e] text-xs font-bold uppercase tracking-[0.25em] mb-4 flex items-center gap-2">
            <span>★</span> Premium Catering Services <span>★</span>
          </p>
          <h1 class="text-5xl md:text-6xl font-bold text-white leading-tight mb-4"
            style="font-family: 'Georgia', serif;">
            Catering That <span class="text-[#c47a1e] italic">Cares</span>
          </h1>
          <p class="text-white/80 text-base mb-8 leading-relaxed">
            From grand weddings to intimate gatherings, Sri Caterers brings authentic
            South Indian flavors with impeccable service.
          </p>
          <div class="flex flex-wrap gap-4">
            <RouterLink to="/estimate"
              class="flex items-center gap-2 px-6 py-3 bg-[#7a1c2e] text-white font-semibold rounded-lg
                     hover:bg-[#8f2035] transition-all duration-200 shadow-lg hover:shadow-xl text-sm">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
              Get Catering Estimate
            </RouterLink>
            <RouterLink to="/snacks"
              class="flex items-center gap-2 px-6 py-3 bg-white/15 border border-white/40 text-white
                     font-semibold rounded-lg hover:bg-white/25 transition-all duration-200 text-sm backdrop-blur-sm">
              Browse Snacks
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 8l4 4m0 0l-4 4m4-4H3" />
              </svg>
            </RouterLink>
          </div>
        </div>
      </div>

      <!-- Scroll indicator -->
      <div class="absolute bottom-8 left-1/2 -translate-x-1/2 z-10 flex flex-col items-center gap-1 animate-bounce">
        <span class="text-white/50 text-xs tracking-widest uppercase">Scroll</span>
        <svg class="w-4 h-4 text-white/50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
        </svg>
      </div>
    </section>

    <!-- ===================== ABOUT ===================== -->
    <section class="py-20 px-6 bg-[#f5f0e8]" ref="aboutRef">
      <div class="max-w-2xl mx-auto text-center"
        :class="aboutVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-10'"
        style="transition: all 0.7s ease;">
        <div class="w-20 h-20 mx-auto mb-6 rounded-lg overflow-hidden shadow-md border-2 border-[#e8ddd0]">
          <div class="w-full h-full bg-[#7a1c2e] flex items-center justify-center">
            <span class="text-white text-2xl font-bold" style="font-family: 'Georgia', serif;">SC</span>
          </div>
        </div>
        <h2 class="text-3xl font-bold text-[#1a1a1a] mb-4" style="font-family: 'Georgia', serif;">
          About Sri Caterers
        </h2>
        <p class="text-[#666] leading-relaxed mb-4">
  At Sri Caterers, we specialize in authentic vegetarian catering, blending tradition with uncompromising quality. Established on 20th February 2021, our journey is rooted in a passion for serving pure, flavorful cuisine that reflects heritage and excellence.
</p>
<p class="text-[#666] leading-relaxed mb-4">
  With a growing base of over 100 delighted customers across Chennai, we are known for crafting elegant and memorable dining experiences. From grand celebrations to intimate gatherings, every event is thoughtfully curated — from carefully designed menus to seamless, timely service.
</p>
<p class="text-[#666] leading-relaxed">
  At Sri Caterers, we don't just serve food — we create experiences defined by taste, tradition, and trust.
</p>
      </div>
    </section>

    <!-- ===================== SERVICES ===================== -->
    <section class="py-20 px-6 bg-white" ref="servicesRef">
      <div class="max-w-6xl mx-auto">
        <div class="text-center mb-12"
          :class="servicesVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-10'"
          style="transition: all 0.7s ease;">
          <h2 class="text-3xl font-bold text-[#1a1a1a]" style="font-family: 'Georgia', serif;">Our Services</h2>
          <p class="text-[#888] mt-2 text-sm">Complete catering solutions tailored to your event's unique needs.</p>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          <div v-for="(service, i) in services" :key="service.title"
            :class="servicesVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-10'"
            :style="`transition: all 0.6s ease ${i * 0.1}s`"
            class="bg-white border border-[#f0e8de] rounded-xl p-6 hover:shadow-md hover:border-[#ddd]
                   transition-all duration-200 group cursor-pointer">
            <div class="w-12 h-12 rounded-full bg-[#7a1c2e]/10 flex items-center justify-center mb-4
                        group-hover:bg-[#7a1c2e]/15 transition-colors">
              <span class="text-[#7a1c2e] text-xl">{{ service.icon }}</span>
            </div>
            <h3 class="font-bold text-[#1a1a1a] mb-2" style="font-family: 'Georgia', serif;">{{ service.title }}</h3>
            <p class="text-[#888] text-sm leading-relaxed">{{ service.desc }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- ===================== GRAND TRADITION BANNER ===================== -->
    <section class="relative h-80 flex items-center overflow-hidden" ref="bannerRef">
      <div class="absolute inset-0 z-0">
        <img
          :src="'/wed.webp'"
          alt="Grand tradition"
          class="w-full h-full object-cover"
        />
        <div class="absolute inset-0 bg-black/60"></div>
      </div>
      <div class="relative z-10 max-w-7xl mx-auto px-6 w-full"
        :class="bannerVisible ? 'opacity-100 translate-x-0' : 'opacity-0 -translate-x-8'"
        style="transition: all 0.8s ease;">
        <h2 class="text-3xl md:text-4xl font-bold text-[#c47a1e] mb-3" style="font-family: 'Georgia', serif;">
          The Grand Tradition
        </h2>
        <p class="text-white/80 max-w-lg text-sm leading-relaxed mb-6">
          Our legendary 19-item traditional lunch served on banana leaf — a culinary heritage
          perfected over four decades.
        </p>
        <RouterLink to="/estimate"
          class="inline-block px-6 py-2.5 bg-[#7a1c2e] text-white text-sm font-semibold rounded-lg
                 hover:bg-[#8f2035] transition-colors">
          Plan Your Event
        </RouterLink>
      </div>
    </section>

    <!-- ===================== SWEETS & SAVOURIES ===================== -->
    <section class="py-20 px-6 bg-[#f5f0e8]" ref="sweetsRef">
      <div class="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-12 items-center">
        <div :class="sweetsVisible ? 'opacity-100 translate-x-0' : 'opacity-0 -translate-x-10'"
          style="transition: all 0.8s ease;">
          <p class="text-xs font-bold uppercase tracking-[0.2em] text-[#7a1c2e] mb-3">Retail Store</p>
          <h2 class="text-4xl font-bold text-[#1a1a1a] mb-4" style="font-family: 'Georgia', serif;">
            Sweets &amp; Savouries
          </h2>
          <p class="text-[#666] leading-relaxed mb-6">
            Take home the flavors of tradition. Our premium Mysore Pak, Laddu, Murukku, and more are
            handcrafted with the finest ingredients and time-honored recipes.
          </p>
          <RouterLink to="/snacks"
            class="inline-block px-6 py-3 bg-[#7a1c2e] text-white text-sm font-semibold rounded-lg
                   hover:bg-[#8f2035] transition-colors shadow-sm">
            Browse &amp; Order
          </RouterLink>
        </div>
        <div :class="sweetsVisible ? 'opacity-100 translate-x-0' : 'opacity-0 translate-x-10'"
          style="transition: all 0.8s ease 0.15s;">
          <img
            :src="'/sweets and savor.jpg'"
            alt="Sweets and savouries"
            class="w-full h-72 object-cover rounded-2xl shadow-lg"
          />
        </div>
      </div>
    </section>

    <!-- ===================== STATS ===================== -->
    <section class="py-16 px-6 bg-[#7a1c2e]" ref="statsRef">
      <div class="max-w-4xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
        <div v-for="(stat, i) in stats" :key="stat.label"
          :class="statsVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'"
          :style="`transition: all 0.6s ease ${i * 0.1}s`">
          <p class="text-3xl font-bold text-white mb-1" style="font-family: 'Georgia', serif;">{{ stat.value }}</p>
          <p class="text-white/60 text-xs uppercase tracking-wide">{{ stat.label }}</p>
        </div>
      </div>
    </section>

    <!-- ===================== FOOTER ===================== -->
    <footer class="bg-[#1a1a1a] text-white px-6 py-14">
      <div class="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-10">
        <!-- Brand -->
        <div>
          <div class="flex items-center gap-3 mb-4">
            <div class="w-8 h-8 rounded-full bg-[#7a1c2e] flex items-center justify-center">
              <span class="text-white text-xs font-bold" style="font-family: 'Georgia', serif;">SC</span>
            </div>
            <h3 class="font-bold text-lg" style="font-family: 'Georgia', serif;">Sri Caterers</h3>
          </div>
          <p class="text-[#888] text-sm leading-relaxed">
            Crafting unforgettable culinary experiences for weddings, celebrations, and corporate events since 2021.
          </p>
        </div>

        <!-- Quick Links -->
        <div>
          <h4 class="font-semibold text-sm uppercase tracking-wider text-[#aaa] mb-4">Quick Links</h4>
          <div class="space-y-2.5">
            <RouterLink v-for="link in footerLinks" :key="link.to" :to="link.to"
              class="block text-[#888] hover:text-white text-sm transition-colors">
              {{ link.label }}
            </RouterLink>
          </div>
        </div>

        <!-- Contact -->
        <div>
          <h4 class="font-semibold text-sm uppercase tracking-wider text-[#aaa] mb-4">Contact</h4>
          <div class="space-y-3">
            <div class="flex items-center gap-3 text-[#888] text-sm">
              <svg class="w-4 h-4 text-[#c47a1e] flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
              </svg>
              +91 97898 99971
            </div>
            <div class="flex items-center gap-3 text-[#888] text-sm">
              <svg class="w-4 h-4 text-[#c47a1e] flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
              </svg>
              info@sricaterers.com
            </div>
            <div class="flex items-center gap-3 text-[#888] text-sm">
              <svg class="w-4 h-4 text-[#c47a1e] flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
              Nanganallur, Chennai
            </div>
          </div>
        </div>
      </div>

      <div class="max-w-6xl mx-auto mt-10 pt-6 border-t border-white/10 text-center">
        <p class="text-[#555] text-xs">© 2026 Sri Caterers. All rights reserved.</p>
      </div>
    </footer>

  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

// Scroll reveal refs
const aboutRef = ref(null)
const servicesRef = ref(null)
const bannerRef = ref(null)
const sweetsRef = ref(null)
const statsRef = ref(null)

const heroVisible = ref(false)
const aboutVisible = ref(false)
const servicesVisible = ref(false)
const bannerVisible = ref(false)
const sweetsVisible = ref(false)
const statsVisible = ref(false)

const services = [
  { icon: '🍽️', title: 'Wedding Catering', desc: 'Grand feasts for your special day with traditional 19-item meals' },
  { icon: '📅', title: 'Event Catering', desc: 'Corporate programs, birthday parties, and religious ceremonies' },
  { icon: '🛍️', title: 'Sweets & Savouries', desc: 'Premium handcrafted sweets, murukku, mixture & more' },
  { icon: '⭐', title: 'Custom Menus', desc: 'Build your perfect menu with our interactive estimate builder' },
  { icon: '👥', title: 'Any Scale', desc: 'From intimate gatherings of 50 to grand events of 5000+' },
  { icon: '🏆', title: '5+ Years', desc: 'Trusted tradition of excellence in authentic vegetarian cuisine since 2021' },
]

const stats = [
  { value: '5+', label: 'Years of Service' },
  { value: '150+', label: 'Events Catered' },
  { value: '1000+', label: 'Happy Customers' },
  { value: '100%', label: 'Satisfaction' },
]
const footerLinks = [
  { label: 'Get Estimate', to: '/estimate' },
  { label: 'Sweets & Savouries', to: '/snacks' },
  { label: 'My Orders', to: '/my-orders' },
  { label: 'Admin Login', to: '/admin/login' },
]

function createObserver(visibleRef) {
  return new IntersectionObserver(
    ([entry]) => { if (entry.isIntersecting) visibleRef.value = true },
    { threshold: 0.15 }
  )
}

let observers = []

onMounted(() => {
  // Hero animates immediately
  setTimeout(() => heroVisible.value = true, 100)

  const pairs = [
    [aboutRef, aboutVisible],
    [servicesRef, servicesVisible],
    [bannerRef, bannerVisible],
    [sweetsRef, sweetsVisible],
    [statsRef, statsVisible],
  ]

  pairs.forEach(([ref, visible]) => {
    const obs = createObserver(visible)
    if (ref.value) obs.observe(ref.value)
    observers.push(obs)
  })
})

onUnmounted(() => observers.forEach(o => o.disconnect()))
</script>