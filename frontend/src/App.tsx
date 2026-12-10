import { useCallback, useEffect, useState, type FormEvent } from 'react'
import * as api from './api'
import type { EventItem, Garment, Outfit } from './api'

type Tab = 'closet' | 'outfits' | 'planner'

function useAction() {
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const run = async (fn: () => Promise<unknown>) => {
    setError(''); setBusy(true)
    try { await fn() } catch (e) { setError(e instanceof Error ? e.message : 'Something went wrong') } finally { setBusy(false) }
  }
  return { error, busy, run }
}

function Auth({ onDone }: { onDone: () => void }) {
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const { error, busy, run } = useAction()
  const [demo, setDemo] = useState(false)
  useEffect(() => { void api.demoAvailable().then(setDemo) }, [])
  const submit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const f = new FormData(e.currentTarget)
    const u = String(f.get('username')), p = String(f.get('password'))
    run(async () => {
      if (mode === 'register') await api.register(u, String(f.get('email')), p)
      await api.login(u, p)
      onDone()
    })
  }
  return (
    <form className="panel auth" onSubmit={submit}>
      <h2>{mode === 'login' ? 'Enter' : 'Join'}</h2>
      <label>Username<input name="username" required minLength={3} autoComplete="username" /></label>
      {mode === 'register' && <label>Email<input name="email" type="email" required /></label>}
      <label>Password<input name="password" type="password" required minLength={8} autoComplete={mode === 'login' ? 'current-password' : 'new-password'} /></label>
      {error && <p className="error" role="alert">{error}</p>}
      <button disabled={busy}>{mode === 'login' ? 'Open the closet' : 'Create account'}</button>
      {demo && <button type="button" disabled={busy} onClick={() => run(async () => { await api.demoLogin(); onDone() })}>Try the demo, no sign-up</button>}
      <button type="button" className="link" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
        {mode === 'login' ? 'No account yet? Join' : 'Have an account? Enter'}
      </button>
    </form>
  )
}

function Closet({ garments, reload }: { garments: Garment[]; reload: () => void }) {
  const { error, busy, run } = useAction()
  const add = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const form = e.currentTarget
    const f = new FormData(form)
    const file = f.get('file') as File
    run(async () => {
      const g = await api.uploadGarment(file, { category: String(f.get('category')), brand: String(f.get('brand')) })
      form.reset()
      await api.tagGarment(g.id).catch(() => undefined) // la IA es opcional
      reload()
    })
  }
  return (
    <section>
      <form className="panel row" onSubmit={add}>
        <label>Photo<input name="file" type="file" accept="image/*" required /></label>
        <label>Category<input name="category" placeholder="the oracle will guess" /></label>
        <label>Brand<input name="brand" /></label>
        <button disabled={busy}>{busy ? 'Reading the cloth…' : 'Add to closet'}</button>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      {garments.length === 0 && <p className="small">Your closet is empty.</p>}
      <ul className="grid">
        {garments.map((g) => (
          <li key={g.id} className="card">
            <img src={api.uploadUrl(g.image)} alt={`${g.color} ${g.category}`.trim() || 'garment'} loading="lazy" />
            <p className="caps">{g.category || 'untagged'}</p>
            <p className="small">{[g.color, g.style, g.brand].filter(Boolean).join(' · ')}</p>
            <button className="link" onClick={() => run(async () => { await api.deleteGarment(g.id); reload() })}>Remove</button>
          </li>
        ))}
      </ul>
    </section>
  )
}

function Outfits({ garments, outfits, reload }: { garments: Garment[]; outfits: Outfit[]; reload: () => void }) {
  const [picked, setPicked] = useState<number[]>([])
  const [name, setName] = useState('')
  const [occasion, setOccasion] = useState('')
  const [weather, setWeather] = useState('')
  const [why, setWhy] = useState('')
  const { error, busy, run } = useAction()
  const toggle = (id: number) => setPicked((p) => (p.includes(id) ? p.filter((x) => x !== id) : [...p, id]))
  return (
    <section>
      <div className="panel">
        <h2>The oracle</h2>
        <div className="row">
          <label>Occasion<input value={occasion} onChange={(e) => setOccasion(e.target.value)} placeholder="dinner, interview…" /></label>
          <label>Weather<input value={weather} onChange={(e) => setWeather(e.target.value)} placeholder="rainy, 12°C" /></label>
          <button disabled={busy || occasion.trim().length < 2} onClick={() => run(async () => { const s = await api.suggest(occasion, weather); setPicked(s.garment_ids); setWhy(s.reasoning) })}>Ask the oracle</button>
        </div>
        {why && <p className="why">“{why}”</p>}
      </div>
      <div className="panel">
        <h2>Compose</h2>
        <p className="small">Choose pieces from your closet.</p>
        <ul className="grid small-grid">
          {garments.map((g) => (
            <li key={g.id}>
              <button className={`pick ${picked.includes(g.id) ? 'on' : ''}`} aria-pressed={picked.includes(g.id)} onClick={() => toggle(g.id)}>
                <img src={api.uploadUrl(g.image)} alt={g.category || 'garment'} loading="lazy" />
              </button>
            </li>
          ))}
        </ul>
        <div className="row">
          <label>Name<input value={name} onChange={(e) => setName(e.target.value)} /></label>
          <button disabled={busy || picked.length === 0} onClick={() => run(async () => { await api.createOutfit(name, picked); setPicked([]); setName(''); setWhy(''); reload() })}>Save outfit</button>
        </div>
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      <ul className="grid">
        {outfits.map((o) => (
          <li key={o.id} className="card">
            <div className="stack">{o.garments.map((g) => <img key={g.id} src={api.uploadUrl(g.image)} alt={g.category} loading="lazy" />)}</div>
            <p className="caps">{o.name || 'Untitled'}</p>
            <button className="link" onClick={() => run(async () => { await api.deleteOutfit(o.id); reload() })}>Remove</button>
          </li>
        ))}
      </ul>
    </section>
  )
}

function Planner({ outfits, events, reload }: { outfits: Outfit[]; events: EventItem[]; reload: () => void }) {
  const { error, busy, run } = useAction()
  const add = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const form = e.currentTarget
    const f = new FormData(form)
    const o = String(f.get('outfit'))
    run(async () => { await api.createEvent(String(f.get('title')), String(f.get('day')), o ? Number(o) : null); form.reset(); reload() })
  }
  return (
    <section>
      <form className="panel row" onSubmit={add}>
        <label>Event<input name="title" required /></label>
        <label>Day<input name="day" type="date" required /></label>
        <label>Outfit<select name="outfit"><option value="">—</option>{outfits.map((o) => <option key={o.id} value={o.id}>{o.name || `Outfit ${o.id}`}</option>)}</select></label>
        <button disabled={busy}>Add</button>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      <ul className="events">
        {events.map((ev) => (
          <li key={ev.id}>
            <time className="caps">{ev.day}</time> <span>{ev.title}</span>
            <span className="small"> {outfits.find((o) => o.id === ev.outfit_id)?.name}</span>
            <button className="link" onClick={() => run(async () => { await api.deleteEvent(ev.id); reload() })}>Remove</button>
          </li>
        ))}
      </ul>
    </section>
  )
}

export default function App() {
  const [auth, setAuth] = useState(api.isLoggedIn())
  const [tab, setTab] = useState<Tab>('closet')
  const [garments, setGarments] = useState<Garment[]>([])
  const [outfits, setOutfits] = useState<Outfit[]>([])
  const [events, setEvents] = useState<EventItem[]>([])
  const reload = useCallback(async () => {
    try {
      const [g, o, e] = await Promise.all([api.getGarments(), api.getOutfits(), api.getEvents()])
      setGarments(g); setOutfits(o); setEvents(e)
    } catch { setAuth(api.isLoggedIn()) }
  }, [])
  useEffect(() => { if (auth) void reload() }, [auth, reload])

  return (
    <>
      <div className="sky" aria-hidden="true" />
      <header>
        <h1>Outfit Oracle</h1>
        {auth && (
          <nav aria-label="Sections">
            {(['closet', 'outfits', 'planner'] as Tab[]).map((t) => (
              <button key={t} className="plaque" aria-current={tab === t ? 'page' : undefined} onClick={() => setTab(t)}>{t}</button>
            ))}
            <button className="plaque" onClick={() => { api.logout(); setAuth(false) }}>leave</button>
          </nav>
        )}
      </header>
      <main>
        {!auth ? <Auth onDone={() => setAuth(true)} /> : tab === 'closet' ? <Closet garments={garments} reload={reload} /> : tab === 'outfits' ? <Outfits garments={garments} outfits={outfits} reload={reload} /> : <Planner outfits={outfits} events={events} reload={reload} />}
      </main>
    </>
  )
}
