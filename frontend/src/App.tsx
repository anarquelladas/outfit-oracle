import { useCallback, useEffect, useState, type FormEvent } from 'react'
import * as api from './api'
import type { EventItem, Garment, Outfit } from './api'
import Closet from './Closet'
import Looks from './Looks'
import Margins from './Margins'
import Trinkets from './Trinkets'
import Planner from './Planner'
import Studio from './Studio'
import { useAction } from './hooks'

type Tab = 'closet' | 'studio' | 'looks' | 'planner'
const TABS: Tab[] = ['closet', 'studio', 'looks', 'planner']

function Auth({ onDone }: { onDone: () => void }) {
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [demo, setDemo] = useState(false)
  const { error, busy, run } = useAction()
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
    <div className="welcome">
      <img className="horizon" src="/gothic/church.webp" alt="" draggable={false} aria-hidden="true" />
      <img className="crucifix" src="/gothic/crucifix.webp" alt="" draggable={false} aria-hidden="true" />
      <p className="tagline">A closet, a canvas and an oracle.</p>
      <p className="small">Photograph your clothes, let the oracle cut them out, and compose looks like a moodboard.</p>
      <form className="panel auth" onSubmit={submit}>
        {demo && <button type="button" className="primary" disabled={busy} onClick={() => run(async () => { await api.demoLogin(); onDone() })}>Try the demo, no sign-up</button>}
        {demo && <p className="small or">or</p>}
        <label>Username<input name="username" required minLength={3} autoComplete="username" /></label>
        {mode === 'register' && <label>Email<input name="email" type="email" required /></label>}
        <label>Password<input name="password" type="password" required minLength={8} autoComplete={mode === 'login' ? 'current-password' : 'new-password'} /></label>
        {error && <p className="error" role="alert">{error}</p>}
        <button disabled={busy}>{mode === 'login' ? 'Open the closet' : 'Create account'}</button>
        <button type="button" className="link" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>{mode === 'login' ? 'No account yet? Join' : 'Have an account? Enter'}</button>
      </form>
    </div>
  )
}

function Waking() {
  const [on, setOn] = useState(false)
  useEffect(() => api.onWaking(setOn), [])
  return on ? <p className="waking" role="status">The oracle is waking from her slumber... this can take up to a minute.</p> : null
}

export default function App() {
  const [auth, setAuth] = useState(api.isLoggedIn())
  const [tab, setTab] = useState<Tab>('closet')
  const [editId, setEditId] = useState<number | null>(null)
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

  useEffect(() => {
    const h = document.querySelector('header'); if (!h) return
    const set = () => document.documentElement.style.setProperty('--hdr-h', h.getBoundingClientRect().height + 'px')
    set(); const ro = new ResizeObserver(set); ro.observe(h); return () => ro.disconnect()
  }, [])

  const go = (t: Tab) => { if (t === 'studio' && tab !== 'studio') setEditId(null); setTab(t) }

  return (
    <>
      <div className="sky" aria-hidden="true" />
      <Waking />
      <Margins view={auth ? tab : 'login'} />
      <Trinkets behind={auth && tab === 'studio'} />
      <header className={tab === 'studio' && auth ? 'compact' : ''}>
        <h1>Outfit Oracle</h1>
        {auth && (
          <nav aria-label="Sections">
            {TABS.map((t) => <button key={t} className="plaque" aria-current={tab === t ? 'page' : undefined} onClick={() => go(t)}>{t}</button>)}
            <button className="plaque" onClick={() => { api.logout(); setAuth(false) }}>leave</button>
          </nav>
        )}
      </header>
      <div className="lace" aria-hidden="true" />
      <main className={tab === 'studio' && auth ? 'wide' : ''}>
        {!auth ? <Auth onDone={() => setAuth(true)} />
          : tab === 'closet' ? <Closet garments={garments} reload={reload} />
          : tab === 'studio' ? <Studio key={editId ?? 'new'} garments={garments} outfits={outfits} editId={editId} reload={reload} onSaved={() => { setEditId(null); setTab('looks') }} />
          : tab === 'looks' ? <Looks outfits={outfits} reload={reload} onEdit={(id) => { setEditId(id); setTab('studio') }} onNew={() => { setEditId(null); setTab('studio') }} />
          : <Planner outfits={outfits} events={events} reload={reload} />}
      </main>
      <footer className="credits">
        Southern gothic motifs, as stamps: Bodie church by Mike McBey (CC BY 2.0) · horseshoe, Auckland Museum (CC BY 4.0) · cow skull, Carol M. Highsmith / Library of Congress · praying hands, A. Durer · sacred heart, Wellcome Collection · lace, Cleveland Museum of Art (CC0) · wooden crucifix, 991joseph (CC0) · planks, Poly Haven (CC0).
      </footer>
    </>
  )
}
