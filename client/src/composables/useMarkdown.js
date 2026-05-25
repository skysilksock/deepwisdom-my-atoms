import { ref, watch, onUnmounted } from 'vue'
import { marked } from 'marked'
import hljs from 'highlight.js'

marked.setOptions({
  breaks: true,
  gfm: true,
  highlight(code, lang) {
    if (lang && hljs.getLanguage(lang)) {
      return hljs.highlight(code, { language: lang }).value
    }
    return hljs.highlightAuto(code).value
  },
})

export function useMarkdown(contentRef) {
  const renderedHtml = ref('')
  let timer = null
  let lastRender = 0
  const MIN_INTERVAL = 200

  function render() {
    const content = typeof contentRef === 'function' ? contentRef() : contentRef?.value ?? ''
    if (!content) {
      renderedHtml.value = ''
      return
    }
    try {
      renderedHtml.value = marked.parse(content)
    } catch {
      renderedHtml.value = ''
    }
    lastRender = Date.now()
  }

  function scheduleRender() {
    if (timer) clearTimeout(timer)
    const elapsed = Date.now() - lastRender
    const delay = Math.max(0, MIN_INTERVAL - elapsed)
    timer = setTimeout(render, delay)
  }

  // If contentRef is a ref, watch it
  if (contentRef && typeof contentRef === 'object' && 'value' in contentRef) {
    watch(contentRef, () => {
      scheduleRender()
    }, { immediate: true })
  }

  onUnmounted(() => {
    if (timer) clearTimeout(timer)
  })

  return {
    renderedHtml,
    render,
    scheduleRender,
  }
}
