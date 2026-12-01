<script setup lang="ts">
withDefaults(defineProps<{ year: string; title: string; color?: 'lin' | 'log' | 'ok' | 'warn' | 'err' | 'accent' }>(), { color: 'lin' })
</script>

<template>
  <div class="item" :style="{ '--c': `var(--c-${color})` }">
    <div class="dot" />
    <div class="year">{{ year }}</div>
    <div class="title">{{ title }}</div>
    <div class="text"><slot /></div>
  </div>
</template>

<style scoped>
.item { position: relative; padding-top: 1.6rem; }
.dot {
  position: absolute; top: 0; left: 0;
  width: 14px; height: 14px; border-radius: 50%;
  background: var(--c); box-shadow: 0 0 0 4px color-mix(in srgb, var(--c) 25%, transparent);
}
.year { font-size: 1.35rem; font-weight: 800; color: var(--c); font-variant-numeric: tabular-nums; }
.title { font-size: 0.85rem; font-weight: 700; color: var(--c-text); margin-top: 0.1rem; }
.text { font-size: 0.72rem; color: var(--c-muted); line-height: 1.35; margin-top: 0.3rem; }
</style>
