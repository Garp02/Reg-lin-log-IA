<script setup lang="ts">
import { convergencia } from '../data/censo'
import { miles } from '../logic/escala'

// Salidas reales de reg_log.py (modelo completo): exceso de log-loss y norma del gradiente por iteración
const props = withDefaults(defineProps<{ metrica?: 'loss' | 'grad' }>(), { metrica: 'loss' })

const W = 380, H = 230, M = { l: 50, r: 24, t: 12, b: 34 }
const XMAX = 10 ** Math.ceil(Math.log10(convergencia.iter_gd))
const PISO = props.metrica === 'loss' ? 1e-14 : 1e-9
const valor = (p: { loss: number; grad: number }) =>
  Math.max(props.metrica === 'loss' ? p.loss - convergencia.logloss_min : p.grad, PISO)
const YMAX = 1
const lx = (v: number) => M.l + (Math.log10(v) / Math.log10(XMAX)) * (W - M.l - M.r)
const ly = (v: number) => M.t + (Math.log10(YMAX / v) / Math.log10(YMAX / PISO)) * (H - M.t - M.b)

const serie = (pts: { iter: number; loss: number; grad: number }[]) =>
  pts.map(p => `${lx(p.iter).toFixed(1)},${ly(valor(p)).toFixed(1)}`).join(' ')
const gd = serie(convergencia.gd)
const irls = serie(convergencia.irls)
const ultimoIrls = convergencia.irls[convergencia.irls.length - 1]
const ultimoGd = convergencia.gd[convergencia.gd.length - 1]

const ticksX = Array.from({ length: Math.log10(XMAX) + 1 }, (_, i) => 10 ** i)
const ticksY = props.metrica === 'loss' ? [1, 1e-4, 1e-8, 1e-12] : [1, 1e-3, 1e-6, 1e-9]
const potencia = (v: number) => (v === 1 ? '1' : `1e${Math.round(Math.log10(v))}`)
const tol = 1e-7
</script>

<template>
  <svg :viewBox="`0 0 ${W} ${H}`" class="plot">
    <g class="grid">
      <line v-for="t in ticksX" :key="'x' + t" :x1="lx(t)" :x2="lx(t)" :y1="M.t" :y2="H - M.b" />
      <line v-for="t in ticksY" :key="'y' + t" :x1="M.l" :x2="W - M.r" :y1="ly(t)" :y2="ly(t)" />
    </g>
    <template v-if="metrica === 'grad'">
      <line :x1="M.l" :x2="W - M.r" :y1="ly(tol)" :y2="ly(tol)" class="tol" />
      <text :x="lx(150)" :y="ly(tol) + 12" class="toll">tolerancia 1e-7</text>
    </template>
    <polyline :points="gd" class="gd" />
    <polyline :points="irls" class="irls" />
    <circle v-for="p in convergencia.irls" :key="p.iter" :cx="lx(p.iter)" :cy="ly(valor(p))" r="3" class="irlsp" />
    <text :x="lx(ultimoIrls.iter) + 8" :y="ly(valor(ultimoIrls)) - 10" class="lbl-irls">IRLS: {{ convergencia.iter_irls }} pasos</text>
    <text :x="lx(ultimoGd.iter) - 4" :y="ly(valor(ultimoGd)) - 8" text-anchor="end" class="lbl-gd">GD: {{ miles(convergencia.iter_gd) }} pasos</text>
    <g class="axis">
      <text v-for="t in ticksX" :key="'tx' + t" :x="lx(t)" :y="H - 20" text-anchor="middle">{{ miles(t) }}</text>
      <text v-for="t in ticksY" :key="'ty' + t" :x="M.l - 6" :y="ly(t) + 4" text-anchor="end">{{ potencia(t) }}</text>
      <text :x="(M.l + W - M.r) / 2" :y="H - 4" text-anchor="middle" class="t">iteración (escala log)</text>
      <text :x="12" :y="(M.t + H - M.b) / 2" text-anchor="middle" class="t" :transform="`rotate(-90 12 ${(M.t + H - M.b) / 2})`">
        {{ metrica === 'loss' ? 'log-loss - mínimo' : '‖∇J‖' }}
      </text>
    </g>
  </svg>
</template>

<style scoped>
.plot { width: 100%; height: auto; }
.grid line { stroke: var(--c-grid); stroke-width: 0.7; }
.gd { fill: none; stroke: var(--c-warn); stroke-width: 2.5; }
.irls { fill: none; stroke: var(--c-log); stroke-width: 2.5; }
.irlsp { fill: var(--c-log); stroke: var(--c-bg); stroke-width: 1; }
.tol { stroke: var(--c-muted); stroke-dasharray: 4 4; }
.toll { fill: var(--c-muted); font-size: 9.5px; }
.lbl-gd { fill: var(--c-warn); font-size: 11px; font-weight: 700; }
.lbl-irls { fill: var(--c-log); font-size: 11px; font-weight: 700; }
.axis text { fill: var(--c-muted); font-size: 9.5px; font-family: var(--slidev-code-font-family, monospace); }
.axis .t { fill: var(--c-text); font-size: 10.5px; font-family: inherit; }
</style>
