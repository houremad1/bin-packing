import { useState } from 'react'
import { engine, formatTime, parseItems, Bins } from './shared.jsx'

const VARIANTS = {
  genetic: ['Permutation GA', '#2563eb'],
  grouping: ['Grouping GA', '#ea580c'],
}

const EXAMPLE = '7, 6, 5, 4, 3, 3, 6, 5, 4, 7, 3, 4, 5, 6, 4, 3, 5, 7, 6, 4, 3, 5, 4, 6, 3, 7, 5, 4, 6, 3, 4, 5, 6, 7, 3, 4, 5, 4, 3, 6'

function Chart({ results, lowerBound }) {
  const width = 900
  const height = 260
  const pad = 44
  const length = Math.max(2, ...results.map((r) => r.history.length))
  const values = [lowerBound, ...results.flatMap((r) => r.history)]
  const bottom = Math.min(...values)
  const span = Math.max(1, Math.max(...values) - bottom)
  const step = Math.ceil(span / 6)
  const ticks = Array.from({ length: Math.floor(span / step) + 1 }, (_, k) => bottom + k * step)
  const x = (g) => pad + (g / (length - 1)) * (width - pad - 16)
  const y = (v) => height - pad - ((v - bottom) / span) * (height - pad - 16)

  return (
    <svg viewBox={`0 0 ${width} ${height}`} className="chart" role="img" aria-label="Best number of bins per generation">
      {ticks.map((t) => (
        <g key={t}>
          <line x1={pad} x2={width - 16} y1={y(t)} y2={y(t)} stroke="#e4e4e7" />
          <text x={pad - 8} y={y(t) + 4} textAnchor="end">{t}</text>
        </g>
      ))}
      <line x1={pad} x2={width - 16} y1={y(lowerBound)} y2={y(lowerBound)} stroke="#a1a1aa" strokeDasharray="5 4" />
      {results.map((r) => (
        <g key={r.name} stroke={VARIANTS[r.name][1]} fill={VARIANTS[r.name][1]}>
          <polyline fill="none" strokeWidth="2.5" points={r.history.map((v, g) => `${x(g)},${y(v)}`).join(' ')} />
          <circle cx={x(r.history.length - 1)} cy={y(r.history.at(-1))} r="5" />
        </g>
      ))}
      <text x={(width + pad) / 2} y={height - 8} textAnchor="middle">Generation ({length - 1})</text>
      <text x={14} y={height / 2} textAnchor="middle" transform={`rotate(-90 14 ${height / 2})`}>Best bins</text>
    </svg>
  )
}

export default function Compare() {
  const [itemsText, setItemsText] = useState(EXAMPLE)
  const [capacity, setCapacity] = useState(10)
  const [params, setParams] = useState({ population_size: 50, max_generations: 100 })
  const [run, setRun] = useState(null)
  const [loading, setLoading] = useState('')
  const [serverError, setServerError] = useState('')

  const [items, itemsError] = parseItems(itemsText, capacity)
  const capacityError = Number.isInteger(capacity) && capacity > 0 ? '' : 'Capacity must be a positive whole number'
  const canRun = !itemsError && !capacityError && params.population_size >= 3 && params.max_generations >= 1 && !loading

  function randomItems() {
    setItemsText(Array.from({ length: 40 }, () => 1 + Math.floor(Math.random() * capacity)).join(', '))
  }

  async function compare() {
    setServerError('')
    try {
      const solver = await engine
      setLoading(solver.loaded ? 'Running…' : 'Loading Python…')
      await new Promise((resolve) => setTimeout(resolve, 50))
      const results = await solver.solve({ items, capacity, params, algorithms: Object.keys(VARIANTS) })
      setRun({ items, capacity, results })
    } catch (error) {
      setServerError(`Something went wrong: ${error.message || error}`)
    }
    setLoading('')
  }

  const solved = run ? run.results.filter((r) => !r.error) : []

  return (
    <div className="page">
      <header>
        <a className="link" href="#">← Back to the solver</a>
        <h1>Permutation GA vs Grouping GA</h1>
        <p className="muted">Both genetic algorithms run on the same items with the same population size and generation limit.</p>
      </header>

      <section className="card inputs">
        <div className="field grow">
          <div className="row-between">
            <label htmlFor="cmp-items">Item sizes</label>
            <button className="link" onClick={randomItems}>Random</button>
          </div>
          <textarea id="cmp-items" rows="2" value={itemsText} onChange={(e) => setItemsText(e.target.value)} aria-invalid={!!itemsError} />
          <span className={itemsError ? 'error' : 'muted small'}>
            {itemsError || `${items.length} items · total size ${items.reduce((a, b) => a + b, 0)}`}
          </span>
        </div>

        <div className="field capacity">
          <label htmlFor="cmp-capacity">Bin capacity</label>
          <input id="cmp-capacity" type="number" min="1" value={capacity} onChange={(e) => setCapacity(Number(e.target.value))} aria-invalid={!!capacityError} />
          {capacityError && <span className="error">{capacityError}</span>}
        </div>

        <div className="settings full">
          <div className="field">
            <label htmlFor="cmp-pop">Population size</label>
            <input id="cmp-pop" type="number" min="3" value={params.population_size} onChange={(e) => setParams({ ...params, population_size: Number(e.target.value) })} />
          </div>
          <div className="field">
            <label htmlFor="cmp-gen">Max generations</label>
            <input id="cmp-gen" type="number" min="1" value={params.max_generations} onChange={(e) => setParams({ ...params, max_generations: Number(e.target.value) })} />
          </div>
        </div>

        <div className="full actions">
          {serverError && <span className="error">{serverError}</span>}
          <button className="primary" disabled={!canRun} onClick={compare}>{loading || 'Compare'}</button>
        </div>
      </section>

      {!run && <p className="empty muted">The comparison will appear here after you press Compare.</p>}

      {run && (
        <>
          <h2>Results</h2>
          <div className="summary">
            {run.results.map((r) => (
              <div key={r.name} className="card stat">
                <span className="stat-name"><span className="dot" style={{ background: VARIANTS[r.name][1] }} />{VARIANTS[r.name][0]}</span>
                {r.error ? (
                  <span className="error">{r.error}</span>
                ) : (
                  <>
                    <span className="stat-value">{r.num_bins} <small>bins</small></span>
                    <span className="muted small">
                      Lower bound {r.lower_bound} · {(r.utilization * 100).toFixed(1)}% full · {formatTime(r.time)} · {r.history.length - 1} generations
                    </span>
                  </>
                )}
              </div>
            ))}
          </div>

          {solved.length > 0 && (
            <section className="card">
              <h3>Best number of bins per generation</h3>
              <Chart results={solved} lowerBound={solved[0].lower_bound} />
              <div className="legend muted small">
                {solved.map((r) => (
                  <span key={r.name}><span className="dot" style={{ background: VARIANTS[r.name][1] }} />{VARIANTS[r.name][0]}</span>
                ))}
                <span><span className="dash" />Lower bound</span>
              </div>
            </section>
          )}

          {solved.map((r) => (
            <section key={r.name} className="card spaced">
              <h3>{VARIANTS[r.name][0]}</h3>
              <Bins result={r} items={run.items} capacity={run.capacity} />
            </section>
          ))}
        </>
      )}
    </div>
  )
}
