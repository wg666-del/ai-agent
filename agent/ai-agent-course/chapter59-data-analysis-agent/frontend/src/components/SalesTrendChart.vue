<script setup lang="ts">
  import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
  import * as echarts from 'echarts'

  import type { ChartData } from '../types/analysis'

  const props = defineProps<{
    chart: ChartData | null
  }>()

    const chartElement = ref<HTMLDivElement | null>(null)

  let chartInstance: echarts.ECharts | null = null

  function renderChart() {
    if (!chartElement.value || !props.chart) return

    if (!chartInstance) {
      chartInstance = echarts.init(chartElement.value)
    }

    chartInstance.setOption({
      title: {
        text: props.chart.title,
      },
      tooltip: {
        trigger: 'axis',
      },
      legend: {
        data: props.chart.series.map(item => item.name),
      },
      xAxis: {
        type: 'category',
        data: props.chart.x_axis,
      },
      yAxis: {
        type: 'value',
        name: '金额',
      },
      series: props.chart.series.map(item => ({
        name: item.name,
        type: 'line',
        smooth: true,
        data: item.data,
      })),
    })
  }

  function handleResize() {
    chartInstance?.resize()
  }

  onMounted(() => {
    renderChart()
    window.addEventListener('resize', handleResize)
  })

  watch(
    () => props.chart,
    () => renderChart(),
    { deep: true },
  )

  onBeforeUnmount(() => {
    window.removeEventListener('resize', handleResize)
    chartInstance?.dispose()
    chartInstance = null
  })
</script>

<template>
  <section class="panel">
    <h2>销售趋势</h2>

    <div
      v-if="chart"
      ref="chartElement"
      class="chart-container"
      />

    <p v-else class="muted">
      完成一次分析后显示图表
    </p>
  </section>
</template>