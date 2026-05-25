<template>
  <aside class="preview-panel" >
    <div class="preview-header">
      <span class="preview-title">Preview</span>
      <div class="preview-tabs">
        <button
          class="tab-btn"
          :class="{ active: activeTab === 'preview' }"
          @click="activeTab = 'preview'"
        >Preview</button>
        <button
          class="tab-btn"
          :class="{ active: activeTab === 'code' }"
          @click="activeTab = 'code'"
        >Code</button>
      </div>
    </div>

    <div class="preview-body">
      <!-- Preview tab -->
      <div v-show="activeTab === 'preview'" class="preview-frame-wrap">
        <div class="preview-toolbar">
          <n-button quaternary size="tiny" @click="refreshPreview">
            <template #icon>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
                <polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/>
              </svg>
            </template>
          </n-button>
        </div>
        <iframe
          v-if="previewHtml"
          :key="previewKey"
          :srcdoc="previewHtml"
          class="preview-frame"
        />
        <div v-else class="preview-empty">
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" opacity="0.3">
            <rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="9" y1="21" x2="9" y2="9"/>
          </svg>
          <p>No app generated yet.<br/>Start a conversation to build one.</p>
        </div>
      </div>

      <!-- Code tab -->
      <div v-show="activeTab === 'code'" class="code-editor-wrap">
        <CodeEditor
          v-if="store.currentProject"
          :model-value="codeContent"
          @update:model-value="onCodeChange"
        />
        <div v-else class="preview-empty">
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" opacity="0.3">
            <polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>
          </svg>
          <p>No code yet</p>
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { NButton } from 'naive-ui'
import CodeEditor from './CodeEditor.vue'
import { useChatStore } from '../stores/chat.js'
import { updateProject } from '../api/index.js'

const store = useChatStore()
const activeTab = ref('preview')
const previewKey = ref(0)
const codeContent = ref('')
const hasUnsavedChanges = ref(false)

const previewHtml = computed(() => {
  if (!store.currentProject) return null
  return store.currentProject.html_content || ''
})

// Watch for project changes to update code and preview
watch(() => store.currentProject, (project) => {
  if (project) {
    codeContent.value = project.html_content
    hasUnsavedChanges.value = false
    previewKey.value++
  } else {
    codeContent.value = ''
  }
}, { immediate: true })

function refreshPreview() {
  if (hasUnsavedChanges.value && store.currentProject) {
    const pid = store.currentProject.id || store.currentProject.project_id
    if (pid) {
      updateProject(pid, codeContent.value).then(() => {
        store.updateProjectHtml(codeContent.value)
        hasUnsavedChanges.value = false
        previewKey.value++
      })
    }
  }
  previewKey.value++
}

function onCodeChange(value) {
  codeContent.value = value
  hasUnsavedChanges.value = true
}
</script>

<style scoped>
.preview-panel {
  width: 420px;
  min-width: 420px;
  background: var(--bg-primary);
  border-left: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  height: 100vh;
}

.preview-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  border-bottom: 1px solid var(--border-color);
}
.preview-title {
  font-weight: 600;
  font-size: 13px;
  color: var(--text-secondary);
}
.preview-tabs {
  display: flex;
  background: var(--bg-tertiary);
  border-radius: var(--radius-sm);
  padding: 2px;
}
.tab-btn {
  border: none;
  background: transparent;
  font-size: 12px;
  font-weight: 500;
  padding: 4px 12px;
  border-radius: 4px;
  cursor: pointer;
  color: var(--text-secondary);
  font-family: inherit;
  transition: all 0.15s;
}
.tab-btn.active {
  background: var(--bg-primary);
  color: var(--text-primary);
  box-shadow: 0 1px 2px rgba(0,0,0,0.06);
}
.preview-body {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.preview-frame-wrap {
  flex: 1;
  display: flex;
  flex-direction: column;
}
.preview-toolbar {
  display: flex;
  justify-content: flex-end;
  padding: 4px 8px;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-secondary);
}
.preview-frame {
  flex: 1;
  border: none;
  width: 100%;
}
.preview-empty {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: var(--text-tertiary);
  font-size: 13px;
  gap: 12px;
  padding: 24px;
}
.code-editor-wrap {
  flex: 1;
  overflow: hidden;
}
</style>
