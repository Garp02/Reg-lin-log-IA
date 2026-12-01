<script setup lang="ts">
import { actual, ap, curva, prevalencia } from '../logic/evaluacion'

// Curva precisión-recall; la referencia es la prevalencia (clasificador al azar)
const W = 300, H = 270, M = { l: 40, r: 10, t: 10, b: 34 }
const sx = (v: number) => M.l + v * (W - M.l - M.r)
const sy = (v: number) => H - M.b - v * (H - M.t - M.b)
const puntos = curva.slice(1).map(c => `${sx(c.tpr).toFixed(1)},${sy(c.precision).toFixed(1)}`).join(' ')
const ticks = [0, 0.5, 1]
</script>

<template>
  <svg :viewBox="`0 0 ${W} ${H}`" class="plot">
    <g class="grid">
      <line v-for="t in ticks" :key="'x' + t" :x1="sx(t)" :x2="sx(t)" :y1="sy(0)" :y2="sy(1)" />
      <line v-for="t in ticks" :key="'y' + t" :x1="sx(0)" :x2="sx(1)" :y1="sy(t)" :y2="sy(t)" />
    </g>
    <line :x1="sx(0)" :x2="sx(1)" :y1="sy(prevalencia)" :y2="sy(prevalencia)" class="ref" />
    <text :x="sx(0.98)" :y="sy(prevalencia) - 5" text-anchor="end" class="reflbl">prevalencia {{ prevalencia.toFixed(3) }}</text>
    <polyline :points="puntos" class="curve" />
    <line :x1="sx(0)" :x2="sx(actual.recall)" :y1="sy(actual.precision)" :y2="sy(actual.precision)" class="guide" />
    <circle :cx="sx(actual.recall)" :cy="sy(actual.precision)" r="6" class="pt" />
    <g class="axis">
      <text v-for="t in ticks" :key="'tx' + t" :x="sx(t)" :y="H - 20" text-anchor="middle">{{ t }}</text>
      <text v-for="t in ticks" :key="'ty' + t" :x="M.l - 6" :y="sy(t) + 4" text-anchor="end">{{ t }}</text>
      <text :x="(M.l + W - M.r) / 2" :y="H - 4" text-anchor="middle" class="lbl">recall = VP / (VP + FN)</text>
      <text :x="12" :y="(M.t + H - M.b) / 2" text-anchor="middle" class="lbl" :transform="`rotate(-90 12 ${(M.t + H - M.b) / 2})`">precisión</text>
    </g>
    <text :x="sx(0.06)" :y="sy(0.1)" class="big">AP = {{ ap.toFixed(3) }}</text>
  </svg>
</template>

<style scoped>
.plot { width: 100%; height: auto; }
.grid line { stroke: var(--c-grid); stroke-width: 0.7; }
.ref { stroke: var(--c-muted); stroke-dasharray: 5 5; }
.reflbl { fill: var(--c-muted); font-size: 10px; }
.curve { fill: none; stroke: var(--c-log); stroke-width: 2.5; stroke-linejoin: round; }
.guide { stroke: var(--c-warn); stroke-dasharray: 2 3; }
.pt { fill: var(--c-warn); stroke: var(--c-bg); stroke-width: 2; }
.axis text { fill: var(--c-muted); font-size: 10px; font-family: var(--slidev-code-font-family, monospace); }
.axis .lbl { fill: var(--c-text); font-size: 10.5px; font-family: inherit; }
.big { fill: var(--c-log); font-weight: 700; font-size: 14px; }
</style>
