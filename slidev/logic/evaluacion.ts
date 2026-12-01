import { computed, ref } from 'vue'
import { datos, evaluacion } from '../data/censo'

// Umbral compartido por ROCCurve, PRCurve y ConfusionMatrix
export const umbral = ref(0.5)

const n1 = datos.reduce((s, d) => s + d.ibad, 0)
const n0 = datos.length - n1
export const prevalencia = n1 / datos.length
export const lineaBase = Math.max(prevalencia, 1 - prevalencia)
export const { auc, ap } = evaluacion

export interface Punto { t: number; fpr: number; tpr: number; precision: number }

// Curvas: se recorre p de mayor a menor; cada valor distinto de p es un umbral
const orden = [...datos].sort((a, b) => b.p - a.p)
export const curva: Punto[] = [{ t: 1, fpr: 0, tpr: 0, precision: 1 }]
let vp = 0
let fp = 0
orden.forEach((d, i) => {
  if (d.ibad) vp++
  else fp++
  if (i === orden.length - 1 || orden[i + 1].p !== d.p)
    curva.push({ t: d.p, fpr: fp / n0, tpr: vp / n1, precision: vp / (vp + fp) })
})

export function confusion(t: number) {
  let VP = 0, FP = 0, FN = 0, VN = 0
  for (const d of datos) {
    const pred = d.p >= t
    if (pred && d.ibad) VP++
    else if (pred) FP++
    else if (d.ibad) FN++
    else VN++
  }
  return { VP, FP, FN, VN }
}

export const actual = computed(() => {
  const c = confusion(umbral.value)
  const pred1 = c.VP + c.FP
  return {
    ...c,
    precision: pred1 ? c.VP / pred1 : 1,
    recall: c.VP / n1,
    fpr: c.FP / n0,
    exactitud: (c.VP + c.VN) / datos.length,
  }
})
