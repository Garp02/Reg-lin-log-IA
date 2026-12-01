<script setup lang="ts">
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'

// $nav: contexto de la diapositiva que se dibuja (también al exportar)
const { $nav } = useSlideContext()
const currentPage = computed(() => $nav.value.currentPage)
const total = computed(() => $nav.value.total)
const currentLayout = computed(() => $nav.value.currentLayout)
const slides = computed(() => $nav.value.slides)

// Un bloque empieza en cada diapositiva con layout: section; el ancho es proporcional a sus minutos
const BLOQUES = ['Historia', 'Matemáticas', 'Propiedades', 'Demo', 'Cierre']
const MINUTOS = [4, 15, 9, 17, 5]
const inicios = computed(() => slides.value
  .filter(s => s.meta?.slide?.frontmatter?.layout === 'section')
  .map(s => s.no))

const bloques = computed(() => BLOQUES.map((nombre, i) => {
  const desde = inicios.value[i] ?? total.value
  const hasta = (inicios.value[i + 1] ?? total.value + 1) - 1
  const avance = Math.min(Math.max((currentPage.value - desde + 1) / (hasta - desde + 1), 0), 1)
  return { nombre, minutos: MINUTOS[i], desde, hasta, avance, actual: currentPage.value >= desde && currentPage.value <= hasta }
}))

// Sin barra en la portada ni en las dos últimas (¿Preguntas? y Kahoot)
const visible = computed(() => currentLayout.value !== 'cover' && currentPage.value < total.value - 1)
</script>

<template>
  <div v-if="visible" class="progreso">
    <div v-for="b in bloques" :key="b.nombre" class="bloque" :class="{ actual: b.actual }"
         :style="{ flexGrow: b.minutos }">
      <div class="barra"><div class="relleno" :style="{ width: `${b.avance * 100}%` }" /></div>
      <span class="nombre">{{ b.nombre }}</span>
    </div>
    <span class="num">{{ currentPage }} / {{ total }}</span>
  </div>
</template>

<style scoped>
.progreso {
  position: absolute; left: 3.2rem; right: 1.2rem; bottom: 0.55rem;
  display: flex; align-items: flex-end; gap: 4px; pointer-events: none; z-index: 20;
}
.bloque { display: flex; flex-direction: column; gap: 2px; flex-basis: 0; min-width: 0; }
.barra { height: 3px; border-radius: 2px; background: var(--c-border-soft); overflow: hidden; }
.relleno { height: 100%; background: var(--c-border); transition: width 0.3s ease; }
.bloque.actual .relleno { background: var(--c-lin); }
.nombre { font-size: 0.55rem; letter-spacing: 0.06em; text-transform: uppercase; color: var(--c-muted); opacity: 0.55; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.bloque.actual .nombre { color: var(--c-lin); opacity: 1; font-weight: 700; }
.num { font-size: 0.62rem; color: var(--c-muted); margin-left: 0.6rem; font-variant-numeric: tabular-nums; }
</style>
