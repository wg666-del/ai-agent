<script setup lang="ts">
  defineProps<{
    report: string
      workflow: string[]
    }>()
      </script>

<template>
  <section class="panel">
    <h2>AI 分析报告</h2>

    <ol class="workflow-list">
      <li
        v-for="(step, index) in workflow"
        :key="index"
        >
        {{ step }}
      </li>
    </ol>

    <pre class="report-content">{{ report || '完成分析后显示报告' }}</pre>
  </section>
</template>