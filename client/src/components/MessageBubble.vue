<template>
  <div class="msg-row" :class="message.role">
    <div class="msg-avatar">
      <template v-if="message.role === 'user'">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
          <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>
        </svg>
      </template>
      <template v-else>
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
          <path d="M12 2a4 4 0 0 1 4 4v2a4 4 0 0 1-8 0V6a4 4 0 0 1 4-4z"/>
          <path d="M8 14h8"/><path d="M8 18h5"/>
          <rect x="3" y="10" width="18" height="12" rx="3"/>
        </svg>
      </template>
    </div>
    <div class="msg-body">
      <!-- Markdown content (stripped of questionnaire blocks) -->
      <div v-if="displayContent" class="msg-content markdown-body" v-html="renderedHtml"></div>

      <!-- Questionnaire form -->
      <!-- Suggestions -->
      <div v-if="suggestions.length > 0 && !streaming" class="msg-suggestions">
        <div class="suggestions-label">Suggestions</div>
        <div class="suggestions-chips">
          <button
            v-for="(s, i) in suggestions"
            :key="i"
            class="suggestion-chip"
            @click="onSuggestionClick(s)"
          >{{ s }}</button>
        </div>
      </div>
      <QuestionnaireForm
        v-if="questionnaire"
        :questionnaire="questionnaire"
        @submit="onQuestionnaireSubmit"
      />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useMarkdown } from '../composables/useMarkdown.js'
import QuestionnaireForm from './QuestionnaireForm.vue'

const props = defineProps({
  message: { type: Object, required: true },
  streaming: { type: Boolean, default: false },
})

const emit = defineEmits(['questionnaire-submit', 'suggestion-click'])

const questionnairePattern = /```questionnaire\s*\n([\s\S]*?)```/
const suggestionsPattern = /```suggestions\s*\n([\s\S]*?)```/

const questionnaire = computed(() => {
  const match = props.message.content.match(questionnairePattern)
  if (!match) return null
  try { return JSON.parse(match[1]) } catch { return null }
})

const suggestions = computed(() => {
  const match = props.message.content.match(suggestionsPattern)
  if (!match) return []
  try { return JSON.parse(match[1]) } catch { return [] }
})

const displayContent = computed(() => {
  if (props.streaming) return props.message.content
  let c = props.message.content
  c = c.replace(questionnairePattern, '').trim()
  c = c.replace(suggestionsPattern, '').trim()
  return c
})

const { renderedHtml } = useMarkdown(displayContent)

function onQuestionnaireSubmit(answers) {
  emit('questionnaire-submit', answers)
}

function onSuggestionClick(suggestion) {
  emit('suggestion-click', suggestion)
}
</script>

<style scoped>
.msg-row {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}
.msg-row.user {
  flex-direction: row-reverse;
}
.msg-row.user .msg-body {
  align-items: flex-end;
}
.msg-avatar {
  width: 32px;
  height: 32px;
  min-width: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
}
.msg-row.user .msg-avatar {
  background: var(--accent-light);
  color: var(--accent);
}
.msg-body {
  display: flex;
  flex-direction: column;
  max-width: 75%;
  min-width: 0;
  width: 100%;
}
.msg-content {
  padding: 10px 14px;
  border-radius: var(--radius-md);
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  font-size: 14px;
  line-height: 1.65;
}
.msg-row.user .msg-content {
  background: var(--accent);
  color: white;
  border-color: var(--accent);
}
/* Fix markdown colors inside user bubble */
.msg-row.user .msg-content :deep(code) {
  background: rgba(255,255,255,0.15);
}
.msg-row.user .msg-content :deep(blockquote) {
  border-left-color: rgba(255,255,255,0.4);
  color: rgba(255,255,255,0.85);
}

/* Suggestions */
.msg-suggestions {
  margin-top: 8px;
  padding: 8px 10px;
  background: var(--bg-tertiary);
  border-radius: var(--radius-sm);
}
.suggestions-label {
  font-size: 11px;
  font-weight: 600;
  color: var(--text-tertiary);
  margin-bottom: 6px;
}
.suggestions-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.suggestion-chip {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 14px;
  border: 1px solid var(--border-color);
  background: var(--bg-primary);
  color: var(--text-secondary);
  cursor: pointer;
  font-family: inherit;
  transition: all 0.15s;
}
.suggestion-chip:hover {
  border-color: var(--accent);
  color: var(--accent);
  background: var(--accent-light);
}
.msg-row.user .msg-content :deep(a) {
  color: white;
}
</style>
