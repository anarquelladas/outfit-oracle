export interface Garment { id: number; image: string; category: string; brand: string; color: string; style: string }
export interface LayoutItem { garment_id: number; x: number; y: number; scale: number; rotation: number; flip_x: boolean }
export interface Layout { background: { kind: 'color' | 'preset'; value: string }; items: LayoutItem[] }
export interface Outfit { id: number; name: string; note: string; tags: string[]; layout: Layout; preview: string; garments: Garment[] }
export interface OutfitInput { name: string; tags: string[]; layout: Layout }
export interface EventItem { id: number; title: string; day: string; outfit_id: number | null }
export interface Suggestion { garment_ids: number[]; reasoning: string }

// En produccion la API vive en otro dominio: VITE_API_URL=https://...onrender.com (sin barra final)
const BASE = (import.meta.env.VITE_API_URL as string | undefined) ?? ''
export const uploadUrl = (image: string) => `${BASE}/uploads/${image}`

// El plan gratuito de Render duerme la API: la primera peticion puede tardar ~1 min.
// Si una peticion pasa de SLOW_MS, avisamos a la interfaz hasta que termine.
const SLOW_MS = 3000
let pending = 0
let waking = false
const listeners = new Set<(w: boolean) => void>()
export const onWaking = (fn: (w: boolean) => void) => { listeners.add(fn); return () => { listeners.delete(fn) } }
function setWaking(w: boolean) { if (w !== waking) { waking = w; listeners.forEach((f) => f(w)) } }
async function tracked<T>(p: () => Promise<T>): Promise<T> {
  pending++
  const timer = setTimeout(() => setWaking(true), SLOW_MS)
  try { return await p() } finally {
    clearTimeout(timer)
    if (--pending === 0) setWaking(false)
  }
}

let token = localStorage.getItem('oo-token') ?? ''
export const isLoggedIn = () => token !== ''
export function logout() { token = ''; localStorage.removeItem('oo-token') }

async function call<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers)
  if (token) headers.set('Authorization', `Bearer ${token}`)
  const res = await tracked(() => fetch(`${BASE}/api${path}`, { ...init, headers }))
  if (res.status === 401 && token) logout()
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    const d = body.detail
    throw new Error(typeof d === 'string' ? d : Array.isArray(d) ? d.map((x: { msg: string }) => x.msg).join(', ') : `Error ${res.status}`)
  }
  return res.status === 204 ? (undefined as T) : res.json()
}
const json = (method: string, body: unknown): RequestInit => ({ method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })

async function storeToken(r: { access_token: string }) { token = r.access_token; localStorage.setItem('oo-token', token) }
export const login = async (username: string, password: string) =>
  storeToken(await call('/auth/login', { method: 'POST', body: new URLSearchParams({ username, password }) }))
export const demoLogin = async () => storeToken(await call('/auth/demo', { method: 'POST' }))
export const demoAvailable = () => tracked(() => fetch(`${BASE}/api/health`)).then((r) => r.json()).then((d) => d.demo === true).catch(() => false)
export const register = (username: string, email: string, password: string) => call('/auth/register', json('POST', { username, email, password }))

export const getGarments = () => call<Garment[]>('/garments')
export const uploadGarment = (file: File, fields: Record<string, string>) => {
  const f = new FormData(); f.append('file', file)
  for (const [k, v] of Object.entries(fields)) f.append(k, v)
  return call<Garment>('/garments', { method: 'POST', body: f })
}
export const deleteGarment = (id: number) => call<void>(`/garments/${id}`, { method: 'DELETE' })
export const tagGarment = (id: number) => call<Garment>(`/ai/garments/${id}/tag`, { method: 'POST' })

export const getOutfits = () => call<Outfit[]>('/outfits')
export const createOutfit = (o: OutfitInput) => call<Outfit>('/outfits', json('POST', o))
export const updateOutfit = (id: number, o: OutfitInput) => call<Outfit>(`/outfits/${id}`, json('PUT', o))
export const uploadPreview = (id: number, blob: Blob) => { const f = new FormData(); f.append('file', blob, 'preview.png'); return call<Outfit>(`/outfits/${id}/preview`, { method: 'POST', body: f }) }
export const deleteOutfit = (id: number) => call<void>(`/outfits/${id}`, { method: 'DELETE' })
export const suggest = (occasion: string, weather: string) => call<Suggestion>('/ai/suggest', json('POST', { occasion, weather }))

export const getEvents = () => call<EventItem[]>('/events')
export const createEvent = (title: string, day: string, outfit_id: number | null) => call<EventItem>('/events', json('POST', { title, day, outfit_id }))
export const deleteEvent = (id: number) => call<void>(`/events/${id}`, { method: 'DELETE' })
