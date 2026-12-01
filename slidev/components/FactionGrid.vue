<script setup lang="ts">
import { grupos } from '../data/censo'
import { LOGOS, archivoDe, imagenDe } from '../logic/facciones'
import FactionIcon from './FactionIcon.vue'

// Una tarjeta por facción; Cofradía y Tleilaxu muestran sus subfacciones
const FACCIONES = [
  { nombre: 'Fremen', planeta: 'Arrakis' },
  { nombre: 'Atreides', planeta: 'Caladan' },
  { nombre: 'Harkonnen', planeta: 'Giedi Prime' },
  { nombre: 'Imperial', planeta: 'Kaitain' },
  { nombre: 'Bene Gesserit', planeta: 'Wallach IX' },
  { nombre: 'Cofradía', planeta: 'Ix' },
  { nombre: 'Tleilaxu', planeta: 'Tleilax' },
]

const tarjetas = FACCIONES.map((f) => {
  const subs = grupos.filter(g => g.grupo === f.nombre || g.grupo.startsWith(`${f.nombre}-`))
  const n = subs.reduce((s, g) => s + g.n, 0)
  return {
    ...f,
    n,
    ibad: subs.reduce((s, g) => s + g.ibad * g.n, 0) / n,
    especia: subs.reduce((s, g) => s + g.especia * g.n, 0) / n,
    subs: subs.filter(g => g.grupo.includes('-')),
    img: imagenDe(f.nombre),
    // Sin imagen de facción: se muestran las de sus subfacciones
    imgsSub: subs.filter(g => g.grupo.includes('-')).map(g => imagenDe(g.grupo)).filter(Boolean) as string[],
    logo: LOGOS.has(archivoDe(f.nombre) ?? ''),
  }
})
</script>

<template>
  <div class="grid-f">
    <div v-for="t in tarjetas" :key="t.nombre" class="fc">
      <div class="img" :class="{ logo: t.logo }">
        <img v-if="t.img" :src="t.img" :alt="t.nombre">
        <div v-else-if="t.imgsSub.length" class="split">
          <img v-for="s in t.imgsSub" :key="s" :src="s" :alt="t.nombre">
        </div>
        <div v-else class="ph">{{ t.nombre }}</div>
      </div>
      <div class="body">
        <div class="name">{{ t.nombre }}</div>
        <div class="meta">{{ t.planeta }}<br>n = {{ t.n }}</div>
        <div class="stats">
          <span><b class="log">{{ (t.ibad * 100).toFixed(0) }} %</b> Ibad</span>
          <span><b class="lin">{{ t.especia.toFixed(1) }}</b> mg/día</span>
        </div>
        <div v-for="s in t.subs" :key="s.grupo" class="sub">
          <FactionIcon :grupo="s.grupo" :size="18" />
          <span class="sname">{{ s.grupo.split('-')[1] }}</span>
          <span class="muted">{{ s.n }} - {{ s.especia.toFixed(1) }} mg</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.grid-f { display: grid; grid-template-columns: repeat(7, 1fr); gap: 0.55rem; }
.fc { background: var(--c-surface); border: 1px solid var(--c-border-soft); border-radius: 10px; overflow: hidden; display: flex; flex-direction: column; }
.img { height: 92px; background: var(--c-surface-2); border-bottom: 2px solid var(--c-border); }
.img img { width: 100%; height: 100%; object-fit: cover; object-position: center 25%; }
.split { display: grid; grid-template-columns: 1fr 1fr; height: 100%; gap: 2px; }
.split img { min-width: 0; }
.img.logo { background: transparent; }
.img.logo img { object-fit: contain; padding: 10px; }
.ph { height: 100%; display: grid; place-items: center; border: 1px dashed var(--c-border); color: var(--c-muted); font-size: 0.7rem; }
.body { padding: 0.4rem 0.5rem 0.5rem; font-size: 0.66rem; line-height: 1.3; }
.name { font-size: 0.82rem; font-weight: 700; color: var(--c-strong); }
.meta { color: var(--c-muted); }
.stats { display: flex; flex-direction: column; margin-top: 0.2rem; }
.stats b { font-variant-numeric: tabular-nums; font-size: 0.78rem; }
.sub { display: grid; grid-template-columns: auto 1fr; column-gap: 0.3rem; align-items: center; margin-top: 0.3rem; padding-top: 0.25rem; border-top: 1px solid var(--c-border-soft); }
.sub .muted { grid-column: 2; font-size: 0.6rem; }
.sname { font-weight: 600; }
</style>
