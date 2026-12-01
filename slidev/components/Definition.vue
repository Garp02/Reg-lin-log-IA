<script setup lang="ts">
// Recuadro de definición: término, traducción opcional y texto con fórmula (slot en markdown)
withDefaults(defineProps<{
  term: string
  en?: string
  color?: 'lin' | 'log' | 'ok' | 'warn' | 'err' | 'accent'
}>(), { color: 'accent' })
</script>

<template>
  <div class="def" :style="{ '--c': `var(--c-${color})` }">
    <div class="def-term">
      <span class="def-tag">Definición</span>
      <b>{{ term }}</b>
      <span v-if="en" class="def-en">{{ en }}</span>
    </div>
    <div class="def-body"><slot /></div>
  </div>
</template>

<style scoped>
.def {
  background: color-mix(in srgb, var(--c) 7%, var(--c-surface));
  border: 1px solid color-mix(in srgb, var(--c) 40%, transparent);
  border-left: 3px solid var(--c);
  border-radius: 0 8px 8px 0;
  padding: 0.3rem 0.65rem 0.35rem;
  margin: 0.3rem 0;
  font-size: 0.74rem;
  line-height: 1.35;
}
.def-term { display: flex; align-items: baseline; gap: 0.4rem; flex-wrap: wrap; }
.def-tag { font-size: 0.56rem; letter-spacing: 0.1em; text-transform: uppercase; color: var(--c-muted); }
.def-term b { color: var(--c-strong); font-size: 0.8rem; }
.def-en { font-size: 0.64rem; color: var(--c-muted); font-style: italic; }
.def-body :deep(p) { margin: 0.1rem 0 0; font-size: inherit; line-height: inherit; }
.def-body :deep(.katex) { font-size: 1em; }
.def-body :deep(.katex-display) { margin: 0.15rem 0 0; }
</style>
