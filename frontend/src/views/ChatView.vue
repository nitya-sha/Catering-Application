<template>
  <div class="h-[calc(100vh-64px)] bg-[#f5f0e8] flex flex-col">

    <!-- Header -->
    <div class="bg-white border-b border-[#e8ddd0] px-6 py-4 flex items-center gap-3">
      <div
        class="w-9 h-9 rounded-full bg-gradient-to-br from-[#7a1c2e] to-[#3a5a8a] flex items-center justify-center shadow-sm">
        <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
        </svg>
      </div>
      <div>
        <p class="font-bold text-[#1a1a1a] text-sm" style="font-family: 'Georgia', serif;">Sri Caterers Co-Pilot</p>
        <p class="text-[10px] text-[#aaa] uppercase tracking-widest">Operate faster. Decide better.</p>
      </div>
    </div>
    <!-- Messages -->
    <div class="flex-1 overflow-y-auto px-4 py-6 space-y-6 max-w-3xl mx-auto w-full" ref="messagesContainer">

      <!-- Welcome message -->
      <div v-if="messages.length === 0" class="text-center py-16">
        <div class="w-16 h-16 rounded-full bg-[#7a1c2e]/10 flex items-center justify-center mx-auto mb-4">
          <svg class="w-8 h-8 text-[#7a1c2e]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
          </svg>
        </div>
        <h2 class="text-2xl font-bold text-[#1a1a1a] mb-2" style="font-family: 'Georgia', serif;">Sri Caterers Co-Pilot
        </h2>
        <p class="text-[#888] text-sm">Operate faster. Decide better.</p>


        <!-- Suggestion chips -->
        <div class="flex flex-wrap gap-2 justify-center mt-6">
          <button v-for="suggestion in suggestions" :key="suggestion" @click="sendSuggestion(suggestion)" class="px-4 py-2 bg-white border border-[#e8ddd0] rounded-full text-sm text-[#555]
                   hover:border-[#7a1c2e] hover:text-[#7a1c2e] transition-all">
            {{ suggestion }}
          </button>
        </div>
      </div>

      <!-- Chat messages -->
      <div v-for="(msg, i) in messages" :key="i" class="flex gap-3"
        :class="msg.role === 'user' ? 'justify-end' : 'justify-start'">

        <!-- Assistant avatar -->
        <div v-if="msg.role === 'assistant'"
          class="w-8 h-8 rounded-full bg-[#7a1c2e] flex items-center justify-center flex-shrink-0 mt-1">
          <span class="text-white text-xs font-bold" style="font-family: 'Georgia', serif;">SC</span>
        </div>

        <!-- Message bubble -->
        <div
          :class="msg.role === 'user'
            ? 'bg-[#7a1c2e] text-white rounded-2xl rounded-tr-sm px-4 py-3 max-w-lg text-sm'
            : 'bg-white border border-[#e8ddd0] rounded-2xl rounded-tl-sm px-4 py-3 max-w-2xl text-sm text-[#333] shadow-sm'">
          <!-- User message -->
          <p v-if="msg.role === 'user'">{{ msg.content }}</p>
          <!-- Assistant message — render markdown -->
          <div v-else class="prose prose-sm max-w-none" v-html="renderMarkdown(msg.content)"></div>
        </div>

        <!-- User avatar -->
        <div v-if="msg.role === 'user'"
          class="w-8 h-8 rounded-full bg-[#c47a1e] flex items-center justify-center flex-shrink-0 mt-1">
          <span class="text-white text-xs font-bold">U</span>
        </div>
      </div>

      <!-- Typing indicator -->
      <div v-if="loading" class="flex gap-3 justify-start">
        <div class="w-8 h-8 rounded-full bg-[#7a1c2e] flex items-center justify-center flex-shrink-0">
          <span class="text-white text-xs font-bold" style="font-family: 'Georgia', serif;">SC</span>
        </div>
        <div class="bg-white border border-[#e8ddd0] rounded-2xl rounded-tl-sm px-4 py-3 shadow-sm">
          <div class="flex gap-1 items-center h-5">
            <div class="w-2 h-2 rounded-full bg-[#7a1c2e]/40 animate-bounce" style="animation-delay: 0ms"></div>
            <div class="w-2 h-2 rounded-full bg-[#7a1c2e]/40 animate-bounce" style="animation-delay: 150ms"></div>
            <div class="w-2 h-2 rounded-full bg-[#7a1c2e]/40 animate-bounce" style="animation-delay: 300ms"></div>
          </div>
        </div>
      </div>

    </div>

    <!-- Input -->
    <div class="bg-white border-t border-[#e8ddd0] px-4 py-4">
      <div class="max-w-3xl mx-auto">
        <div class="flex gap-3 items-end bg-[#f9f5f0] border border-[#e8ddd0] rounded-2xl px-4 py-3
                    focus-within:border-[#7a1c2e] transition-colors">
          <textarea v-model="inputText" ref="inputRef" placeholder="Ask me anything about Sri Caterers..." rows="1"
            @keydown.enter.prevent="handleEnter" class="flex-1 bg-transparent text-sm text-[#333] placeholder-[#bbb] resize-none
                   focus:outline-none max-h-32" style="field-sizing: content; min-height: 24px;">
          </textarea>
          <button @click="sendMessage" :disabled="!inputText.trim() || loading"
            :class="inputText.trim() && !loading ? 'bg-[#7a1c2e] hover:bg-[#8f2035]' : 'bg-[#ddd]'"
            class="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 transition-colors">
            <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
            </svg>
          </button>
        </div>
        <p class="text-center text-[10px] text-[#ccc] mt-2">Press Enter to send, Shift+Enter for new line</p>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { marked } from 'marked'
import { useAuth } from '../composables/useAuth'
const { authFetch } = useAuth()

const API_BASE = 'http://127.0.0.1:8000'
const messages = ref([])
const inputText = ref('')
const loading = ref(false)
const messagesContainer = ref(null)
const inputRef = ref(null)
const sessionId = ref(null)

const suggestions = [
  'Give me all of the Menu Items in my Catering Catalog',
  'Give me all of the Menu Items in my Retail Catalog',
  'Show me all the leads which are not confirmed yet',
]

function renderMarkdown(text) {
  return marked.parse(text || '')
}

async function scrollToBottom() {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

function handleEnter(e) {
  if (e.shiftKey) return
  sendMessage()
}

async function sendSuggestion(text) {
  inputText.value = text
  await sendMessage()
}


async function sendMessage() {
  const text = inputText.value.trim()
  if (!text || loading.value) return

  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  loading.value = true
  await scrollToBottom()

  try {
    const res = await authFetch(`${API_BASE}/api/admin/agent/chat`, {
      method: 'POST',
      body: JSON.stringify({
        message: text,
        session_id: sessionId.value
      })
    })

    if (res.status === 500) {
      messages.value.push({ role: 'assistant', content: 'Could not Connect with Admin Agent due to LLM Rate Limitations' })
      return
    }

    const data = await res.json()
    // Store session_id from first response onwards
    if (data.session_id) sessionId.value = data.session_id
    messages.value.push({ role: 'assistant', content: data.response || data.message || 'No response received.' })
  } catch (e) {
    messages.value.push({ role: 'assistant', content: 'Could not Connect with Admin Agent due to LLM Rate Limitations' })
  } finally {
    loading.value = false
    await scrollToBottom()
  }
}
</script>

<style>
.prose table {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
}

.prose th {
  background: #f9f5f0;
  color: #7a1c2e;
  font-weight: 600;
  text-align: left;
  padding: 10px 16px;
  border: 1px solid #e8ddd0;
}

.prose td {
  padding: 8px 16px;
  border: 1px solid #e8ddd0;
  color: #333;
}

.prose tr:nth-child(even) {
  background: #faf6f0;
}

.prose h1,
.prose h2,
.prose h3 {
  color: #1a1a1a;
  font-family: 'Georgia', serif;
  margin-bottom: 8px;
  margin-top: 12px;
}

.prose h2 {
  font-size: 1rem;
  font-weight: 700;
}

.prose h3 {
  font-size: 0.9rem;
  font-weight: 600;
}

.prose p {
  margin-bottom: 8px;
  line-height: 1.6;
}

.prose ul,
.prose ol {
  padding-left: 20px;
  margin-bottom: 8px;
}

.prose li {
  margin-bottom: 4px;
}

.prose strong {
  color: #7a1c2e;
}

.prose blockquote {
  border-left: 3px solid #7a1c2e;
  padding-left: 12px;
  color: #666;
  font-style: italic;
  margin: 8px 0;
}

.prose code {
  background: #f5f0e8;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 0.85em;
}

.prose a {
  color: #7a1c2e;
  text-decoration: underline;
}
</style>