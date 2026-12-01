<script setup lang="ts">
import { computed } from 'vue'
import { LOGOS, archivoDe, imagenDe, nombreCorto } from '../logic/facciones'

// Icono de facción o subfacción; si no hay imagen, recuadro con el nombre
const props = withDefaults(defineProps<{ grupo: string; size?: number; label?: boolean }>(), { size: 22, label: false })
const img = computed(() => imagenDe(props.grupo))
const corto = computed(() => nombreCorto(props.grupo))
const esLogo = computed(() => LOGOS.has(archivoDe(props.grupo) ?? ''))
</script>

<template>
  <span class="fi" :title="grupo">
    <img v-if="img" :src="img" :alt="grupo" :class="{ logo: esLogo }" :style="{ width: `${size}px`, height: `${size}px` }">
    <span v-else class="ph" :style="{ minWidth: `${size}px`, height: `${size}px`, fontSize: `${Math.max(size * 0.3, 7)}px` }">{{ corto }}</span>
    <span v-if="label" class="lbl">{{ grupo }}</span>
  </span>
</template>

<style scoped>
.fi { display: inline-flex; align-items: center; gap: 0.35rem; vertical-align: middle; }
img { object-fit: cover; border-radius: 50%; border: 1px solid var(--c-border); background: var(--c-surface); }
img.logo { object-fit: contain; padding: 2px; }
.ph {
  display: inline-grid; place-items: center; padding: 0 3px; border-radius: 4px;
  border: 1px dashed var(--c-border); color: var(--c-muted); background: var(--c-surface);
  font-weight: 700; line-height: 1; text-align: center;
}
.lbl { white-space: nowrap; }
</style>
