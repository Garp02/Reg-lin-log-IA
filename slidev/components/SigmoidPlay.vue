<script setup lang="ts">
import { computed, ref } from 'vue'
import { ajuste, datos } from '../data/censo'
import { escala } from '../logic/escala'

const props = withDefaults(defineProps<{
  linear?: boolean       // mostrar modelo de probabilidad lineal
  sigmoid?: boolean      // mostrar curva logística
  interactive?: boolean  // controles β0, β1
}>(), { linear: false, sigmoid: true, interactive: false })

const W = 600, H = 320, M = { l: 44, r: 16, t: 12, b: 34 }
const Y0 = -0.35, Y1 = 1.35
// Vista univariada: ojos_ibad ~ especia_mg_dia
const ejeX = escala(Math.max(...datos.map(d => d.especia)))
const XMAX = ejeX.max
const sx = (x: number) => M.l + (x / XMAX) * (W - M.l - M.r)
const sy = (y: number) => H - M.b - ((y - Y0) / (Y1 - Y0)) * (H - M.t - M.b)

// Modelo de probabilidad lineal (MCO sobre y binaria)
const n = datos.length
const mx = datos.reduce((s, d) => s + d.especia, 0) / n
const my = datos.reduce((s, d) => s + d.ibad, 0) / n
const lb1 = datos.reduce((s, d) => s + (d.especia - mx) * (d.ibad - my), 0)
  / datos.reduce((s, d) => s + (d.especia - mx) ** 2, 0)
const lb0 = my - lb1 * mx
// La recta se corta en el borde superior de la gráfica
const xFinMpl = Math.min(XMAX, (Y1 - lb0) / lb1)

const b0 = ref(props.interactive ? 0 : ajuste.logistica.b0)
const b1 = ref(props.interactive ? 0 : ajuste.logistica.b1)
const sig = (z: number) => 1 / (1 + Math.exp(-z))

const curva = computed(() => {
  const pts: string[] = []
  for (let i = 0; i <= 150; i++) {
    const x = (i / 150) * XMAX
    pts.push(`${sx(x).toFixed(1)},${sy(sig(b0.value + b1.value * x)).toFixed(1)}`)
  }
  return pts.join(' ')
})

const logloss = (a: number, b: number) => -datos.reduce((s, d) => {
  const p = Math.min(Math.max(sig(a + b * d.especia), 1e-15), 1 - 1e-15)
  return s + d.ibad * Math.log(p) + (1 - d.ibad) * Math.log(1 - p)
}, 0) / n
const llOpt = logloss(ajuste.logistica.b0, ajuste.logistica.b1)
const llActual = computed(() => logloss(b0.value, b1.value))

// Jitter determinista para que los puntos no se encimen
const jit = (i: number) => (((i * 9301 + 49297) % 233280) / 233280 - 0.5) * 0.09

function mle() {
  b0.value = ajuste.logistica.b0
  b1.value = ajuste.logistica.b1
}
const ticksX = ejeX.ticks
const ticksY = [0, 0.5, 1]
const umbral = computed(() => (b1.value !== 0 ? -b0.value / b1.value : NaN))
</script>

<template>
  <div class="wrap">
    <svg :viewBox="`0 0 ${W} ${H}`" class="plot">
      <rect :x="sx(0)" :y="sy(1.35)" :width="sx(XMAX) - sx(0)" :height="sy(1) - sy(1.35)" class="out" />
      <rect :x="sx(0)" :y="sy(0)" :width="sx(XMAX) - sx(0)" :height="sy(-0.35) - sy(0)" class="out" />
      <g class="gridlines">
        <line v-for="t in ticksY" :key="'gy' + t" :x1="sx(0)" :x2="sx(XMAX)" :y1="sy(t)" :y2="sy(t)" />
      </g>
      <g class="axis">
        <text v-for="t in ticksX" :key="'tx' + t" :x="sx(t)" :y="H - 16" text-anchor="middle">{{ t }}</text>
        <text v-for="t in ticksY" :key="'ty' + t" :x="M.l - 8" :y="sy(t) + 4" text-anchor="end">{{ t }}</text>
        <text :x="(M.l + W - M.r) / 2" :y="H - 1" text-anchor="middle" class="lbl">especia_mg_dia</text>
        <text :x="M.l + 6" :y="M.t + 12" class="lbl">P(ojos Ibad)</text>
      </g>
      <circle v-for="(d, i) in datos" :key="i" :cx="sx(d.especia)" :cy="sy(d.ibad + jit(i))" r="2.4"
              :class="d.ibad ? 'p1' : 'p0'" />
      <line v-if="linear" :x1="sx(0)" :y1="sy(lb0)" :x2="sx(xFinMpl)" :y2="sy(lb0 + lb1 * xFinMpl)" class="mpl" />
      <polyline v-if="sigmoid || interactive" :points="curva" class="sig" />
      <line v-if="(sigmoid || interactive) && umbral > 0 && umbral < XMAX" :x1="sx(umbral)" :x2="sx(umbral)"
            :y1="sy(0)" :y2="sy(1)" class="thr" />
    </svg>

    <div v-if="interactive" class="ctrl" @pointerdown.stop @touchstart.stop>
      <label>β₀ <input v-model.number="b0" type="range" min="-8" max="2" step="0.01"> <b>{{ b0.toFixed(2) }}</b></label>
      <label>β₁ <input v-model.number="b1" type="range" min="-0.5" max="1.5" step="0.005"> <b>{{ b1.toFixed(3) }}</b></label>
      <div>
        Log-loss = <b>{{ llActual.toFixed(4) }}</b>
        <span :class="llActual - llOpt < 1e-4 ? 'ok' : 'warn'">{{ llActual - llOpt < 1e-4 ? '(mínimo)' : `(mín. ${llOpt.toFixed(4)})` }}</span>
      </div>
      <button class="btn log" @click="mle">Ajuste MLE</button>
    </div>
    <div v-else-if="linear" class="note">
      MPL: p̂ = {{ lb0.toFixed(3) }} + {{ lb1.toFixed(4) }} especia  -  p̂ &gt; 1 cuando especia &gt; {{ ((1 - lb0) / lb1).toFixed(1) }} mg/día
    </div>
  </div>
</template>

<style scoped>
.wrap { display: flex; flex-direction: column; gap: 0.4rem; }
.plot { width: 100%; height: auto; }
.out { fill: var(--c-warn); fill-opacity: 0.12; }
.gridlines line { stroke: var(--c-grid); stroke-width: 0.6; stroke-dasharray: 3 4; }
.axis text { fill: var(--c-muted); font-size: 11px; font-family: var(--slidev-code-font-family, monospace); }
.axis .lbl { fill: var(--c-text); font-size: 12px; font-family: inherit; }
.p0 { fill: var(--c-lin); fill-opacity: 0.35; }
.p1 { fill: var(--c-log); fill-opacity: 0.45; }
.mpl { stroke: var(--c-lin); stroke-width: 3; stroke-dasharray: 8 5; }
.sig { fill: none; stroke: var(--c-strong); stroke-width: 3.5; stroke-linejoin: round; }
.thr { stroke: var(--c-strong); stroke-opacity: 0.5; stroke-dasharray: 2 4; }
.ctrl { display: flex; flex-wrap: wrap; align-items: center; gap: 0.4rem 1.2rem; font-size: 0.78rem; }
.ctrl label { display: flex; align-items: center; gap: 0.4rem; }
.ctrl input[type=range] { width: 120px; accent-color: var(--c-log); }
.ctrl b { font-variant-numeric: tabular-nums; min-width: 3.4em; display: inline-block; }
.ok { color: var(--c-ok); }
.warn { color: var(--c-warn); }
.note { font-size: 0.72rem; color: var(--c-muted); font-family: var(--slidev-code-font-family, monospace); }
</style>
