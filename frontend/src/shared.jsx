export const engine = import('./python.js')

export const color = (i) => `hsl(${(i * 47) % 360} 70% 80%)`

export const formatTime = (t) => (t < 1 ? `${(t * 1000).toFixed(1)} ms` : `${t.toFixed(2)} s`)

export function parseItems(text, capacity) {
  const items = text.split(/[\s,]+/).filter(Boolean).map(Number)
  if (!items.length) return [items, 'Add at least one item']
  if (items.some((n) => !Number.isInteger(n) || n <= 0)) return [items, 'Sizes must be positive whole numbers']
  if (items.some((n) => n > capacity)) return [items, `Every item must fit in a bin (≤ ${capacity})`]
  return [items, '']
}

export function Bins({ result, items, capacity }) {
  return (
    <div className="bins">
      {result.bins.map((bin, b) => (
        <div key={`${result.name}-${b}`} className="bin-col">
          <div className="bin">
            {bin.map((i) => (
              <div key={i} className="block" title={`Item ${i + 1} · size ${items[i]}`}
                style={{ height: `${(items[i] / capacity) * 100}%`, background: color(i) }}>
                {items[i]}
              </div>
            ))}
          </div>
          <span className="small">Bin {b + 1}</span>
          <span className="muted small">{result.loads[b]}/{capacity}</span>
        </div>
      ))}
    </div>
  )
}
