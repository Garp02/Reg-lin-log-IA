// Imágenes en public/img/ (optimizadas a 800 px). null: sin imagen, se muestra un recuadro
const IMAGENES: Record<string, string | null> = {
  'Fremen': 'fremen',
  'Atreides': 'atreides',
  'Harkonnen': 'harkonnen',
  'Imperial': 'imperial',
  'Bene Gesserit': 'bene_gesserit',
  'Cofradía': null,
  'Cofradía-Agente': 'agente',
  'Cofradía-Navegante': 'navegante',
  'Tleilaxu': null,
  'Tleilaxu-Ghola': 'ghola',
  'Tleilaxu-Baila Caras': 'baila_caras',
}

// Logos: se muestran completos (contain) en lugar de recortados
export const LOGOS = new Set(['atreides', 'harkonnen', 'imperial'])

export function archivoDe(grupo: string): string | null {
  return IMAGENES[grupo] ?? null
}

export function imagenDe(grupo: string): string | null {
  const archivo = archivoDe(grupo)
  return archivo ? `${import.meta.env.BASE_URL}img/${archivo}.webp` : null
}

// Abreviatura para los recuadros pequeños
export function nombreCorto(grupo: string): string {
  const sub = grupo.includes('-') ? grupo.split('-')[1] : grupo
  return sub.split(' ').map(p => p[0]).join('').toUpperCase()
}
