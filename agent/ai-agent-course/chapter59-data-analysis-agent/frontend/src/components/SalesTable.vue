<script setup lang="ts">
  import type { SalesRow } from '../types/analysis'

  defineProps<{
    rows: SalesRow[]
  }>()
    </script>

<template>
  <section class="panel">
    <h2>数据明细</h2>

    <div class="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>分公司</th>
            <th>部门</th>
            <th>员工</th>
            <th>月份</th>
            <th>销售额</th>
            <th>订单量</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="(row, index) in rows" :key="`${row.employee_id}-${row.month}-${index}`">
            <td>{{ row.branch }}</td>
            <td>{{ row.department }}</td>
            <td>{{ row.employee_id }}</td>
            <td>{{ row.month }}</td>
            <td>{{ row.sales.toLocaleString('zh-CN') }}</td>
            <td>{{ row.orders }}</td>
          </tr>

          <tr v-if="rows.length === 0">
            <td colspan="6">暂无数据</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>