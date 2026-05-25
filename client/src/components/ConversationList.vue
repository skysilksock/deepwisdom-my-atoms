<template>
  <aside class="sidebar">
    <div class="sidebar-header">
      <div class="sidebar-logo">
        <svg width="20" height="20" viewBox="0 0 32 32" fill="none">
          <circle cx="16" cy="16" r="14" stroke="currentColor" stroke-width="2"/>
          <circle cx="12" cy="13" r="2.5" fill="currentColor"/>
          <circle cx="20" cy="13" r="2.5" fill="currentColor"/>
          <path d="M10 21c0-3.314 2.686-6 6-6s6 2.686 6 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        <span class="sidebar-brand">Atoms</span>
      </div>
      <n-button quaternary circle size="small" @click="handleNewChat">
        <template #icon>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
            <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
          </svg>
        </template>
      </n-button>
    </div>

    <div class="sidebar-list">
      <div
        v-for="conv in store.conversations"
        :key="conv.id"
        class="conv-item"
        :class="{ active: conv.id === store.currentConvId }"
        @click="selectConv(conv.id)"
      >
        <div class="conv-title">{{ conv.title || 'New Conversation' }}</div>
        <n-dropdown trigger="click" :options="contextOptions(conv)" @select="(key) => handleAction(key, conv)">
          <n-button quaternary circle size="tiny" @click.stop class="conv-action">
            <template #icon>
              <svg width="12" height="12" viewBox="0 0 16 16" fill="currentColor">
                <circle cx="8" cy="3" r="1.5"/><circle cx="8" cy="8" r="1.5"/><circle cx="8" cy="13" r="1.5"/>
              </svg>
            </template>
          </n-button>
        </n-dropdown>
      </div>

      <div v-if="store.conversations.length === 0" class="sidebar-empty">
        No conversations yet
      </div>
    </div>

    <div class="sidebar-footer">
      <n-button quaternary size="small" @click="handleLogout">
        <template #icon>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/>
          </svg>
        </template>
      </n-button>
      <span class="sidebar-user">{{ username }}</span>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed, h } from 'vue'
import { useRouter } from 'vue-router'
import { NButton, NDropdown, useMessage } from 'naive-ui'
import { useChatStore } from '../stores/chat.js'
import { logout, getUsername } from '../api/index.js'
import { Pencil, Trash } from '@vicons/ionicons5'

const store = useChatStore()
const router = useRouter()
const message = useMessage()
const username = ref(getUsername() || '')

function contextOptions(conv) {
  return [
    { label: 'Rename', key: 'rename', icon: () => h(Pencil) },
    { label: 'Delete', key: 'delete', icon: () => h(Trash) },
  ]
}

function selectConv(id) {
  router.push(`/chat/${id}`)
  store.loadMessages(id)
}

async function handleNewChat() {
  const conv = await store.createConversation()
  router.push(`/chat/${conv.id}`)
  store.loadMessages(conv.id)
}

function handleAction(key, conv) {
  if (key === 'delete') {
    store.deleteConversation(conv.id)
    router.push('/chat')
  } else if (key === 'rename') {
    // Simple rename via prompt
    const newTitle = prompt('New name:', conv.title)
    if (newTitle && newTitle.trim()) {
      store.renameConversation(conv.id, newTitle.trim())
    }
  }
}

function handleLogout() {
  logout()
  router.push('/login')
}
</script>

<style scoped>
.sidebar {
  width: 260px;
  min-width: 260px;
  background: var(--bg-primary);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  height: 100vh;
}
.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  border-bottom: 1px solid var(--border-color);
}
.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--text-primary);
}
.sidebar-brand {
  font-weight: 700;
  font-size: 16px;
  letter-spacing: -0.02em;
}
.sidebar-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}
.conv-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 10px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: background 0.15s;
  margin-bottom: 2px;
}
.conv-item:hover {
  background: var(--bg-tertiary);
}
.conv-item.active {
  background: var(--accent-light);
}
.conv-title {
  font-size: 13px;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}
.conv-action {
  opacity: 0;
  transition: opacity 0.15s;
}
.conv-item:hover .conv-action {
  opacity: 1;
}
.sidebar-empty {
  text-align: center;
  padding: 24px 16px;
  color: var(--text-tertiary);
  font-size: 13px;
}
.sidebar-footer {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border-top: 1px solid var(--border-color);
}
.sidebar-user {
  font-size: 13px;
  color: var(--text-secondary);
  font-weight: 500;
}
</style>
