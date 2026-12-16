<script setup lang="ts">
  import { onMounted, ref } from 'vue'

  import {
    fetchDemoUsers,
    runAnalysis,
  } from './api/analysis'

  import AnalysisForm from './components/AnalysisForm.vue'
  import AnalysisReport from './components/AnalysisReport.vue'
  import MetricCards from './components/MetricCards.vue'
  import SalesTable from './components/SalesTable.vue'
  import SalesTrendChart from './components/SalesTrendChart.vue'
  import UserSwitcher from './components/UserSwitcher.vue'

  import type {
    AnalysisResponse,
      DemoUser,
      } from './types/analysis'

  const users = ref<DemoUser[]>([])
    const currentUserId = ref('employee_001')

  const result = ref<AnalysisResponse | null>(null)
  const loading = ref(false)
  const errorMessage = ref('')

  onMounted(async () => {
    try {
      users.value = await fetchDemoUsers()

      if (users.value.length > 0) {
        currentUserId.value = users.value[0].user_id
      }
    } catch {
      errorMessage.value = '无法连接后端，请确认 FastAPI 已启动。'
    }
  })

  async function handleAnalysis(question: string) {
    loading.value = true
    errorMessage.value = ''

    try {
      result.value = await runAnalysis(
        question,
        currentUserId.value,
      )
    } catch (error: any) {
      errorMessage.value =
        error?.response?.data?.detail
        ?? error?.message
        ?? '分析失败，请稍后重试。'
    } finally {
      loading.value = false
    }
  }
</script>

<template>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-icon">AI</div>

        <div>
          <strong>DataPilot</strong>
          <span>企业智能分析</span>
        </div>
      </div>

      <nav>
        <a class="nav-item active">经营分析</a>
        <a class="nav-item">数据查询</a>
        <a class="nav-item">分析历史</a>
      </nav>

      <div class="sidebar-footer">
        LangChain · LangGraph
      </div>
    </aside>

    <main class="main-content">
      <header class="topbar">
        <div>
          <h1>企业 AI 数据分析平台</h1>
          <p>让经营数据分析更简单</p>
        </div>

        <UserSwitcher
          v-model="currentUserId"
          :users="users"
          />
      </header>

      <section class="welcome">
        <div>
          <p class="eyebrow">AI BUSINESS ANALYTICS</p>
          <h2>你好，今天想分析什么？</h2>
          <p>
            使用自然语言查询经营指标，查看数据趋势与分析建议。
          </p>
        </div>
      </section>

      <AnalysisForm @submit="handleAnalysis" />

      <div v-if="loading" class="loading-state">
        <span class="spinner" />
        <span>正在查询数据并生成分析报告，请稍候……</span>
      </div>

      <div v-if="errorMessage" class="error-message">
        {{ errorMessage }}
      </div>

      <template v-if="result">
        <div class="scope-notice">
          当前数据范围：{{ result.scope_description }}
        </div>

        <MetricCards :metrics="result.metrics" />

        <SalesTrendChart :chart="result.chart" />

        <SalesTable :rows="result.rows" />

        <AnalysisReport
          :report="result.report"
          :workflow="result.workflow"
          />
      </template>

      <footer class="page-footer">
        Enterprise AI Data Analysis · 教学演示版本
      </footer>
    </main>
  </div>
</template>