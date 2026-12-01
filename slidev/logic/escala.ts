// Eje "redondo" desde 0: paso de 1, 2, 2.5 o 5 por potencia de 10, unas 5 marcas
export function escala(maximo: number, marcas = 5): { max: number; ticks: number[] } {
  const bruto = maximo / marcas
  const potencia = 10 ** Math.floor(Math.log10(bruto))
  const paso = [1, 2, 2.5, 5, 10].map(m => m * potencia).find(p => p >= bruto)!
  const max = Math.ceil(maximo / paso) * paso
  const ticks = Array.from({ length: Math.round(max / paso) + 1 }, (_, i) => +(i * paso).toFixed(10))
  return { max, ticks }
}

// Miles separados por espacio: 1594217 -> '1 594 217'
export function miles(v: number): string {
  return Math.round(v).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ')
}
