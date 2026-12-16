<script setup lang="ts">
  import { ref } from 'vue'

  const emit = defineEmits<{
    submit: [question: string]
  }>()

    const question = ref(
      '分析 2026 年 1 月到 3 月的销售表现，找出变化趋势并给出建议。',
    )

  function submit() {
    const value = question.value.trim()

    if (!value) return

    emit('submit', value)
  }
</script>

<template>
  <section class="panel">
    <h2>经营数据分析</h2>

    <textarea
      v-model="question"
      rows="3"
      placeholder="例如：分析华东分公司最近三个月的销售表现"
      />

    <div class="form-actions">
      <button @click="submit">
        开始分析
      </button>
    </div>
  </section>
</template>