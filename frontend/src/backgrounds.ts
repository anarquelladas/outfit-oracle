// Fondos del collage. Todo se genera por codigo (degradados y ruido), asi que no hay imagenes con derechos de terceros.
export interface Preset { id: string; label: string }

export const PRESETS: Preset[] = [
  { id: 'aura-rose', label: 'Rose aura' }, { id: 'aura-peach', label: 'Peach aura' }, { id: 'aura-dusk', label: 'Dusk aura' },
  { id: 'aura-sage', label: 'Sage aura' }, { id: 'aura-blue', label: 'Midnight aura' }, { id: 'aura-blood', label: 'Blood aura' },
  { id: 'night', label: 'Starry night' }, { id: 'paper', label: 'Old paper' }, { id: 'velvet', label: 'Red velvet' },
  { id: 'bone', label: 'Bone' }, { id: 'ink', label: 'Ink' },
]

const AURAS: Record<string, [string, string, string]> = {
  'aura-rose': ['#f6b8d8', '#e87aa6', '#fbe4ec'],
  'aura-peach': ['#ffd9b0', '#ff8f7a', '#fff1e4'],
  'aura-dusk': ['#ffb27a', '#7a4fa8', '#2a1b4d'],
  'aura-sage': ['#d7e4c0', '#7ea184', '#33463a'],
  'aura-blue': ['#7aa2ff', '#2b2f9a', '#0b0b2e'],
  'aura-blood': ['#b4283c', '#5b0f1c', '#140508'],
}

function noise(ctx: CanvasRenderingContext2D, w: number, h: number, amount: number) {
  const d = ctx.getImageData(0, 0, w, h)
  for (let i = 0; i < d.data.length; i += 4) {
    const n = (Math.random() - 0.5) * amount
    d.data[i] += n; d.data[i + 1] += n; d.data[i + 2] += n
  }
  ctx.putImageData(d, 0, 0)
}

/** Dibuja el fondo en un canvas del tamano del collage. */
export function drawBackground(kind: string, value: string, w: number, h: number): HTMLCanvasElement {
  const c = document.createElement('canvas'); c.width = w; c.height = h
  const ctx = c.getContext('2d')!
  const fill = (color: string) => { ctx.fillStyle = color; ctx.fillRect(0, 0, w, h) }
  if (kind === 'color') { fill(value); return c }
  const aura = AURAS[value]
  if (aura) {
    const g = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, Math.hypot(w, h) / 2)
    g.addColorStop(0, aura[0]); g.addColorStop(0.45, aura[1]); g.addColorStop(1, aura[2])
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h)
    noise(ctx, w, h, 10)
    return c
  }
  if (value === 'night') {
    const g = ctx.createLinearGradient(0, 0, 0, h)
    g.addColorStop(0, '#0b0a14'); g.addColorStop(0.6, '#1a1230'); g.addColorStop(1, '#2d1b3a')
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h)
    for (let i = 0; i < 160; i++) {
      ctx.fillStyle = `rgba(255,248,225,${0.25 + Math.random() * 0.7})`
      const r = Math.random() < 0.06 ? 2 : 0.9
      ctx.beginPath(); ctx.arc(Math.random() * w, Math.random() * h, r, 0, 7); ctx.fill()
    }
    return c
  }
  if (value === 'paper') {
    fill('#e3d3ab')
    const g = ctx.createRadialGradient(w / 2, h / 2, w * 0.2, w / 2, h / 2, w * 0.75)
    g.addColorStop(0, 'rgba(255,245,215,.6)'); g.addColorStop(1, 'rgba(120,85,40,.35)')
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h); noise(ctx, w, h, 26)
    return c
  }
  if (value === 'velvet') {
    const g = ctx.createRadialGradient(w / 2, h * 0.4, 0, w / 2, h / 2, w * 0.8)
    g.addColorStop(0, '#8e1a2b'); g.addColorStop(1, '#2b050b')
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h); noise(ctx, w, h, 34)
    return c
  }
  if (value === 'bone') { fill('#e9dfc8'); noise(ctx, w, h, 8); return c }
  fill('#0e0d0b'); return c // ink
}
