<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue'
import { ajuste, datos } from '../data/censo'

// Descenso de gradiente sobre la log-loss (ojos_ibad ~ especia_mg_dia), igual que reg_log.py:
// estandariza x, itera sobre g y reporta b en la escala original
const MAX = 10000
const TOL = 1e-7
const lr = ref(1)
const iter = ref(0)
const g = ref<[number, number]>([0, 0])
const hist = ref<number[]>([])
let raf = 0

const n = datos.length
const media = datos.reduce((s, d) => s + d.especia, 0) / n
const desv = Math.sqrt(datos.reduce((s, d) => s + (d.especia - media) ** 2, 0) / n)
const z = datos.map(d => (d.especia - media) / desv)
const sig = (t: number) => 1 / (1 + Math.exp(-t))

// Gradiente y log-loss en g actual
function gradiente(): [number, number, number] {
  let g0 = 0, g1 = 0, ll = 0
  datos.forEach((d, i) => {
    const p = sig(g.value[0] + g.value[1] * z[i])
    g0 += p - d.ibad
    g1 += (p - d.ibad) * z[i]
    const pc = Math.min(Math.max(p, 1e-15), 1 - 1e-15)
    ll -= d.ibad * Math.log(pc) + (1 - d.ibad) * Math.log(1 - pc)
  })
  return [ll / n, g0 / n, g1 / n]
}

// Coeficientes en la escala original
const b1 = computed(() => g.value[1] / desv)
const b0 = computed(() => g.value[0] - b1.value * media)

function reiniciar() {
  cancelAnimationFrame(raf)
  iter.value = 0; g.value = [0, 0]; hist.value = []
}
function ejecutar() {
  reiniciar()
  const frame = () => {
    for (let k = 0; k < 20 && iter.value < MAX; k++) {
      const [ll, g0, g1] = gradiente()
      if (iter.value % 5 === 0) hist.value.push(ll)
      // Paro antes de actualizar: iter cuenta pasos, como reg_log.py
      if (Math.hypot(g0, g1) < TOL) return
      g.value = [g.value[0] - lr.value * g0, g.value[1] - lr.value * g1]
      iter.value++
    }
    if (iter.value < MAX) raf = requestAnimationFrame(frame)
  }
  raf = requestAnimationFrame(frame)
}
onBeforeUnmount(() => cancelAnimationFrame(raf))

const W = 420, H = 200, M = { l: 40, r: 10, t: 10, b: 26 }
const llOpt = ajuste.logistica.logloss
const yMax = Math.log(2) + 0.02, yMin = llOpt - 0.03
const path = computed(() => hist.value.map((v, i) => {
  const x = M.l + (Math.log10(i * 5 + 1) / Math.log10(MAX)) * (W - M.l - M.r)
  const y = H - M.b - ((Math.min(v, yMax) - yMin) / (yMax - yMin)) * (H - M.t - M.b)
  return `${x.toFixed(1)},${y.toFixed(1)}`
}).join(' '))
const yOpt = H - M.b - ((llOpt - yMin) / (yMax - yMin)) * (H - M.t - M.b)
</script>

<template>
  <div class="gd">
    <svg :viewBox="`0 0 ${W} ${H}`" class="plot">
      <line :x1="M.l" :x2="W - M.r" :y1="yOpt" :y2="yOpt" class="opt" />
      <text :x="W - M.r" :y="yOpt - 5" text-anchor="end" class="optl">mínimo {{ llOpt.toFixed(4) }}</text>
      <line :x1="M.l" :x2="M.l" :y1="M.t" :y2="H - M.b" class="ax" />
      <line :x1="M.l" :x2="W - M.r" :y1="H - M.b" :y2="H - M.b" class="ax" />
      <text :x="M.l" :y="H - 8" class="tk">1</text>
      <text :x="W - M.r" :y="H - 8" text-anchor="end" class="tk">{{ MAX }} iteraciones (escala log)</text>
      <text :x="M.l - 4" :y="M.t + 8" text-anchor="end" class="tk">0.69</text>
      <polyline :points="path" class="loss" />
    </svg>
    <div class="side" @pointerdown.stop @touchstart.stop>
      <div class="row"><span>pasos</span><b>{{ iter }}</b></div>
      <div class="row"><span>β₀</span><b>{{ b0.toFixed(4) }}</b><em>{{ ajuste.logistica.b0 }}</em></div>
      <div class="row"><span>β₁</span><b>{{ b1.toFixed(4) }}</b><em>{{ ajuste.logistica.b1 }}</em></div>
      <div class="row">
        <span>η</span>
        <select v-model.number="lr"><option :value="0.05">0.05</option><option :value="0.2">0.2</option><option :value="1">1</option></select>
      </div>
      <div class="btns"><button class="btn log" @click="ejecutar">Ejecutar</button><button class="btn ghost" @click="reiniciar">Reiniciar</button></div>
    </div>
  </div>
</template>

<style scoped>
.gd { display: grid; grid-template-columns: 1fr 200px; gap: 1rem; align-items: center; }
.plot { width: 100%; height: auto; }
.ax { stroke: var(--c-border); }
.tk { fill: var(--c-muted); font-size: 10px; font-family: var(--slidev-code-font-family, monospace); }
.opt { stroke: var(--c-ok); stroke-dasharray: 4 4; }
.optl { fill: var(--c-ok); font-size: 10px; }
.loss { fill: none; stroke: var(--c-log); stroke-width: 2.5; }
.side { font-size: 0.8rem; display: flex; flex-direction: column; gap: 0.35rem; }
.row { display: grid; grid-template-columns: 4.5em 1fr auto; gap: 0.4rem; align-items: baseline; }
.row span { color: var(--c-muted); }
.row b { font-variant-numeric: tabular-nums; color: var(--c-log); }
.row em { font-style: normal; font-size: 0.68rem; color: var(--c-ok); }
.btns { display: flex; gap: 0.5rem; margin-top: 0.3rem; }
</style>
