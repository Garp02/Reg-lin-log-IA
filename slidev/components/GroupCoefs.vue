<script setup lang="ts">
import { grupos } from '../data/censo'
import FactionIcon from './FactionIcon.vue'

// Coeficiente de cada grupo frente a Fremen (modelo completo); en la logística se muestra e^β
const props = withDefaults(defineProps<{ modelo?: 'lin' | 'log' }>(), { modelo: 'lin' })

const filas = grupos
  .filter(g => g.grupo !== 'Fremen')
  .map(g => ({ ...g, b: props.modelo === 'lin' ? g.b_lin : g.b_log }))
  .sort((a, b) => b.b - a.b)
const texto = (b: number) => (props.modelo === 'lin'
  ? `${b >= 0 ? '+' : '−'}${Math.abs(b).toFixed(2)}`
  : `× ${Math.exp(b).toFixed(2)}`)
const nombre = (g: string) => (g.includes('-') ? g.split('-')[1] : g)
</script>

<template>
  <div class="gc">
    <div class="ref"><FactionIcon grupo="Fremen" :size="26" /><span>Fremen<br><b>referencia</b></span></div>
    <div v-for="f in filas" :key="f.grupo" class="chip" :class="f.b >= 0 ? 'pos' : 'neg'">
      <FactionIcon :grupo="f.grupo" :size="26" />
      <span>{{ nombre(f.grupo) }}<br><b :class="modelo">{{ texto(f.b) }}</b></span>
    </div>
  </div>
</template>

<style scoped>
.gc { display: grid; grid-template-columns: repeat(9, 1fr); gap: 0.35rem; }
.chip, .ref {
  display: flex; align-items: center; gap: 0.35rem; padding: 0.3rem 0.4rem; border-radius: 8px;
  background: var(--c-surface); border: 1px solid var(--c-border-soft); font-size: 0.62rem; line-height: 1.2;
}
.ref { border-style: dashed; color: var(--c-muted); }
.chip b, .ref b { font-size: 0.8rem; font-variant-numeric: tabular-nums; }
.ref b { font-size: 0.62rem; color: var(--c-muted); }
b.lin { color: var(--c-lin); }
b.log { color: var(--c-log); }
.chip.neg { border-color: color-mix(in srgb, var(--c-err) 45%, transparent); }
</style>
