import { useEffect, useRef, useState, type FormEvent } from 'react'
import * as api from './api'
import type { Garment } from './api'
import { useAction } from './hooks'

export default function Closet({ garments, reload }: { garments: Garment[]; reload: () => void }) {
  const { error, busy, run } = useAction()
  const [progress, setProgress] = useState('')
  const [filter, setFilter] = useState('')
  const [open, setOpen] = useState(false)
  const menuRef = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (!open) return
    const away = (e: MouseEvent) => { if (!menuRef.current?.contains(e.target as Node)) setOpen(false) }
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') setOpen(false) }
    document.addEventListener('mousedown', away); document.addEventListener('keydown', esc)
    return () => { document.removeEventListener('mousedown', away); document.removeEventListener('keydown', esc) }
  }, [open])
  const cats = [...new Set(garments.map((g) => g.category).filter(Boolean))]
  const shown = filter ? garments.filter((g) => g.category === filter) : garments

  const add = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const form = e.currentTarget
    const f = new FormData(form)
    const files = f.getAll('file') as File[]
    const category = String(f.get('category')), brand = String(f.get('brand'))
    const cutout = 'true' // el fondo siempre se elimina
    run(async () => {
      for (const [i, file] of files.entries()) {
        setProgress(`${cutout === 'true' ? 'Cutting out the background' : 'Uploading'}… ${i + 1}/${files.length}`)
        const g = await api.uploadGarment(file, { category, brand, cutout })
        if (!category) await api.tagGarment(g.id).catch(() => undefined) // la IA es opcional
      }
      form.reset(); setProgress(''); reload()
    })
  }

  return (
    <section>
      <form className="panel row" onSubmit={add}>
        <label>Photos<input name="file" type="file" accept="image/*" multiple required /></label>
        <label>Category<input name="category" placeholder="the oracle will guess" /></label>
        <label>Brand<input name="brand" /></label>
        <button className="plain" disabled={busy}>{busy ? progress || 'Working…' : 'Add to closet'}</button>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      {cats.length > 1 && (
        <div className="filter" ref={menuRef}>
          <button type="button" className="filter-btn" aria-haspopup="listbox" aria-expanded={open} onClick={() => setOpen(!open)}>
            {filter || 'all'} <span aria-hidden="true">&#9662;</span>
          </button>
          {open && (
            <ul className="filter-menu" role="listbox" aria-label="Filter by category">
              {['', ...cats].map((c) => (
                <li key={c || 'all'} role="option" aria-selected={filter === c}>
                  <button type="button" className={filter === c ? 'on' : ''} onClick={() => { setFilter(c); setOpen(false) }}>{c || 'all'}</button>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
      {garments.length === 0 && <p className="small">Your closet is empty. Photograph a piece on any background: the oracle will cut it out.</p>}
      <div className="drawer-frame">
        <ul className="grid">
          {shown.map((g) => (
            <li key={g.id} className="card cut">
              <img src={api.uploadUrl(g.image)} alt={`${g.color} ${g.category}`.trim() || 'garment'} loading="lazy" />
              <p className="caps">{g.category || 'untagged'}</p>
              <p className="small">{[g.color, g.style, g.brand].filter(Boolean).join(' · ')}</p>
              <button className="link" onClick={() => run(async () => { await api.deleteGarment(g.id); reload() })}>Remove</button>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
