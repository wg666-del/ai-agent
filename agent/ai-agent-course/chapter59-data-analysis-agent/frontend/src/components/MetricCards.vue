<script setup lang="ts">
  import type { MetricItem } from '../types/analysis'

  defineProps<{
    metrics: MetricItem[]
  }>()

    function formatValue(value: number) {
      return new Intl.NumberFormat('zh-CN', {
        maximumFractionDigits: 2,
      }).format(value)
    }
</script>

<template>
  <section class="metric-grid">
    <article
      v-for="metric in metrics"
      :key="metric.name"
      class="metric-card"
      >
      <p>{{ metric.name }}</p>

      <strong>{{ formatValue(metric.value) }}</strong>

      <span>{{ metric.unit }}</span>
    </article>
  </section>
</template>