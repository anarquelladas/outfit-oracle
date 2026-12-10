export interface Garment { id: number; image: string; category: string; brand: string; color: string; style: string }
export interface Outfit { id: number; name: string; note: string; garments: Garment[] }
export interface EventItem { id: number; title: string; day: string; outfit_id: number | null }
export interface Suggestion { garment_ids: number[]; reasoning: string }

// En produccion la API vive en otro dominio: VITE_API_URL=https://...onrender.com (sin barra final)
const BASE = (import.meta.env.VITE_API_URL as string | undefined) ?? ''
export const uploadUrl = (image: string) => `${BASE}/uploads/${image}`

let token = localStorage.getItem('oo-token') ?? ''
export const isLoggedIn = () => token !== ''
export function logout() { token = ''; localStorage.removeItem('oo-token') }

async function call<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers)
  if (token) headers.set('Authorization', `Bearer ${token}`)
  const res = await fetch(`${BASE}/api${path}`, { ...init, headers })
  if (res.status === 401 && token) logout()
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    const d = body.detail
    throw new Error(typeof d === 'string' ? d : Array.isArray(d) ? d.map((x: { msg: string }) => x.msg).join(', ') : `Error ${res.status}`)
  }
  return res.status === 204 ? (undefined as T) : res.json()
}
const json = (method: string, body: unknown): RequestInit => ({ method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })

export async function login(username: string, password: string) {
  const r = await call<{ access_token: string }>('/auth/login', { method: 'POST', body: new URLSearchParams({ username, password }) })
  token = r.access_token
  localStorage.setItem('oo-token', token)
}
export async function demoLogin() {
  const r = await call<{ access_token: string }>('/auth/demo', { method: 'POST' })
  token = r.access_token
  localStorage.setItem('oo-token', token)
}
export const demoAvailable = () => fetch(`${BASE}/api/health`).then((r) => r.json()).then((d) => d.demo === true).catch(() => false)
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
export const createOutfit = (name: string, garment_ids: number[]) => call<Outfit>('/outfits', json('POST', { name, garment_ids }))
export const deleteOutfit = (id: number) => call<void>(`/outfits/${id}`, { method: 'DELETE' })
export const suggest = (occasion: string, weather: string) => call<Suggestion>('/ai/suggest', json('POST', { occasion, weather }))

export const getEvents = () => call<EventItem[]>('/events')
export const createEvent = (title: string, day: string, outfit_id: number | null) => call<EventItem>('/events', json('POST', { title, day, outfit_id }))
export const deleteEvent = (id: number) => call<void>(`/events/${id}`, { method: 'DELETE' })
