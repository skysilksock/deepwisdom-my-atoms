import { ref } from 'vue'
import * as api from '../api/index.js'

export function useSSE() {
  const streaming = ref(false)
  const error = ref(null)
  let abortController = null

  function cancel() {
    if (abortController) {
      abortController.abort()
      abortController = null
    }
  }

  async function sendMessage(convId, message, callbacks = {}) {
    const { onDelta, onProject, onDone, onError } = callbacks

    cancel()
    abortController = new AbortController()
    streaming.value = true
    error.value = null

    try {
      const response = await fetch(`/api/conversations/${convId}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-User-Id': localStorage.getItem('atoms_user_id') || '',
        },
        body: JSON.stringify({ message }),
        signal: abortController.signal,
      })

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`)
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let currentEvent = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })

        while (buffer.includes('\n')) {
          const newlineIdx = buffer.indexOf('\n')
          const line = buffer.slice(0, newlineIdx).trim()
          buffer = buffer.slice(newlineIdx + 1)

          if (line.startsWith('event: ')) {
            currentEvent = line.slice(7)
          } else if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))
              if (currentEvent === 'message' && data.delta) {
                if (onDelta) onDelta(data.delta)
              } else if (currentEvent === 'project') {
                if (onProject) onProject(data)
              } else if (currentEvent === 'done') {
                if (onDone) onDone()
              } else if (currentEvent === 'error') {
                throw new Error(data.error || 'Unknown error')
              }
            } catch (e) {
              if (e.message && !e.message.includes('JSON')) {
                throw e
              }
            }
          }
        }
      }
    } catch (e) {
      if (e.name !== 'AbortError') {
        error.value = e.message
        if (onError) onError(e)
        throw e
      }
    } finally {
      streaming.value = false
    }
  }

  return { streaming, error, sendMessage, cancel }
}
