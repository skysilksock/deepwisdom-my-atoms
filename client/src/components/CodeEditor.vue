<template>
  <div ref="editorContainer" class="editor-container"></div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch, nextTick } from 'vue'
import * as monaco from 'monaco-editor'

const props = defineProps({
  modelValue: { type: String, default: '' },
})

const emit = defineEmits(['update:modelValue'])
const editorContainer = ref(null)
let editor = null
let resizeObserver = null
let contentChangeListener = null

onMounted(async () => {
  await nextTick()

  editor = monaco.editor.create(editorContainer.value, {
    value: props.modelValue,
    language: 'html',
    theme: 'vs',
    fontSize: 13,
    fontFamily: "'DM Mono', 'Fira Code', monospace",
    lineNumbers: 'on',
    minimap: { enabled: false },
    scrollBeyondLastLine: false,
    wordWrap: 'on',
    automaticLayout: false,
    tabSize: 2,
    padding: { top: 8 },
    renderLineHighlight: 'line',
    bracketPairColorization: { enabled: true },
  })

  contentChangeListener = editor.onDidChangeModelContent(() => {
    emit('update:modelValue', editor.getValue())
  })

  // Handle resize manually
  resizeObserver = new ResizeObserver(() => {
    editor?.layout()
  })
  resizeObserver.observe(editorContainer.value)
})

watch(() => props.modelValue, (newVal) => {
  if (editor && newVal !== editor.getValue()) {
    editor.setValue(newVal)
  }
})

onBeforeUnmount(() => {
  contentChangeListener?.dispose()
  resizeObserver?.disconnect()
  editor?.dispose()
})
</script>

<style scoped>
.editor-container {
  width: 100%;
  height: 100%;
}
</style>
