<template>
  <div class="input-area">
    <!-- Active skill indicator -->
    <div v-if="activeSkill" class="skill-indicator">
      <span class="skill-badge">/{{ activeSkill }}</span>
      <button class="skill-clear" @click="clearSkill" title="Clear skill">&times;</button>
    </div>

    <!-- Skill suggestions dropdown -->
    <div v-if="showSuggestions" class="skill-suggestions">
      <div class="suggestions-header">Skills — type to filter</div>
      <div
        v-for="skill in filteredSkills"
        :key="skill.name"
        class="suggestion-item"
        @mousedown.prevent="selectSkill(skill.name)"
      >
        <span class="suggestion-name">/{{ skill.name }}</span>
        <span class="suggestion-desc">{{ skill.description }}</span>
      </div>
      <div v-if="filteredSkills.length === 0" class="suggestion-empty">
        No matching skills. Type your request directly.
      </div>
    </div>

    <div class="input-wrapper">
      <n-input
        ref="inputRef"
        v-model:value="text"
        type="textarea"
        :placeholder="activeSkill ? `Describe what to build with /${activeSkill}...` : 'Describe the web app you want to build... (/ for skills)'"
        :autosize="{ minRows: 1, maxRows: 4 }"
        :disabled="disabled"
        @keydown="handleKeydown"
        @update:value="onInputChange"
        size="large"
        class="chat-input"
      />
      <n-button
        type="primary"
        :disabled="!text.trim() || disabled"
        @click="doSend"
        class="send-btn"
      >
        <template #icon>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>
          </svg>
        </template>
      </n-button>
    </div>
    <div class="input-hint" v-if="disabled">AI is thinking...</div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { NInput, NButton } from 'naive-ui'
import * as api from '../api/index.js'

const props = defineProps({
  disabled: { type: Boolean, default: false },
  conversationId: { type: Number, default: null },
})

const emit = defineEmits(['send', 'skill-change'])
const text = ref('')
const inputRef = ref(null)
const skills = ref([])
const activeSkill = ref('')
const showSuggestions = ref(false)

onMounted(async () => {
  skills.value = await api.getSkills()
  if (props.conversationId) {
    activeSkill.value = await api.getActiveSkill(props.conversationId)
  }
})

const filteredSkills = computed(() => {
  const q = text.value.replace(/^\//, '').toLowerCase()
  if (!q) return skills.value
  return skills.value.filter(s => s.name.toLowerCase().includes(q))
})

function onInputChange(val) {
  // Show suggestions when user types / at the start
  if (val.startsWith('/') && !val.includes(' ')) {
    showSuggestions.value = true
  } else {
    showSuggestions.value = false
  }
}

function selectSkill(name) {
  text.value = `/${name} `
  activeSkill.value = name
  showSuggestions.value = false
  emit('skill-change', name)
  inputRef.value?.focus()
}

function clearSkill() {
  activeSkill.value = ''
  emit('skill-change', '')
}

function doSend() {
  if (!text.value.trim()) return
  emit('send', text.value.trim())
  text.value = ''
  showSuggestions.value = false
}

function handleKeydown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    if (showSuggestions.value && filteredSkills.value.length > 0) {
      selectSkill(filteredSkills.value[0].name)
      return
    }
    doSend()
  }
  if (e.key === 'Escape') {
    showSuggestions.value = false
  }
}
</script>

<style scoped>
.input-area {
  padding: 12px 24px 16px;
  border-top: 1px solid var(--border-color);
  background: var(--bg-primary);
  position: relative;
}
.skill-indicator {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
}
.skill-badge {
  font-size: 12px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 4px;
  background: var(--accent-light);
  color: var(--accent);
  font-family: var(--font-mono);
}
.skill-clear {
  border: none;
  background: none;
  color: var(--text-tertiary);
  cursor: pointer;
  font-size: 16px;
  line-height: 1;
  padding: 0 2px;
}
.skill-clear:hover { color: var(--text-primary); }

.skill-suggestions {
  position: absolute;
  bottom: 100%;
  left: 24px;
  right: 24px;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  box-shadow: 0 8px 24px rgba(0,0,0,0.10);
  max-height: 260px;
  overflow-y: auto;
  z-index: 100;
  margin-bottom: 4px;
}
.suggestions-header {
  font-size: 11px;
  font-weight: 600;
  color: var(--text-tertiary);
  padding: 8px 12px 4px;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.suggestion-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  cursor: pointer;
  transition: background 0.1s;
}
.suggestion-item:hover {
  background: var(--bg-secondary);
}
.suggestion-name {
  font-size: 13px;
  font-weight: 600;
  font-family: var(--font-mono);
  color: var(--accent);
  min-width: 80px;
}
.suggestion-desc {
  font-size: 12px;
  color: var(--text-secondary);
}
.suggestion-empty {
  padding: 12px;
  font-size: 12px;
  color: var(--text-tertiary);
  text-align: center;
}

.input-wrapper {
  display: flex;
  gap: 10px;
  align-items: flex-end;
}
.chat-input {
  flex: 1;
}
.send-btn {
  flex-shrink: 0;
  height: 40px;
  width: 40px;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}
.input-hint {
  font-size: 12px;
  color: var(--text-tertiary);
  margin-top: 6px;
  text-align: center;
}
</style>
