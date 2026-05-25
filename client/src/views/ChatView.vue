<template>
  <div class="chat-layout">
    <!-- Left sidebar toggle -->
    <button class="toggle-btn toggle-left" :class="{ shifted: !showSidebar }" @click="showSidebar = !showSidebar" title="Toggle sidebar">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
        <polyline v-if="showSidebar" points="15 18 9 12 15 6" />
        <polyline v-else points="9 18 15 12 9 6" />
      </svg>
    </button>

    <ConversationList v-show="showSidebar" />

    <ChatPanel />

    <!-- Right preview toggle -->
    <button class="toggle-btn toggle-right" :class="{ shifted: !showPreview }" @click="showPreview = !showPreview" title="Toggle preview">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
        <polyline v-if="showPreview" points="9 18 15 12 9 6" />
        <polyline v-else points="15 18 9 12 15 6" />
      </svg>
    </button>

    <PreviewPanel v-show="showPreview" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import ConversationList from '../components/ConversationList.vue'
import ChatPanel from '../components/ChatPanel.vue'
import PreviewPanel from '../components/PreviewPanel.vue'
import { useChatStore } from '../stores/chat.js'
import { getUserId } from '../api/index.js'

const router = useRouter()
const store = useChatStore()
const showSidebar = ref(true)
const showPreview = ref(false)

onMounted(async () => {
  if (!getUserId()) {
    router.push('/login')
    return
  }
  await store.loadConversations()
})
</script>

<style scoped>
.chat-layout {
  display: flex;
  height: 100vh;
  overflow: hidden;
  position: relative;
}

.toggle-btn {
  position: absolute;
  z-index: 10;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  border: 1px solid var(--border-color);
  background: var(--bg-primary);
  color: var(--text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  top: 14px;
  transition: all 0.2s;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
.toggle-btn:hover {
  color: var(--text-primary);
  border-color: var(--text-tertiary);
}

.toggle-left {
  left: 248px;
}
.toggle-left.shifted {
  left: 8px;
}

.toggle-right {
  right: 408px;
}
.toggle-right.shifted {
  right: 8px;
}
</style>
