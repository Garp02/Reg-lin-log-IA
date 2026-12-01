<script setup lang="ts">
withDefaults(defineProps<{
  value: string | number
  label: string
  sub?: string
  color?: 'lin' | 'log' | 'ok' | 'warn' | 'err' | 'accent'
}>(), { color: 'lin' })
</script>

<template>
  <div class="metric" :style="{ '--c': `var(--c-${color})` }">
    <div class="metric-value">{{ value }}</div>
    <div class="metric-label">{{ label }}</div>
    <div v-if="sub" class="metric-sub">{{ sub }}</div>
  </div>
</template>

<style scoped>
.metric {
  background: var(--c-surface);
  border: 1px solid color-mix(in srgb, var(--c) 35%, transparent);
  border-top: 3px solid var(--c);
  border-radius: 12px;
  padding: 0.9rem 1.1rem;
}
.metric-value { font-size: 2rem; font-weight: 700; color: var(--c); font-variant-numeric: tabular-nums; line-height: 1.1; }
.metric-label { font-size: 0.85rem; color: var(--c-text); margin-top: 0.3rem; font-weight: 600; }
.metric-sub { font-size: 0.72rem; color: var(--c-muted); margin-top: 0.2rem; }
</style>
