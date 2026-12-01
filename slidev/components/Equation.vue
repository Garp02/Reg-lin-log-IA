<script setup lang="ts">
withDefaults(defineProps<{ label?: string; color?: 'lin' | 'log' | 'ok' | 'warn' | 'err' | 'accent' }>(), { color: 'lin' })
</script>

<template>
  <div class="eq" :style="{ '--c': `var(--c-${color})` }">
    <div v-if="label" class="eq-label">{{ label }}</div>
    <slot />
  </div>
</template>

<style scoped>
.eq {
  background: color-mix(in srgb, var(--c) 8%, var(--c-surface));
  border-left: 4px solid var(--c);
  border-radius: 0 10px 10px 0;
  padding: 0.5rem 1.2rem;
  margin: 0.6rem 0;
}
.eq-label { font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--c); font-weight: 700; margin-top: 0.3rem; }
.eq :deep(.katex-display) { margin: 0.5rem 0; }
</style>
