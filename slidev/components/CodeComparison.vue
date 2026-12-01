<script setup lang="ts">
withDefaults(defineProps<{
  left?: string
  right?: string
  leftColor?: string
  rightColor?: string
}>(), { left: 'Propia', right: 'Biblioteca', leftColor: 'lin', rightColor: 'log' })
</script>

<template>
  <div class="cmp">
    <div class="col">
      <div class="tag" :style="{ color: `var(--c-${leftColor})` }">{{ left }}</div>
      <slot name="left" />
    </div>
    <div class="col">
      <div class="tag" :style="{ color: `var(--c-${rightColor})` }">{{ right }}</div>
      <slot name="right" />
    </div>
  </div>
</template>

<style scoped>
.cmp { display: grid; grid-template-columns: 1fr 1fr; gap: 1.2rem; }
.tag { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 700; margin-bottom: 0.35rem; }
</style>
