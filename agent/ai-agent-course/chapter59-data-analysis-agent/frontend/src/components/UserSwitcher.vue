<script setup lang="ts">
  import type { DemoUser } from '../types/analysis'

  defineProps<{
    users: DemoUser[]
      modelValue: string
  }>()

    const emit = defineEmits<{
    'update:modelValue': [value: string]
  }>()
    </script>

<template>
  <label class="user-switcher">
    <span>演示身份</span>

    <select
      :value="modelValue"
      @change="emit('update:modelValue', ($event.target as HTMLSelectElement).value)"
      >
      <option
        v-for="user in users"
        :key="user.user_id"
        :value="user.user_id"
        >
        {{ user.user_id }} · {{ user.role }}
      </option>
    </select>
  </label>
</template>