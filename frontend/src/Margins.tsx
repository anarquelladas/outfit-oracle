// Decoracion southern gothic en los margenes (solo pantallas anchas). Imagenes en tinta hueso, ver README.
type View = 'login' | 'closet' | 'studio' | 'looks' | 'planner'
const SIDES: Partial<Record<View, { l?: string; r?: string }>> = {
  login: { r: 'horseshoe' },
  closet: { l: 'hands', r: 'horseshoe' },
  looks: { l: 'heart' },
  planner: { l: 'horseshoe' },
}
export default function Margins({ view }: { view: View }) {
  const s = SIDES[view]
  if (!s) return null
  return (
    <div className="margins" aria-hidden="true">
      {s.l && <img className="m-side m-l" src={`/gothic/${s.l}.webp`} alt="" draggable={false} />}
      {s.r && <img className="m-side m-r" src={`/gothic/${s.r}.webp`} alt="" draggable={false} />}
    </div>
  )
}
