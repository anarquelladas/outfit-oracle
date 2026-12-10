import { useMemo, useState, type DragEvent } from 'react'
import * as api from './api'
import type { EventItem, Outfit } from './api'
import { useAction } from './hooks'

const iso = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

export default function Planner({ outfits, events, reload }: { outfits: Outfit[]; events: EventItem[]; reload: () => void }) {
  const { error, run } = useAction()
  const [month, setMonth] = useState(() => { const d = new Date(); return new Date(d.getFullYear(), d.getMonth(), 1) })
  const [adding, setAdding] = useState<string | null>(null)
  const [picking, setPicking] = useState<string | null>(null)
  const byOutfit = useMemo(() => new Map(outfits.map((o) => [o.id, o])), [outfits])
  const byDay = useMemo(() => { const m = new Map<string, EventItem[]>(); for (const e of events) m.set(e.day, [...(m.get(e.day) ?? []), e]); return m }, [events])

  const first = (month.getDay() + 6) % 7 // lunes primero
  const count = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate()
  const cells = Array.from({ length: Math.ceil((first + count) / 7) * 7 }, (_, i) => (i < first || i >= first + count ? null : new Date(month.getFullYear(), month.getMonth(), i - first + 1)))
  const today = iso(new Date())

  const drop = (e: DragEvent, day: string) => {
    e.preventDefault()
    const o = byOutfit.get(Number(e.dataTransfer.getData('text/outfit')))
    if (o) run(async () => { await api.createEvent(o.name || 'Outfit', day, o.id); reload() })
  }

  return (
    <section>
      <div className="row between">
        <h2>{month.toLocaleString('en', { month: 'long', year: 'numeric' })}</h2>
        <div className="row">
          <button onClick={() => setMonth(new Date(month.getFullYear(), month.getMonth() - 1, 1))} aria-label="Previous month">‹</button>
          <button onClick={() => setMonth(new Date(month.getFullYear(), month.getMonth() + 1, 1))} aria-label="Next month">›</button>
        </div>
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      <div className="plan">
        <div>
          <div className="cal head">{DAYS.map((d) => <span key={d} className="caps">{d}</span>)}</div>
          <div className="cal">
            {cells.map((d, i) => {
              if (!d) return <div key={i} className="day blank" />
              const k = iso(d)
              return (
                <div key={i} className={`day ${k === today ? 'today' : ''}`} onDragOver={(e) => e.preventDefault()} onDrop={(e) => drop(e, k)}>
                  <div className="day-head">
                    <span className="num">{d.getDate()}</span>
                    <button className="add" onClick={() => setPicking(k)} aria-label={`Add a look on ${k}`} title="Add a look">+</button>
                  </div>
                  {(byDay.get(k) ?? []).map((ev) => {
                    const o = ev.outfit_id ? byOutfit.get(ev.outfit_id) : undefined
                    return (
                      <div key={ev.id} className="ev">
                        {o?.preview && <img src={api.uploadUrl(o.preview)} alt="" />}
                        <span>{ev.title}</span>
                        <button className="x" aria-label={`Remove ${ev.title}`} onClick={() => run(async () => { await api.deleteEvent(ev.id); reload() })}>×</button>
                      </div>
                    )
                  })}
                </div>
              )
            })}
          </div>
        </div>
        <aside className="panel">
          <h2>Looks</h2>
          <p className="small">Drag a look onto a day.</p>
          <ul className="tray">
            {outfits.map((o) => (
              <li key={o.id}><button draggable onDragStart={(e) => e.dataTransfer.setData('text/outfit', String(o.id))} aria-label={`Look ${o.name || o.id}`}>{o.preview ? <img src={api.uploadUrl(o.preview)} alt="" draggable={false} /> : <span className="small">{o.name || o.id}</span>}</button></li>
            ))}
          </ul>
        </aside>
      </div>
      {picking && (
        <div className="panel pop picker" role="dialog" aria-label={`Choose a look for ${picking}`}>
          <div className="row between"><h2>{picking}</h2><button type="button" className="link" onClick={() => setPicking(null)}>Close</button></div>
          {outfits.length === 0 && <p className="small">No looks yet. Compose one in the Studio.</p>}
          <ul className="picker-list">
            {outfits.map((o) => (
              <li key={o.id}>
                <button onClick={() => run(async () => { await api.createEvent(o.name || 'Outfit', picking, o.id); setPicking(null); reload() })}>
                  {o.preview ? <img src={api.uploadUrl(o.preview)} alt="" draggable={false} /> : <span className="ph" />}
                  <span>{o.name || `Look ${o.id}`}</span>
                </button>
              </li>
            ))}
          </ul>
          <button type="button" className="link" onClick={() => { setAdding(picking); setPicking(null) }}>Or add a plain event</button>
        </div>
      )}
      {adding && (
        <form className="panel pop" onSubmit={(e) => { e.preventDefault(); const f = new FormData(e.currentTarget); const o = String(f.get('outfit')); run(async () => { await api.createEvent(String(f.get('title')), adding, o ? Number(o) : null); setAdding(null); reload() }) }}>
          <h2>{adding}</h2>
          <label>Event<input name="title" required autoFocus /></label>
          <label>Look<select name="outfit"><option value="">—</option>{outfits.map((o) => <option key={o.id} value={o.id}>{o.name || `Look ${o.id}`}</option>)}</select></label>
          <div className="row"><button>Add</button><button type="button" className="link" onClick={() => setAdding(null)}>Cancel</button></div>
        </form>
      )}
    </section>
  )
}
