import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, type DragEvent, type ReactNode } from 'react'
import { Image as KImage, Layer, Stage, Transformer } from 'react-konva'
import type Konva from 'konva'
import * as api from './api'
import type { Garment, Outfit } from './api'
import { PRESETS, drawBackground } from './backgrounds'

// bandeja del cajon: cada prenda ocupa un rectangulo de la rejilla (1 unidad = 1cqw del cajon) segun su categoria y su proporcion, y el grid denso las encaja
const UNITS: Record<string, number> = { dress: 45, outerwear: 38, bottom: 31, top: 27, shoes: 17, accessory: 15 }
const unitsOf = (cat: string) => UNITS[cat] ?? 16
const TOOL = typeof matchMedia !== 'undefined' && matchMedia('(pointer: coarse)').matches ? 38 : 30 // lado de cada icono de la barrita (mas grande con el dedo)
const COARSE = typeof matchMedia !== 'undefined' && matchMedia('(pointer: coarse)').matches
const EXPAND_MS = 1800 // duracion del zoom de ampliar/reducir (igual en el CSS)
const TOOLS_H = 6 * TOOL + 5 * 8 // alto de la barrita por prenda
const S = 720 // el collage se dibuja siempre en 720x1002 (la forma de la abertura del armario); se escala a la pantalla
const SH = 1002
const BASE = 330 // lado mayor de una prenda recien puesta

interface Item { uid: number; garment_id: number; x: number; y: number; scale: number; rotation: number; flip_x: boolean }
interface Bg { kind: 'color' | 'preset'; value: string }

const cache = new Map<string, Promise<HTMLImageElement>>()
function loadImage(src: string) {
  if (!cache.has(src)) cache.set(src, new Promise((ok, no) => { const i = new window.Image(); i.crossOrigin = 'anonymous'; i.onload = () => ok(i); i.onerror = no; i.src = src }))
  return cache.get(src)!
}
function useImg(src: string) {
  const [img, setImg] = useState<HTMLImageElement | null>(null)
  useEffect(() => { let live = true; loadImage(src).then((i) => live && setImg(i)).catch(() => undefined); return () => { live = false } }, [src])
  return img
}

function Piece({ item, garment, selected, onSelect, onChange, onLive }: { item: Item; garment: Garment; selected: boolean; onSelect: () => void; onChange: (p: Partial<Item>) => void; onLive: () => void }) {
  const img = useImg(api.uploadUrl(garment.image))
  const ref = useRef<Konva.Image>(null)
  const tr = useRef<Konva.Transformer>(null)
  useEffect(() => { if (selected && tr.current && ref.current) { tr.current.nodes([ref.current]); tr.current.getLayer()?.batchDraw() } }, [selected, img])
  useEffect(() => { if (img) onLive() }, [img, onLive])
  if (!img) return null
  const base = BASE / Math.max(img.width, img.height)
  const s = base * item.scale
  return (
    <>
      <KImage
        ref={ref} id={`p${item.uid}`} image={img} x={item.x} y={item.y} width={img.width} height={img.height} offsetX={img.width / 2} offsetY={img.height / 2}
        scaleX={item.flip_x ? -s : s} scaleY={s} rotation={item.rotation} draggable
        onMouseDown={onSelect} onTouchStart={onSelect} onClick={onSelect}
        onDragMove={onLive} onTransform={onLive}
        onDragEnd={(e) => onChange({ x: e.target.x(), y: e.target.y() })}
        onTransformEnd={() => {
          const n = ref.current!
          onChange({ x: n.x(), y: n.y(), rotation: n.rotation(), scale: Math.abs(n.scaleX()) / base, flip_x: n.scaleX() < 0 })
        }}
      />
      {selected && <Transformer ref={tr} keepRatio rotateEnabled enabledAnchors={['top-left', 'top-right', 'bottom-left', 'bottom-right']} anchorSize={COARSE ? 26 : 12} borderStroke="#e9dfc8" anchorStroke="#e9dfc8" anchorFill="#0e0d0b" rotateAnchorOffset={COARSE ? 46 : 28} />}
    </>
  )
}

// Puertas de armario sobre el lienzo: se abren una vez por carga de pagina (no con prefers-reduced-motion)
let doorsSeen = false
function Doors() {
  const reduce = typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches
  const [phase, setPhase] = useState<'closed' | 'open' | 'done'>(doorsSeen || reduce ? 'done' : 'closed')
  useEffect(() => {
    if (phase !== 'closed') return
    doorsSeen = true
    const a = setTimeout(() => setPhase('open'), 900)
    const b = setTimeout(() => setPhase('done'), 900 + 2400)
    return () => { clearTimeout(a); clearTimeout(b) }
  }, [phase])
  if (phase === 'done') return null
  return <div className={`doors ${phase}`} aria-hidden="true"><div className="door door-l" /><div className="door door-r" /></div>
}

// Tamano inicial segun la categoria: un anillo no debe entrar tan grande como un vestido
const START: Record<string, number> = { dress: 1.15, top: 0.8, bottom: 0.95, outerwear: 1, shoes: 0.7, accessory: 0.5 }
const startScale = (g: Garment) => START[g.category] ?? 0.9

// Colocacion automatica de lo que sugiere el oraculo
const SLOTS: Record<string, [number, number][]> = {
  outerwear: [[360, 230]], top: [[360, 235]], dress: [[360, 330]], bottom: [[360, 470]], shoes: [[360, 635]], accessory: [[610, 190], [610, 340], [110, 190], [110, 340]],
}

// iconos: placas de madera talladas (imagen creada con Gemini, tools/cut_icons.py)
const Ic = ({ n }: { n: string }) => <img src={`/icons/${n}.webp`} alt="" draggable={false} />
const ICONS = {
  save: <Ic n="save" />, oracle: <Ic n="oracle" />, background: <Ic n="background" />, front: <Ic n="front" />, forward: <Ic n="forward" />,
  back: <Ic n="back" />, toback: <Ic n="toback" />, flip: <Ic n="flip" />, drawer: <Ic n="drawer" />, push: <Ic n="tap" />,
  expand: <Ic n="expand" />, shrink: <Ic n="expand" />, remove: <Ic n="remove" />,
}

function Modal({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const prev = document.activeElement as HTMLElement | null
    ref.current?.querySelector<HTMLElement>('input, select, .swatch')?.focus()
    const key = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    addEventListener('keydown', key)
    return () => { removeEventListener('keydown', key); prev?.focus() }
  }, [onClose])
  return (
    <div className="modal-back" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose() }}>
      <div className="modal panel" role="dialog" aria-modal="true" aria-label={title} ref={ref}>
        <div className="modal-head"><h2>{title}</h2><button className="link" onClick={onClose}>close</button></div>
        {children}
      </div>
    </div>
  )
}

export default function Studio({ garments, outfits, editId, onSaved, reload }: { garments: Garment[]; outfits: Outfit[]; editId: number | null; onSaved: () => void; reload: () => void }) {
  const editing = outfits.find((o) => o.id === editId) ?? null
  const uid = useRef(1)
  const [items, setItems] = useState<Item[]>([])
  const [bg, setBg] = useState<Bg>({ kind: 'preset', value: 'ink' })
  const [name, setName] = useState('')
  const [tags, setTags] = useState('')
  const [sel, setSel] = useState<number | null>(null)
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState('')
  const [err, setErr] = useState('')
  const [occasion, setOccasion] = useState('')
  const [weather, setWeather] = useState('')
  const [why, setWhy] = useState('')
  const [modal, setModal] = useState<null | 'bg' | 'oracle' | 'save'>(null)
  const closeModal = useCallback(() => setModal(null), [])
  // en movil: sin zoom; se abren las puertas y despues el lienzo pasa a pantalla completa sin armario
  const [phone] = useState(() => typeof window !== 'undefined' && window.matchMedia('(max-width: 700px)').matches)
  const [big, setBig] = useState(() => phone && (doorsSeen || (typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches)))
  const [ratios, setRatios] = useState<Record<number, number>>({})
  // mezcla estable (por id): un poco de todo, grandes y pequeñas revueltas; el grid denso rellena los huecos
  const packed = useMemo(() => { const h = (n: number) => { let x = (n + 0x9e3779b9) | 0; x = Math.imul(x ^ (x >>> 16), 0x85ebca6b); x = Math.imul(x ^ (x >>> 13), 0xc2b2ae35); return (x ^ (x >>> 16)) >>> 0 }; return [...garments].sort((a, b) => h(a.id) - h(b.id)) }, [garments])
  const [showDrawer, setDrawerOpen] = useState(false) // el cajon se abre con el brillo de la derecha o con el icono
  // intro: el armario aparece entero y centrado; al abrirse las puertas se hace zoom hasta que el lienzo queda amplio
  const [skipIntro] = useState(() => doorsSeen || (typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches))
  const [zoomed, setZoomed] = useState(skipIntro)
  const [introDone, setIntroDone] = useState(skipIntro)
  // animacion de ampliar/reducir: el armario hace zoom hasta que el lienzo queda a pantalla completa (y al reves hasta encajar de nuevo)
  const [anim, setAnim] = useState<null | 'exp' | 'con0' | 'con1'>(null)
  const reduceMotion = typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches
  const animTimer = useRef<number | undefined>(undefined)
  const expand = useCallback((then?: () => void) => {
    if (reduceMotion) { setBig(true); then?.(); return }
    setAnim('exp')
    animTimer.current = window.setTimeout(() => { setBig(true); setAnim(null); then?.() }, EXPAND_MS)
  }, [reduceMotion])
  const contract = useCallback(() => {
    if (reduceMotion) { setBig(false); return }
    setBig(false); setAnim('con0')
    requestAnimationFrame(() => requestAnimationFrame(() => {
      setAnim('con1')
      animTimer.current = window.setTimeout(() => setAnim(null), EXPAND_MS)
    }))
  }, [reduceMotion])
  const toggleBig = () => { if (anim) return; if (big) contract(); else expand() }
  useEffect(() => () => clearTimeout(animTimer.current), [])
  useEffect(() => {
    if (skipIntro) return
    if (phone) { const t = setTimeout(() => expand(() => setIntroDone(true)), 1700); return () => clearTimeout(t) }
    const a = setTimeout(() => setZoomed(true), 900)
    const b = setTimeout(() => setIntroDone(true), 3700)
    return () => { clearTimeout(a); clearTimeout(b) }
  }, [skipIntro, phone, expand])
  // durante el zoom, el scroll sigue al lienzo para que quede en el centro de la ventana
  useEffect(() => {
    if (!zoomed) return
    const hdr = document.querySelector('header')?.getBoundingClientRect().height ?? 80
    const end = performance.now() + (skipIntro ? 0 : 2600); let raf = 0, stop = false
    const halt = () => { stop = true }
    addEventListener('wheel', halt, { passive: true }); addEventListener('touchstart', halt, { passive: true })
    const tick = () => {
      const r = document.querySelector('.stage-slot')?.getBoundingClientRect()
      if (r && !stop) scrollBy(0, r.top + r.height / 2 - (hdr + (innerHeight - hdr) / 2))
      if (performance.now() < end && !stop) raf = requestAnimationFrame(tick)
    }
    raf = requestAnimationFrame(tick)
    return () => { cancelAnimationFrame(raf); removeEventListener('wheel', halt); removeEventListener('touchstart', halt) }
  }, [zoomed, skipIntro])
  useEffect(() => { if (!big) return; const k = (e: KeyboardEvent) => { if (e.key === 'Escape' && !anim) contract() }; addEventListener('keydown', k); return () => removeEventListener('keydown', k) }, [big, anim, contract])
  // movil: el cajon vive dentro de la pagina (no fijo) para que la barra del navegador no lo tape; al abrirlo se hace scroll hasta el
  const drawerRef = useRef<HTMLElement>(null)
  useEffect(() => { if (!phone || !showDrawer) return; const t = setTimeout(() => drawerRef.current?.scrollIntoView({ block: 'end', behavior: 'smooth' }), 120); return () => clearTimeout(t) }, [phone, showDrawer])
  const [tick, setTick] = useState(0)
  const [toolsPos, setToolsPos] = useState<{ left: number; top: number } | null>(null)
  const raf = useRef(0)
  const live = useCallback(() => { if (!raf.current) raf.current = requestAnimationFrame(() => { raf.current = 0; setTick((t) => t + 1) }) }, [])
  const stage = useRef<Konva.Stage>(null)
  const wrap = useRef<HTMLDivElement>(null)
  const [size, setSize] = useState(S)
  const byId = useMemo(() => new Map(garments.map((g) => [g.id, g])), [garments])

  useEffect(() => {
    const fit = () => setSize(Math.min(S * 1.5, Math.max(150, (wrap.current?.clientWidth ?? S))))
    fit(); const ro = new ResizeObserver(fit); if (wrap.current) ro.observe(wrap.current.parentElement ?? wrap.current)
    return () => ro.disconnect()
  }, [])

  // cargar un outfit para editarlo
  useEffect(() => {
    if (!editing) return
    setItems(editing.layout.items.map((i) => ({ ...i, uid: uid.current++ })))
    setBg(editing.layout.background); setName(editing.name); setTags(editing.tags.join(', ')); setSel(null)
  }, [editing])

  const [bgReady, setBgReady] = useState(0)
  const canvas = useMemo(() => drawBackground(bg.kind, bg.value, S, SH, () => setBgReady((n) => n + 1)), [bg, bgReady])
  const thumbs = useMemo(() => PRESETS.map((p) => ({ ...p, url: p.src ?? drawBackground('preset', p.id, 64, 64).toDataURL() })), [])

  const patch = useCallback((id: number, p: Partial<Item>) => setItems((a) => a.map((i) => (i.uid === id ? { ...i, ...p } : i))), [])
  const add = (g: Garment, at?: [number, number]) => {
    const n = uid.current++
    setItems((a) => [...a, { uid: n, garment_id: g.id, x: at?.[0] ?? S / 2 + (Math.random() - 0.5) * 120, y: at?.[1] ?? SH / 2 + (Math.random() - 0.5) * 120, scale: startScale(g), rotation: 0, flip_x: false }])
    setSel(n)
  }
  const remove = useCallback(() => { setItems((a) => a.filter((i) => i.uid !== sel)); setSel(null) }, [sel])
  const move = (to: 'front' | 'back' | 'up' | 'down') => setItems((a) => {
    const i = a.findIndex((x) => x.uid === sel); if (i < 0) return a
    const b = [...a]; const [it] = b.splice(i, 1)
    const j = to === 'front' ? b.length : to === 'back' ? 0 : to === 'up' ? Math.min(b.length, i + 1) : Math.max(0, i - 1)
    b.splice(j, 0, it); return b
  })

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement).matches('input, textarea, select')) return
      if (sel !== null && (e.key === 'Delete' || e.key === 'Backspace')) { e.preventDefault(); remove() }
      if (e.key === 'Escape') setSel(null)
    }
    addEventListener('keydown', key); return () => removeEventListener('keydown', key)
  }, [sel, remove])

  const onDrop = (e: DragEvent) => {
    e.preventDefault()
    const g = byId.get(Number(e.dataTransfer.getData('text/garment')))
    if (!g || !wrap.current) return
    const r = wrap.current.getBoundingClientRect(); const k = S / size
    add(g, [(e.clientX - r.left) * k, (e.clientY - r.top) * k])
  }

  const clear = () => { setItems([]); setSel(null); setName(''); setTags(''); setWhy(''); setMsg('') }
  const flat = async () => { setSel(null); await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))) }

  const save = async () => {
    setBusy(true); setErr(''); setMsg('')
    try {
      const payload = { name, tags: tags.split(',').map((t) => t.trim()).filter(Boolean), layout: { background: bg, items: items.map(({ uid: _u, ...i }) => i) } }
      const o = editing ? await api.updateOutfit(editing.id, payload) : await api.createOutfit(payload)
      await flat()
      const blob = await new Promise<Blob | null>((r) => stage.current!.toBlob({ pixelRatio: 1.5, mimeType: 'image/png', callback: r }))
      if (blob) await api.uploadPreview(o.id, blob)
      reload(); onSaved()
    } catch (e) { setErr(e instanceof Error ? e.message : 'Could not save') } finally { setBusy(false) }
  }
  const download = async () => {
    await flat()
    const a = document.createElement('a'); a.download = `${name || 'outfit'}.png`; a.href = stage.current!.toDataURL({ pixelRatio: 2 }); a.click()
  }
  const ask = async () => {
    setBusy(true); setErr('')
    try {
      const s = await api.suggest(occasion, weather); setWhy(s.reasoning)
      const used: Record<string, number> = {}; const next: Item[] = []
      for (const id of s.garment_ids) {
        const g = byId.get(id); if (!g) continue
        const slots = SLOTS[g.category] ?? SLOTS.accessory; const k = used[g.category] ?? 0; used[g.category] = k + 1
        const [x, y] = slots[k % slots.length]
        next.push({ uid: uid.current++, garment_id: id, x, y, scale: startScale(g), rotation: 0, flip_x: false })
      }
      setItems(next); setSel(null); setModal(null)
    } catch (e) { setErr(e instanceof Error ? e.message : 'The oracle is silent') } finally { setBusy(false) }
  }

  const selected = items.find((i) => i.uid === sel)
  // barrita de la prenda seleccionada: al lado de su caja, como los tiradores de transformar
  useLayoutEffect(() => {
    const rect = sel !== null ? stage.current?.findOne(`#p${sel}`)?.getClientRect() : undefined
    if (!rect) { setToolsPos(null); return }
    setToolsPos({
      left: rect.x + rect.width + 26 + TOOL > size ? Math.max(4, rect.x - 26 - TOOL) : rect.x + rect.width + 26,
      top: Math.min(Math.max(4, rect.y + rect.height / 2 - TOOLS_H / 2), Math.max(4, size * SH / S - TOOLS_H - 4)),
    })
  }, [sel, items, size, tick])
  return (
    <section className={`studio${big ? ' big' : ''}${anim ? ` a-${anim}` : ''}${showDrawer ? ' drawer-open' : ''}${zoomed ? ' zoomed' : ''}${introDone ? ' settled' : ''}`}>
      <div className="stage-col">
        <div className="wardrobe">
          <div className="stage-slot">
            <div ref={wrap} className="stage-wrap" style={{ height: size * SH / S }} onDragOver={(e) => e.preventDefault()} onDrop={onDrop}>
              <Stage ref={stage} width={size} height={size * SH / S} scaleX={size / S} scaleY={size / S} onMouseDown={(e) => { if (e.target === e.target.getStage() || e.target.name() === 'bg') setSel(null) }} onTouchStart={(e) => { if (e.target === e.target.getStage() || e.target.name() === 'bg') setSel(null) }}>
                <Layer>
                  <KImage name="bg" image={canvas} width={S} height={SH} />
                  {items.map((it) => { const g = byId.get(it.garment_id); return g ? <Piece key={it.uid} item={it} garment={g} selected={sel === it.uid} onSelect={() => setSel(it.uid)} onChange={(p) => patch(it.uid, p)} onLive={live} /> : null })}
                </Layer>
              </Stage>
              {items.length === 0 && <p className="empty-hint caps">drag pieces here, or open the drawer</p>}
              <div className="canvas-tools tool-left" role="toolbar" aria-label="Canvas size">
                <button className="icon-btn" title={big ? 'Back to the wardrobe' : 'Enlarge the canvas'} aria-label={big ? 'Back to the wardrobe' : 'Enlarge the canvas'} aria-pressed={big} onClick={toggleBig}>{big ? ICONS.shrink : ICONS.expand}</button>
              </div>
              <div className="canvas-tools" role="toolbar" aria-label="Studio tools">
                <button className={`icon-btn tool-drawer${showDrawer ? '' : ' blink'}`} title={showDrawer ? 'Close the drawer' : 'Open the drawer'} aria-label={showDrawer ? 'Close the drawer' : 'Open the drawer'} aria-pressed={showDrawer} onClick={() => setDrawerOpen(!showDrawer)}>{ICONS.drawer}</button>
                <button className="icon-btn" title="Background" aria-label="Background" onClick={() => setModal('bg')}>{ICONS.background}</button>
                <button className="icon-btn" title="The oracle" aria-label="The oracle" onClick={() => setModal('oracle')}>{ICONS.oracle}</button>
                <button className="icon-btn" title={editing ? 'Edit look' : 'Save look'} aria-label={editing ? 'Edit look' : 'Save look'} onClick={() => setModal('save')}>{ICONS.save}</button>
              </div>
              {selected && toolsPos && (
                <div className="piece-tools" style={toolsPos} role="toolbar" aria-label="Selected piece">
                  <button className="icon-btn sm" title="To front" aria-label="To front" onClick={() => move('front')}>{ICONS.front}</button>
                  <button className="icon-btn sm" title="Forward" aria-label="Forward" onClick={() => move('up')}>{ICONS.forward}</button>
                  <button className="icon-btn sm" title="Back" aria-label="Back" onClick={() => move('down')}>{ICONS.back}</button>
                  <button className="icon-btn sm" title="To back" aria-label="To back" onClick={() => move('back')}>{ICONS.toback}</button>
                  <button className="icon-btn sm" title="Flip" aria-label="Flip" onClick={() => patch(selected.uid, { flip_x: !selected.flip_x })}>{ICONS.flip}</button>
                  <button className="icon-btn sm" title="Remove" aria-label="Remove" onClick={remove}>{ICONS.remove}</button>
                </div>
              )}
            </div>
          </div>
          <div className="door-hole"><Doors /></div>
          <img className="wardrobe-frame" src="/wardrobe-frame.webp" alt="" aria-hidden="true" draggable={false} />
        </div>
        {why && <p className="why">“{why}”</p>}
      </div>

      <aside ref={drawerRef} className={`drawer-panel${showDrawer ? ' open' : ''}`} aria-label="Drawer of garments" inert={!showDrawer}>
        <div className="drawer-wrap">
          <button className="drawer-push" onClick={() => setDrawerOpen(false)} aria-label="Close the drawer" title="Close the drawer">{ICONS.push}</button>
          {garments.length === 0 && <p className="small">Add garments in the Closet tab first.</p>}
          <div className="drawer">
            <img src="/drawer.webp" alt="" aria-hidden="true" draggable={false} />
            <div className="drawer-floor">
              <ul className="tray">
                {packed.map((g) => {
                  const h = unitsOf(g.category); const w = Math.max(4, Math.round(h * (ratios[g.id] ?? 0.75)))
                  return (
                    <li key={g.id} data-cat={g.category || 'other'} style={{ gridRow: `span ${h + 1}`, gridColumn: `span ${w + 1}` }}>
                      <button title={[g.color, g.category].filter(Boolean).join(' ')} draggable onDragStart={(e) => e.dataTransfer.setData('text/garment', String(g.id))} onClick={() => add(g)} aria-label={`Add ${g.color} ${g.category} to the collage`}>
                        <img src={api.uploadUrl(g.image)} alt="" draggable={false} onLoad={(e) => { const i = e.currentTarget; if (i.naturalHeight) setRatios((r) => (r[g.id] ? r : { ...r, [g.id]: i.naturalWidth / i.naturalHeight })) }} />
                      </button>
                    </li>
                  )
                })}
              </ul>
            </div>
          </div>
        </div>
      </aside>

      {introDone && !showDrawer && (
        <button className="drawer-glow" onClick={() => setDrawerOpen(true)} aria-label="Open the drawer" title="Open the drawer">{ICONS.drawer}</button>
      )}

      {modal === 'bg' && (
        <Modal title="Background" onClose={closeModal}>
          <div className="swatches">
            {thumbs.map((t) => <button key={t.id} className={`swatch ${bg.kind === 'preset' && bg.value === t.id ? 'on' : ''}`} style={{ backgroundImage: `url(${t.url})` }} title={t.label} aria-label={t.label} aria-pressed={bg.kind === 'preset' && bg.value === t.id} onClick={() => setBg({ kind: 'preset', value: t.id })} />)}
          </div>
          <label className={`colour-row ${bg.kind === 'color' ? 'on' : ''}`}>
            <span>Solid colour</span>
            <input type="color" value={bg.kind === 'color' ? bg.value : '#171511'} onChange={(e) => setBg({ kind: 'color', value: e.target.value })} aria-label="Custom background colour" />
            <code>{bg.kind === 'color' ? bg.value : 'pick one'}</code>
          </label>
        </Modal>
      )}

      {modal === 'oracle' && (
        <Modal title="The oracle" onClose={closeModal}>
          <div className="row">
            <label>Occasion<input value={occasion} onChange={(e) => setOccasion(e.target.value)} placeholder="dinner, interview…" /></label>
            <label>Weather<input value={weather} onChange={(e) => setWeather(e.target.value)} placeholder="rainy, 12°C" /></label>
          </div>
          {err && <p className="error" role="alert">{err}</p>}
          <button disabled={busy || occasion.trim().length < 2} onClick={ask}>{busy ? 'Consulting…' : 'Compose it for me'}</button>
        </Modal>
      )}

      {modal === 'save' && (
        <Modal title={editing ? 'Edit look' : 'Save look'} onClose={closeModal}>
          <label>Name<input value={name} onChange={(e) => setName(e.target.value)} /></label>
          <label>Tags<input value={tags} onChange={(e) => setTags(e.target.value)} placeholder="goth, party, winter" /></label>
          {err && <p className="error" role="alert">{err}</p>}
          {msg && <p className="small">{msg}</p>}
          <div className="row">
            <button disabled={busy || items.length === 0} onClick={save}>{busy ? 'Saving…' : editing ? 'Save changes' : 'Save look'}</button>
            <button disabled={items.length === 0} onClick={download}>PNG ↓</button>
            <button className="link" onClick={clear}>Clear</button>
          </div>
        </Modal>
      )}
    </section>
  )
}
