// Fondos del collage. Las auras (degradados) ya no se ofrecen, pero se siguen dibujando por si un look guardado las usa. Todo se genera por codigo (degradados y ruido), asi que no hay imagenes con derechos de terceros.
export interface Preset { id: string; label: string; src?: string }

export const PRESETS: Preset[] = [
  { id: 'img-velvet', label: 'Red velvet', src: '/backgrounds/velvet.webp' },
  { id: 'img-paper', label: 'Victorian paper', src: '/backgrounds/victorian-paper.webp' },
  { id: 'img-old-letter', label: 'Old letter', src: '/backgrounds/old-letter.webp' },
  { id: 'img-burnt-paper', label: 'Burnt paper', src: '/backgrounds/burnt-paper.webp' },
  { id: 'img-lace-black', label: 'Black lace', src: '/backgrounds/lace-black.webp' },
  { id: 'img-lace-bone', label: 'Bone lace', src: '/backgrounds/lace-bone.webp' },
  { id: 'img-plaster', label: 'Cracked plaster', src: '/backgrounds/plaster.webp' },
  { id: 'img-deer', label: 'Deer', src: '/backgrounds/deer.webp' },
  { id: 'img-leopard', label: 'Leopard', src: '/backgrounds/leopard.webp' },
  { id: 'img-tiger', label: 'Tiger', src: '/backgrounds/tiger.webp' },
  { id: 'img-snake', label: 'Snake', src: '/backgrounds/snake.webp' },
  { id: 'ink', label: 'Ink' }, { id: 'bone', label: 'Bone' },
]

// fondos con foto (generados con Gemini, tools/make_backgrounds.py): se cargan una vez y se pintan "cover"
const photos = new Map<string, HTMLImageElement>()
function photoBackground(ctx: CanvasRenderingContext2D, id: string, w: number, h: number, onReady?: () => void): boolean {
  const src = PRESETS.find((p) => p.id === id)?.src
  if (!src) return false
  const img = photos.get(id)
  if (img?.complete && img.naturalWidth) {
    const k = Math.max(w / img.naturalWidth, h / img.naturalHeight), iw = img.naturalWidth * k, ih = img.naturalHeight * k
    ctx.drawImage(img, (w - iw) / 2, (h - ih) / 2, iw, ih)
    return true
  }
  ctx.fillStyle = '#0e0d0b'; ctx.fillRect(0, 0, w, h)
  if (!img) { const n = new Image(); n.onload = () => onReady?.(); n.src = src; photos.set(id, n) } else img.addEventListener('load', () => onReady?.(), { once: true })
  return true
}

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

// Papeles pintados: rayas onduladas tipo Burton, damasco victoriano, arlequin y tablero. Todo trazado por codigo.
const STRIPES: Record<string, [string, string]> = {
  'stripes-bw': ['#0c0b0b', '#ece6d6'], 'stripes-blood': ['#1a0508', '#8a1a2b'], 'stripes-plum': ['#150f1f', '#4a3468'],
}
const DAMASK: Record<string, [string, string]> = {
  'damask-blood': ['#2a0810', '#611a2a'], 'damask-green': ['#0f1f19', '#34543f'], 'damask-plum': ['#150f20', '#40305c'],
}

function vignette(ctx: CanvasRenderingContext2D, w: number, h: number, strength: number) {
  const g = ctx.createRadialGradient(w / 2, h / 2, w * 0.25, w / 2, h / 2, Math.hypot(w, h) / 2)
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${strength})`)
  ctx.fillStyle = g; ctx.fillRect(0, 0, w, h)
}

function stripes(ctx: CanvasRenderingContext2D, w: number, h: number, [dark, light]: [string, string]) {
  const n = 9, sw = w / n, amp = w * 0.018
  ctx.fillStyle = dark; ctx.fillRect(0, 0, w, h)
  ctx.fillStyle = light
  for (let i = -1; i < n + 1; i += 2) {
    const edge = (x: number, y: number, k: number) => x + Math.sin((y / h) * Math.PI * 3 + k * 0.7) * amp
    ctx.beginPath()
    for (let y = 0; y <= h; y += 6) ctx.lineTo(edge(i * sw, y, i), y)
    for (let y = h; y >= 0; y -= 6) ctx.lineTo(edge((i + 1) * sw, y, i + 1), y)
    ctx.fill()
  }
  vignette(ctx, w, h, 0.55)
}

/** Un adorno de damasco, simetrico, de radio s centrado en (0,0). */
function ornament(ctx: CanvasRenderingContext2D, s: number) {
  for (const m of [1, -1]) {
    ctx.save(); ctx.scale(m, 1)
    ctx.beginPath(); ctx.moveTo(0, -s)                                   // hoja grande
    ctx.bezierCurveTo(s * 0.62, -s * 0.78, s * 0.58, -s * 0.18, s * 0.1, 0)
    ctx.bezierCurveTo(s * 0.55, s * 0.2, s * 0.5, s * 0.62, 0, s)
    ctx.bezierCurveTo(s * 0.26, s * 0.55, s * 0.24, s * 0.22, 0, s * 0.1)
    ctx.bezierCurveTo(s * 0.22, -s * 0.1, s * 0.22, -s * 0.5, 0, -s)
    ctx.fill()
    ctx.beginPath(); ctx.moveTo(s * 0.18, -s * 0.12)                     // zarcillo
    ctx.bezierCurveTo(s * 0.5, -s * 0.2, s * 0.62, -s * 0.02, s * 0.5, s * 0.12)
    ctx.bezierCurveTo(s * 0.44, s * 0.2, s * 0.34, s * 0.12, s * 0.4, s * 0.04)
    ctx.lineWidth = s * 0.05; ctx.stroke()
    ctx.restore()
  }
  ctx.beginPath(); ctx.arc(0, 0, s * 0.09, 0, 7); ctx.fill()
}

function damask(ctx: CanvasRenderingContext2D, w: number, h: number, [base, motif]: [string, string]) {
  ctx.fillStyle = base; ctx.fillRect(0, 0, w, h)
  ctx.fillStyle = motif; ctx.strokeStyle = motif
  const cw = w / 3, ch = h / 3.4
  for (let j = -1; j < 5; j++) for (let i = -1; i < 4; i++) {
    ctx.save(); ctx.translate(i * cw, j * ch); ornament(ctx, ch * 0.46); ctx.restore()           // adorno grande
    ctx.save(); ctx.translate((i + 0.5) * cw, (j + 0.5) * ch); ctx.scale(0.55, 0.55); ctx.rotate(Math.PI / 2); ornament(ctx, ch * 0.4); ctx.restore() // pequeno entre medias
  }
  vignette(ctx, w, h, 0.5)
}

function harlequin(ctx: CanvasRenderingContext2D, w: number, h: number) {
  const n = 6, dw = w / n, dh = dw * 1.5
  ctx.fillStyle = '#12090c'; ctx.fillRect(0, 0, w, h)
  for (let j = -1; j < h / dh * 2 + 2; j++) for (let i = -1; i < n + 1; i++) {
    const cx = i * dw + (j % 2 ? dw / 2 : 0), cy = j * dh / 2
    ctx.beginPath(); ctx.moveTo(cx, cy - dh / 2); ctx.lineTo(cx + dw / 2, cy); ctx.lineTo(cx, cy + dh / 2); ctx.lineTo(cx - dw / 2, cy); ctx.closePath()
    ctx.fillStyle = j % 2 ? '#5b1523' : '#0b0708' // columnas alternas, como un arlequin clasico
    ctx.fill(); ctx.strokeStyle = '#d8cdb4'; ctx.lineWidth = w * 0.004; ctx.stroke()
  }
  vignette(ctx, w, h, 0.5)
}

function checker(ctx: CanvasRenderingContext2D, w: number, h: number) {
  const n = 8, t = w / n
  for (let j = 0; j < Math.ceil(h / t); j++) for (let i = 0; i < n; i++) { ctx.fillStyle = (i + j) % 2 ? '#0c0b0b' : '#ece6d6'; ctx.fillRect(i * t, j * t, t, t) }
  vignette(ctx, w, h, 0.5)
}

/** Dibuja el fondo en un canvas del tamano del collage. */
export function drawBackground(kind: string, value: string, w: number, h: number, onReady?: () => void): HTMLCanvasElement {
  const c = document.createElement('canvas'); c.width = w; c.height = h
  const ctx = c.getContext('2d')!
  const fill = (color: string) => { ctx.fillStyle = color; ctx.fillRect(0, 0, w, h) }
  if (kind === 'color') { fill(value); return c }
  if (value.startsWith('img-') && photoBackground(ctx, value, w, h, onReady)) return c
  if (STRIPES[value]) { stripes(ctx, w, h, STRIPES[value]); noise(ctx, w, h, 12); return c }
  if (DAMASK[value]) { damask(ctx, w, h, DAMASK[value]); noise(ctx, w, h, 12); return c }
  if (value === 'harlequin') { harlequin(ctx, w, h); noise(ctx, w, h, 12); return c }
  if (value === 'checker') { checker(ctx, w, h); noise(ctx, w, h, 10); return c }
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
