import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as api from '../api/index.js'

export const useChatStore = defineStore('chat', () => {
  const conversations = ref([])
  const currentConvId = ref(null)
  const messages = ref([])
  const currentProject = ref(null)
  const isStreaming = ref(false)
  const streamContent = ref('')
  const isLoadingMessages = ref(false)

  const currentConv = computed(() =>
    conversations.value.find(c => c.id === currentConvId.value)
  )

  async function loadConversations() {
    conversations.value = await api.getConversations()
  }

  async function createConversation() {
    const conv = await api.createConversation()
    conversations.value.unshift(conv)
    return conv
  }

  async function deleteConversation(id) {
    await api.deleteConversation(id)
    conversations.value = conversations.value.filter(c => c.id !== id)
    if (currentConvId.value === id) {
      currentConvId.value = null
      messages.value = []
      currentProject.value = null
    }
  }

  async function renameConversation(id, title) {
    await api.updateConversation(id, title)
    const conv = conversations.value.find(c => c.id === id)
    if (conv) conv.title = title
  }

  async function loadMessages(convId) {
    isLoadingMessages.value = true
    currentConvId.value = convId
    messages.value = await api.getMessages(convId)
    isLoadingMessages.value = false

    // Try to load latest project
    try {
      currentProject.value = await api.getConversationProject(convId)
    } catch {
      currentProject.value = null
    }
  }

  function setStreaming(val) {
    isStreaming.value = val
  }

  function appendStreamContent(delta) {
    streamContent.value += delta
  }

  function finalizeAssistantMessage() {
    const content = streamContent.value
    if (content) {
      messages.value.push({
        role: 'assistant',
        content,
        created_at: new Date().toISOString(),
      })
    }
    streamContent.value = ''
    isStreaming.value = false
  }

  function setProject(project) {
    currentProject.value = project
  }

  function updateProjectHtml(html) {
    if (currentProject.value) {
      currentProject.value.html_content = html
    }
  }

  return {
    conversations,
    currentConvId,
    messages,
    currentProject,
    isStreaming,
    streamContent,
    isLoadingMessages,
    currentConv,
    loadConversations,
    createConversation,
    deleteConversation,
    renameConversation,
    loadMessages,
    setStreaming,
    appendStreamContent,
    finalizeAssistantMessage,
    setProject,
    updateProjectHtml,
  }
})
