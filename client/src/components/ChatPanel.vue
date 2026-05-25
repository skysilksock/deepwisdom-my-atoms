<template>
  <main class="chat-main">
    <div class="chat-messages" ref="messagesContainer">
      <div v-if="showWelcome" class="chat-welcome">
        <div class="welcome-icon">
          <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
            <circle cx="24" cy="24" r="20" stroke="currentColor" stroke-width="1.5" opacity="0.2"/>
            <path d="M18 22l2 2 4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" opacity="0.6"/>
            <path d="M14 28l3-3 3 3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.4"/>
          </svg>
        </div>
        <h2>What would you like to build?</h2>
        <p>Describe your idea and I will create a web app for you.</p>
        <div class="welcome-suggestions">
          <button v-for="s in welcomeSuggestions" :key="s" class="welcome-chip" @click="handleWelcomeSuggestion(s)">{{ s }}</button>
        </div>
      </div>

      <div v-if="store.isLoadingMessages" class="chat-loading">
        <n-spin size="small" />
      </div>

      <template v-for="(msg, idx) in visibleMessages" :key="msg._key">
        <MessageBubble
          :message="msg"
          @questionnaire-submit="(answers) => handleQuestionnaireSubmit(msg, answers)"
          @suggestion-click="(s) => handleSuggestionClick(s)"
        />
      </template>

      <div v-if="store.isStreaming && !mergeIntoLastAI && store.streamContent" class="stream-msg">
        <MessageBubble :message="{ role: 'assistant', content: store.streamContent }" :streaming="true" />
      </div>

      <div v-if="store.isStreaming && !mergeIntoLastAI && !store.streamContent" class="stream-loading">
        <n-spin size="small" />
      </div>
      <div v-if="store.isStreaming && mergeIntoLastAI && !store.streamContent" class="stream-loading">
        <n-spin size="small" />
      </div>
    </div>

    <ChatInput
      v-if="store.currentConvId"
      :disabled="store.isStreaming"
      :conversation-id="store.currentConvId"
      @send="handleSend"
      @skill-change="onSkillChange"
    />
  </main>
</template>

<script setup>
import { ref, watch, nextTick, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { NSpin } from 'naive-ui'
import MessageBubble from './MessageBubble.vue'
import ChatInput from './ChatInput.vue'
import { useChatStore } from '../stores/chat.js'
import { useSSE } from '../composables/useSSE.js'

const route = useRoute()
const router = useRouter()
const store = useChatStore()
const { sendMessage } = useSSE()
const messagesContainer = ref(null)
const mergeIntoLastAI = ref(false)

const welcomeSuggestions = [
  'Help me build a todo app',
  'Help me build a calculator',
  'Design a personal homepage for me',
]

const visibleMessages = computed(() => store.messages.filter(m => !m._hidden))

const showWelcome = computed(() => {
  if (store.isStreaming) return false
  if (store.isLoadingMessages) return false
  if (!store.currentConvId) return true
  return store.messages.filter(m => !m._hidden).length === 0
})

watch(() => route.params.conversationId, async (id) => {
  if (id) {
    await store.loadMessages(Number(id))
    store.messages.forEach((m, i) => { m._key = `msg-${i}-${m.role}` })
    await nextTick()
    scrollToBottom()
  }
}, { immediate: true })

onMounted(async () => {
  const convId = route.params.conversationId
  if (convId) {
    await store.loadMessages(Number(convId))
    store.messages.forEach((m, i) => { m._key = `msg-${i}-${m.role}` })
    await nextTick()
    scrollToBottom()
  }
})

function scrollToBottom() {
  nextTick(() => { const el = messagesContainer.value; if (el) el.scrollTop = el.scrollHeight })
}

async function handleWelcomeSuggestion(text) { await handleSend(text) }
async function handleSuggestionClick(text) { await handleSend(text) }
function onSkillChange(skill) {}

async function handleQuestionnaireSubmit(msg, answers) {
  const hiddenMsg = {
    role: 'user', content: `According to your questions, my answers are:\n${answers}`,
    created_at: new Date().toISOString(), _key: `msg-hidden-${Date.now()}`, _hidden: true,
  }
  store.messages.push(hiddenMsg)
  mergeIntoLastAI.value = true
  await doStreamMessage(answers)
}

async function handleSend(text) {
  mergeIntoLastAI.value = false
  store.messages.push({
    role: 'user', content: text,
    created_at: new Date().toISOString(), _key: `msg-${Date.now()}`,
  })
  await doStreamMessage(text)
}

async function doStreamMessage(text) {
  if (!store.currentConvId) {
    const conv = await store.createConversation()
    router.push(`/chat/${conv.id}`)
    store.currentConvId = conv.id
    store.messages = []
  }

  store.setStreaming(true)
  store.streamContent = ''

  if (mergeIntoLastAI.value) {
    const lastAI = [...store.messages].reverse().find(m => m.role === 'assistant' && !m._hidden)
    if (lastAI) lastAI.content = ''
  }

  await nextTick(); scrollToBottom()

  try {
    await sendMessage(store.currentConvId, text, {
      onDelta: (delta) => {
        if (mergeIntoLastAI.value) {
          const lastAI = [...store.messages].reverse().find(m => m.role === 'assistant' && !m._hidden)
          if (lastAI) { lastAI.content += delta; lastAI._key = `msg-stream-${Date.now()}` }
        } else {
          store.appendStreamContent(delta)
        }
        scrollToBottom()
      },
      onProject: (data) => { store.setProject(data) },
      onDone: () => {
        if (!mergeIntoLastAI.value) { store.finalizeAssistantMessage() }
        else { store.setStreaming(false); store.streamContent = '' }
        mergeIntoLastAI.value = false
        scrollToBottom()
      },
      onError: (err) => {
        store.finalizeAssistantMessage(); mergeIntoLastAI.value = false
        store.messages.push({ role: 'assistant', content: `Error: ${err.message}`, created_at: new Date().toISOString(), _key: `msg-err-${Date.now()}` })
      },
    })
  } catch {
    store.setStreaming(false); store.streamContent = ''; mergeIntoLastAI.value = false
  }

  store.messages.forEach((m, i) => { if (!m._key) m._key = `msg-${i}-${m.role}` })
  await store.loadConversations()
}
</script>

<style scoped>
.chat-main { flex: 1; display: flex; flex-direction: column; min-width: 0; background: var(--bg-secondary); }
.chat-messages { flex: 1; overflow-y: auto; padding: 20px 24px; }
.chat-welcome { display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100%; text-align: center; color: var(--text-secondary); }
.welcome-icon { margin-bottom: 16px; color: var(--text-tertiary); }
.chat-welcome h2 { font-size: 20px; font-weight: 600; color: var(--text-primary); margin-bottom: 6px; }
.chat-welcome p { font-size: 14px; }
.welcome-suggestions { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px; justify-content: center; }
.welcome-chip { font-size: 13px; padding: 6px 14px; border-radius: 18px; border: 1px solid var(--border-color); background: var(--bg-primary); color: var(--text-secondary); cursor: pointer; font-family: inherit; transition: all 0.15s; }
.welcome-chip:hover { border-color: var(--accent); color: var(--accent); background: var(--accent-light); }
.chat-loading { display: flex; justify-content: center; padding: 20px; }
.stream-msg { opacity: 0.85; }
.stream-loading { display: flex; align-items: center; gap: 8px; padding: 12px 0; }
</style>