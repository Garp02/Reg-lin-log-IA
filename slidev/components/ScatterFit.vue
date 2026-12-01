<script setup lang="ts">
import { computed, ref } from 'vue'
import { ajuste, datos } from '../data/censo'
import { escala, miles } from '../logic/escala'

const props = withDefaults(defineProps<{
  fit?: boolean          // dibujar la recta MCO
  interactive?: boolean  // manijas para mover la recta
  residuals?: boolean    // residuos visibles desde el inicio
}>(), { fit: true, interactive: false, residuals: false })

// Vista univariada: melange_sangre ~ especia_mg_dia, ejes según los datos
const W = 600, H = 330, M = { l: 46, r: 16, t: 12, b: 34 }
const ejeX = escala(Math.max(...datos.map(d => d.especia)))
const ejeY = escala(Math.max(...datos.map(d => d.melange)))
const XMAX = ejeX.max, YMAX = ejeY.max
const sx = (x: number) => M.l + (x / XMAX) * (W - M.l - M.r)
const sy = (y: number) => H - M.b - (y / YMAX) * (H - M.t - M.b)
const syc = (y: number) => sy(Math.min(Math.max(y, 0), YMAX))
const dx = (px: number) => ((px - M.l) / (W - M.l - M.r)) * XMAX
const dy = (py: number) => ((H - M.b - py) / (H - M.t - M.b)) * YMAX

interface Punto { x: number; y: number }
const yMedia = datos.reduce((s, d) => s + d.melange, 0) / datos.length

// Extremos de la recta y = b0 + b1 x recortada al área visible
function recortar(b0: number, b1: number): [Punto, Punto] | null {
  let x0 = 0, x1 = XMAX
  if (b1 !== 0) {
    const xa = (0 - b0) / b1, xb = (YMAX - b0) / b1
    x0 = Math.max(x0, Math.min(xa, xb))
    x1 = Math.min(x1, Math.max(xa, xb))
  }
  else if (b0 < 0 || b0 > YMAX) {
    return null
  }
  if (x0 >= x1) return null
  return [{ x: x0, y: b0 + b1 * x0 }, { x: x1, y: b0 + b1 * x1 }]
}

const inicial: [Punto, Punto] = props.interactive
  ? [{ x: 0, y: yMedia }, { x: XMAX, y: yMedia }]
  : recortar(ajuste.lineal.b0, ajuste.lineal.b1)!
const manijas = ref<[Punto, Punto]>(inicial)
const verResiduos = ref(props.residuals)

const b1 = computed(() => {
  const [a, b] = manijas.value
  return (b.y - a.y) / (b.x - a.x)
})
const b0 = computed(() => manijas.value[0].y - b1.value * manijas.value[0].x)
const segmento = computed(() => recortar(b0.value, b1.value))

const sse = (a: number, b: number) => datos.reduce((s, d) => s + (d.melange - a - b * d.especia) ** 2, 0)
const sseOpt = sse(ajuste.lineal.b0, ajuste.lineal.b1)
const sseActual = computed(() => sse(b0.value, b1.value))
const ratio = computed(() => sseActual.value / sseOpt)

function optimo() {
  manijas.value = recortar(ajuste.lineal.b0, ajuste.lineal.b1)!
  verResiduos.value = true
}

// ---------------------------------------------------------------- arrastre
const svg = ref<SVGSVGElement>()
const activa = ref<number | null>(null)
const MARGEN = 0.04  // fracción de cada eje que se deja libre en las esquinas

// Proyecta un punto (en px del viewBox) al borde más cercano del área de la gráfica
function alPerimetro(px: number, py: number): Punto {
  const izq = M.l, der = W - M.r, arr = M.t, aba = H - M.b
  const cx = Math.min(Math.max(px, izq), der)
  const cy = Math.min(Math.max(py, arr), aba)
  const dist = [cx - izq, der - cx, cy - arr, aba - cy]
  const borde = dist.indexOf(Math.min(...dist))
  const xLibre = Math.min(Math.max(dx(cx), MARGEN * XMAX), (1 - MARGEN) * XMAX)
  const yLibre = Math.min(Math.max(dy(cy), MARGEN * YMAX), (1 - MARGEN) * YMAX)
  if (borde === 0) return { x: 0, y: yLibre }
  if (borde === 1) return { x: XMAX, y: yLibre }
  if (borde === 2) return { x: xLibre, y: YMAX }
  return { x: xLibre, y: 0 }
}

function aViewBox(e: PointerEvent): [number, number] {
  const ctm = svg.value!.getScreenCTM()!.inverse()
  const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(ctm)
  return [p.x, p.y]
}

function iniciar(i: number, e: PointerEvent) {
  activa.value = i
  ;(e.target as Element).setPointerCapture(e.pointerId)
}

function mover(e: PointerEvent) {
  if (activa.value === null) return
  const nuevo = alPerimetro(...aViewBox(e))
  const otra = manijas.value[1 - activa.value]
  // Manijas alineadas en vertical: la pendiente sería infinita, se ignora el movimiento
  if (Math.abs(sx(nuevo.x) - sx(otra.x)) < 2) return
  const copia: [Punto, Punto] = [...manijas.value]
  copia[activa.value] = nuevo
  manijas.value = copia
}

function soltar() {
  activa.value = null
}

const ticksX = ejeX.ticks
const ticksY = ejeY.ticks
</script>

<template>
  <div class="wrap">
    <svg ref="svg" :viewBox="`0 0 ${W} ${H}`" class="plot" :class="{ drag: activa !== null }"
         @pointermove="mover" @pointerup="soltar" @pointercancel="soltar">
      <g class="gridlines">
        <line v-for="t in ticksX" :key="'gx' + t" :x1="sx(t)" :x2="sx(t)" :y1="sy(0)" :y2="sy(YMAX)" />
        <line v-for="t in ticksY" :key="'gy' + t" :x1="sx(0)" :x2="sx(XMAX)" :y1="sy(t)" :y2="sy(t)" />
      </g>
      <rect v-if="interactive" :x="sx(0)" :y="sy(YMAX)" :width="sx(XMAX) - sx(0)" :height="sy(0) - sy(YMAX)" class="frame" />
      <g class="axis">
        <text v-for="t in ticksX" :key="'tx' + t" :x="sx(t)" :y="H - 16" text-anchor="middle">{{ t }}</text>
        <text v-for="t in ticksY" :key="'ty' + t" :x="M.l - 8" :y="sy(t) + 4" text-anchor="end">{{ t }}</text>
        <text :x="(M.l + W - M.r) / 2" :y="H - 1" text-anchor="middle" class="lbl">especia_mg_dia</text>
        <text :x="M.l + 6" :y="M.t + 12" class="lbl">melange_sangre (ng/mL)</text>
      </g>
      <g v-if="(fit || interactive) && verResiduos" class="res">
        <line v-for="(d, i) in datos" :key="'r' + i" :x1="sx(d.especia)" :x2="sx(d.especia)"
              :y1="syc(d.melange)" :y2="syc(b0 + b1 * d.especia)" />
      </g>
      <circle v-for="(d, i) in datos" :key="i" :cx="sx(d.especia)" :cy="sy(d.melange)" r="2.2" class="pt" />
      <line v-if="(fit || interactive) && segmento" :x1="sx(segmento[0].x)" :y1="sy(segmento[0].y)"
            :x2="sx(segmento[1].x)" :y2="sy(segmento[1].y)" class="fitline" :class="{ anim: activa === null }" />
      <g v-if="interactive">
        <circle v-for="(m, i) in manijas" :key="'m' + i" :cx="sx(m.x)" :cy="sy(m.y)" r="9"
                class="handle" :class="{ on: activa === i }"
                @pointerdown.stop.prevent="iniciar(i, $event)" @touchstart.stop />
      </g>
    </svg>

    <div v-if="interactive" class="ctrl" @pointerdown.stop>
      <span>β₀ <b>{{ b0.toFixed(2) }}</b></span>
      <span>β₁ <b>{{ b1.toFixed(3) }}</b></span>
      <label class="chk"><input v-model="verResiduos" type="checkbox"> residuos</label>
      <div class="sse">
        SS<sub>res</sub> = <b>{{ miles(sseActual) }}</b>
        <span :class="ratio < 1.001 ? 'ok' : 'warn'">({{ ratio < 1.001 ? 'mínimo' : `×${ratio.toFixed(2)} del mínimo` }})</span>
      </div>
      <button class="btn" @click="optimo">Ajuste MCO</button>
    </div>
  </div>
</template>

<style scoped>
.wrap { display: flex; flex-direction: column; gap: 0.4rem; }
.plot { width: 100%; height: auto; touch-action: none; user-select: none; }
.plot.drag { cursor: grabbing; }
.gridlines line { stroke: var(--c-grid); stroke-width: 0.6; }
.frame { fill: none; stroke: var(--c-border); stroke-dasharray: 3 5; }
.axis text { fill: var(--c-muted); font-size: 11px; font-family: var(--slidev-code-font-family, monospace); }
.axis .lbl { fill: var(--c-text); font-size: 12px; font-family: inherit; }
.pt { fill: var(--c-lin); fill-opacity: 0.3; stroke: var(--c-lin); stroke-opacity: 0.6; stroke-width: 0.4; }
.res line { stroke: var(--c-err); stroke-opacity: 0.35; stroke-width: 0.8; }
.fitline { stroke: var(--c-strong); stroke-width: 3; stroke-linecap: round; }
.fitline.anim { transition: all 0.25s ease; }
.handle { fill: var(--c-accent); stroke: var(--c-strong); stroke-width: 2; cursor: grab; }
.handle:hover, .handle.on { fill: var(--c-warn); }
.ctrl { display: flex; flex-wrap: wrap; align-items: center; gap: 0.4rem 1.2rem; font-size: 0.78rem; }
.ctrl b { font-variant-numeric: tabular-nums; }
.chk { display: flex; align-items: center; gap: 0.3rem; }
.sse .ok { color: var(--c-ok); }
.sse .warn { color: var(--c-warn); }
</style>
