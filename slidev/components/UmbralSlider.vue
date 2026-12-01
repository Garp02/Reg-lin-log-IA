<script setup lang="ts">
import { actual, umbral } from '../logic/evaluacion'

// Control del umbral compartido; detiene la propagación para no cambiar de diapositiva
withDefaults(defineProps<{ resumen?: boolean }>(), { resumen: true })
</script>

<template>
  <div class="us" @pointerdown.stop @touchstart.stop @keydown.stop>
    <label>
      umbral <b>{{ umbral.toFixed(2) }}</b>
      <input v-model.number="umbral" type="range" min="0.02" max="0.98" step="0.01">
    </label>
    <button class="btn ghost" @click="umbral = 0.5">0.5</button>
    <span v-if="resumen" class="r">
      precisión <b class="log">{{ actual.precision.toFixed(3) }}</b>
      recall <b class="log">{{ actual.recall.toFixed(3) }}</b>
      FPR <b class="err">{{ actual.fpr.toFixed(3) }}</b>
    </span>
  </div>
</template>

<style scoped>
.us { display: flex; align-items: center; gap: 0.8rem; font-size: 0.8rem; flex-wrap: wrap; }
label { display: flex; align-items: center; gap: 0.5rem; }
label b { font-variant-numeric: tabular-nums; color: var(--c-warn); min-width: 2.4em; }
input { width: 220px; accent-color: var(--c-warn); }
.r { display: flex; gap: 0.45rem; align-items: baseline; color: var(--c-muted); }
.r b { font-variant-numeric: tabular-nums; margin-right: 0.4rem; }
.btn { font-size: 0.72rem; padding: 0 0.5rem; }
</style>
