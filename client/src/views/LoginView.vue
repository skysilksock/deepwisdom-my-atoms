<template>
  <div class="login-page">
    <div class="login-card">
      <div class="login-logo">
        <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
          <circle cx="16" cy="16" r="14" stroke="currentColor" stroke-width="2"/>
          <circle cx="16" cy="12" r="3" fill="currentColor"/>
          <path d="M9 24c0-3.866 3.134-7 7-7s7 3.134 7 7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        <span class="login-brand">Atoms</span>
      </div>
      <p class="login-desc">Enter your name to start building</p>
      <n-input
        v-model:value="username"
        size="large"
        placeholder="Your name..."
        :disabled="loading"
        @keyup.enter="doLogin"
        clearable
      />
      <n-button
        type="primary"
        size="large"
        block
        :loading="loading"
        :disabled="!username.trim()"
        @click="doLogin"
        class="login-btn"
      >
        Get Started
      </n-button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { NInput, NButton } from 'naive-ui'
import * as api from '../api/index.js'

const router = useRouter()
const username = ref('')
const loading = ref(false)

async function doLogin() {
  if (!username.value.trim()) return
  loading.value = true
  try {
    await api.login(username.value.trim())
    router.push('/chat')
  } catch {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-secondary);
}
.login-card {
  width: 380px;
  padding: 40px 36px;
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  box-shadow: 0 1px 3px rgba(0,0,0,0.04), 0 1px 2px rgba(0,0,0,0.06);
}
.login-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
  color: var(--text-primary);
}
.login-brand {
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.03em;
}
.login-desc {
  color: var(--text-secondary);
  font-size: 14px;
  margin-bottom: 24px;
}
.login-btn {
  margin-top: 16px;
}
</style>
