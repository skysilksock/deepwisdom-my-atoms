<template>
  <div class="questionnaire">
    <div class="q-title">{{ questionnaire.title }}</div>
    <div class="q-items">
      <div v-for="q in questionnaire.questions" :key="q.id" class="q-item">
        <label class="q-label">{{ q.label }}</label>

        <!-- Select -->
        <n-select
          v-if="q.type === 'select'"
          v-model:value="answers[q.id]"
          :options="(q.options || []).map(o => ({ label: o, value: o }))"
          :placeholder="q.placeholder || '请选择...'"
          size="small"
        />

        <!-- Multi-Select -->
        <n-select
          v-else-if="q.type === 'multi-select'"
          v-model:value="answers[q.id]"
          :options="(q.options || []).map(o => ({ label: o, value: o }))"
          multiple
          :placeholder="q.placeholder || '请选择...'"
          size="small"
        />

        <!-- Text -->
        <n-input
          v-else
          v-model:value="answers[q.id]"
          type="textarea"
          :placeholder="q.placeholder || ''"
          :autosize="{ minRows: 1, maxRows: 3 }"
          size="small"
        />
      </div>
    </div>

    <div class="q-actions">
      <n-button
        type="primary"
        size="small"
        :disabled="!canSubmit"
        @click="handleSubmit"
      >
        {{ questionnaire.submitLabel || '确认' }}
      </n-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { NSelect, NInput, NButton } from 'naive-ui'

const props = defineProps({
  questionnaire: { type: Object, required: true },
})

const emit = defineEmits(['submit'])

const answers = ref({})

onMounted(() => {
  // Initialize answers
  for (const q of props.questionnaire.questions) {
    if (q.type === 'multi-select') {
      answers.value[q.id] = []
    } else {
      answers.value[q.id] = ''
    }
  }
})

const canSubmit = computed(() => {
  return props.questionnaire.questions.every(q => {
    const val = answers.value[q.id]
    if (q.type === 'multi-select') {
      return val && val.length > 0
    }
    return val && val.toString().trim() !== ''
  })
})

function handleSubmit() {
  const parts = []
  for (const q of props.questionnaire.questions) {
    const val = answers.value[q.id]
    if (Array.isArray(val)) {
      parts.push(`${q.label}: ${val.join(', ')}`)
    } else {
      parts.push(`${q.label}: ${val}`)
    }
  }
  emit('submit', parts.join('\n'))
}
</script>

<style scoped>
.questionnaire {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  padding: 16px;
  margin-top: 8px;
}
.q-title {
  font-weight: 600;
  font-size: 14px;
  margin-bottom: 14px;
  color: var(--text-primary);
}
.q-items {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.q-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.q-label {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
}
.q-actions {
  margin-top: 14px;
  display: flex;
  justify-content: flex-end;
}
</style>
