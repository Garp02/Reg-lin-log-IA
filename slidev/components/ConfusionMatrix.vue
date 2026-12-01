<script setup lang="ts">
import { computed } from 'vue'
import { actual, lineaBase } from '../logic/evaluacion'

// Mapa de calor 2x2: filas = clase real, columnas = predicción; intensidad = % de la fila
const celdas = computed(() => {
  const a = actual.value
  const real0 = a.VN + a.FP
  const real1 = a.FN + a.VP
  return [
    { etiqueta: 'VN', n: a.VN, pct: a.VN / real0, acierto: true, desc: 'sin Ibad, predicho sin Ibad' },
    { etiqueta: 'FP', n: a.FP, pct: a.FP / real0, acierto: false, desc: 'sin Ibad, predicho con Ibad' },
    { etiqueta: 'FN', n: a.FN, pct: a.FN / real1, acierto: false, desc: 'con Ibad, predicho sin Ibad' },
    { etiqueta: 'VP', n: a.VP, pct: a.VP / real1, acierto: true, desc: 'con Ibad, predicho con Ibad' },
  ]
})
const fondo = (pct: number, acierto: boolean) =>
  `color-mix(in srgb, var(--c-${acierto ? 'ok' : 'err'}) ${Math.round(10 + pct * 40)}%, var(--c-surface))`
</script>

<template>
  <div class="cm">
    <div class="hm">
      <div />
      <div class="hd">Pred 0</div>
      <div class="hd">Pred 1</div>
      <template v-for="(fila, i) in [0, 1]" :key="fila">
        <div class="hd row">Real {{ fila }}</div>
        <div v-for="c in celdas.slice(i * 2, i * 2 + 2)" :key="c.etiqueta" class="cell"
             :style="{ background: fondo(c.pct, c.acierto) }" :title="c.desc">
          <span class="tag">{{ c.etiqueta }}</span>
          <span class="n">{{ c.n }}</span>
          <span class="pct">{{ (c.pct * 100).toFixed(1) }} % de la fila</span>
        </div>
      </template>
    </div>
    <div class="metrics">
      <div class="m"><span>Exactitud</span><b>{{ actual.exactitud.toFixed(3) }}</b>
        <em :class="actual.exactitud > lineaBase ? 'ok' : 'err'">
          {{ actual.exactitud > lineaBase ? '+' : '' }}{{ ((actual.exactitud - lineaBase) * 100).toFixed(1) }} pts frente a la línea base
        </em>
      </div>
      <div class="m"><span>Línea base</span><b class="muted">{{ lineaBase.toFixed(3) }}</b><em>predecir siempre «sin Ibad»</em></div>
      <div class="m"><span>Precisión</span><b class="log">{{ actual.precision.toFixed(3) }}</b><em>VP / (VP + FP)</em></div>
      <div class="m"><span>Recall</span><b class="log">{{ actual.recall.toFixed(3) }}</b><em>VP / (VP + FN)</em></div>
    </div>
  </div>
</template>

<style scoped>
.cm { display: grid; grid-template-columns: 1.15fr 1fr; gap: 1.2rem; align-items: center; }
.hm { display: grid; grid-template-columns: auto 1fr 1fr; gap: 6px; }
.hd { font-size: 0.72rem; color: var(--c-muted); text-align: center; align-self: end; }
.hd.row { align-self: center; text-align: right; padding-right: 0.3rem; }
.cell {
  border-radius: 8px; padding: 0.5rem 0.6rem; min-height: 92px; display: flex; flex-direction: column;
  justify-content: center; align-items: center; transition: background 0.2s ease; border: 1px solid var(--c-border-soft);
}
.tag { font-size: 0.68rem; font-weight: 700; letter-spacing: 0.08em; color: var(--c-strong); }
.n { font-size: 1.7rem; font-weight: 800; color: var(--c-strong); font-variant-numeric: tabular-nums; line-height: 1.1; }
.pct { font-size: 0.66rem; color: var(--c-strong); opacity: 0.9; }
.metrics { display: flex; flex-direction: column; gap: 0.45rem; }
.m { display: grid; grid-template-columns: 5.5rem auto; column-gap: 0.6rem; align-items: baseline; }
.m span { font-size: 0.78rem; color: var(--c-muted); }
.m b { font-size: 1.25rem; font-variant-numeric: tabular-nums; }
.m em { grid-column: 2; font-style: normal; font-size: 0.66rem; color: var(--c-muted); }
.m em.ok { color: var(--c-ok); }
.m em.err { color: var(--c-err); }
</style>
