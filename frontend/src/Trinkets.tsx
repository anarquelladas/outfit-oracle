// Trinkets "caidos" sobre la web: fotos realistas (Gemini, hoja recortada con tools/cut_trinkets_green.py).
// Capa absoluta sobre toda la pagina, sin capturar clics. En el Studio van por detras del armario (behind).
type Item = { n: string; l: number; t: number; w: number; r: number; wide?: boolean }
const ITEMS: Item[] = [
  { n: 'crucifix', l: 3.5, t: 17, w: 74, r: -24 },
  { n: 'key', l: 93, t: 17, w: 96, r: 38 },
  { n: 'rib', l: 88, t: 26, w: 120, r: -62, wide: true },
  { n: 'heart', l: 2, t: 22, w: 86, r: 12, wide: true },
  { n: 'horseshoe', l: 91, t: 46, w: 92, r: 18 },
  { n: 'birdskull', l: 5, t: 62, w: 84, r: -18, wide: true },
  { n: 'rosary', l: 82, t: 62, w: 118, r: 20, wide: true },
  { n: 'nail', l: 9, t: 74, w: 80, r: 52 },
  { n: 'watch', l: 94, t: 78, w: 100, r: -14, wide: true },
  { n: 'vertebra', l: 2, t: 84, w: 82, r: 24 },
  { n: 'feather', l: 87, t: 90, w: 110, r: 64, wide: true },
  { n: 'coins', l: 10, t: 95, w: 90, r: -8, wide: true },
  { n: 'spur', l: 72, t: 15, w: 70, r: 10, wide: true },
  { n: 'locket', l: 28, t: 98, w: 66, r: 16 },
]
export default function Trinkets({ behind = false }: { behind?: boolean }) {
  return (
    <div className={`trinkets${behind ? ' behind' : ''}`} aria-hidden="true">
      {ITEMS.map((i) => (
        <img
          key={i.n}
          className={`trinket${i.wide ? ' wide-only' : ''}`}
          src={`/trinkets/${i.n}.webp`}
          alt=""
          draggable={false}
          loading="lazy"
          style={{ left: `${i.l}%`, top: `${i.t}%`, maxWidth: i.w, maxHeight: i.w, transform: `translate(-50%, -50%) rotate(${i.r}deg)` }}
        />
      ))}
    </div>
  )
}
