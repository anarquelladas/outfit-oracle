import { useState, type FormEvent } from 'react'
import * as api from './api'
import type { Garment } from './api'
import { useAction } from './hooks'

export default function Closet({ garments, reload }: { garments: Garment[]; reload: () => void }) {
  const { error, busy, run } = useAction()
  const [progress, setProgress] = useState('')
  const [filter, setFilter] = useState('')
  const cats = [...new Set(garments.map((g) => g.category).filter(Boolean))]
  const shown = filter ? garments.filter((g) => g.category === filter) : garments

  const add = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const form = e.currentTarget
    const f = new FormData(form)
    const files = f.getAll('file') as File[]
    const category = String(f.get('category')), brand = String(f.get('brand'))
    const cutout = f.get('cutout') ? 'true' : 'false'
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
        <label className="check"><input name="cutout" type="checkbox" defaultChecked /> Remove background</label>
        <button className="plain" disabled={busy}>{busy ? progress || 'Working…' : 'Add to closet'}</button>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      {cats.length > 1 && (
        <div className="chips" role="group" aria-label="Filter by category">
          <button className={!filter ? 'on' : ''} onClick={() => setFilter('')}>all</button>
          {cats.map((c) => <button key={c} className={filter === c ? 'on' : ''} onClick={() => setFilter(c)}>{c}</button>)}
        </div>
      )}
      {garments.length === 0 && <p className="small">Your closet is empty. Photograph a piece on any background: the oracle will cut it out.</p>}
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
    </section>
  )
}
