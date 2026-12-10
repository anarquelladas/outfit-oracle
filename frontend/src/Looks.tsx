import * as api from './api'
import type { Outfit } from './api'
import { useAction } from './hooks'

export default function Looks({ outfits, reload, onEdit, onNew }: { outfits: Outfit[]; reload: () => void; onEdit: (id: number) => void; onNew: () => void }) {
  const { error, run } = useAction()
  return (
    <section>
      <div className="row between"><h2>Your looks</h2><button onClick={onNew}>New look</button></div>
      {error && <p className="error" role="alert">{error}</p>}
      {outfits.length === 0 && <p className="small">No looks yet. Compose one in the Studio.</p>}
      <ul className="grid looks">
        {outfits.map((o) => (
          <li key={o.id} className="card look">
            {o.preview ? <img src={api.uploadUrl(o.preview)} alt={o.name || 'Outfit'} loading="lazy" /> : <div className="noprev small">no preview</div>}
            <p className="caps">{o.name || 'Untitled'}</p>
            {o.tags.length > 0 && <p className="small">{o.tags.map((t) => `#${t}`).join(' ')}</p>}
            <div className="row center">
              <button className="link" onClick={() => onEdit(o.id)}>Edit</button>
              <button className="link" onClick={() => run(async () => { await api.deleteOutfit(o.id); reload() })}>Remove</button>
            </div>
          </li>
        ))}
      </ul>
    </section>
  )
}
