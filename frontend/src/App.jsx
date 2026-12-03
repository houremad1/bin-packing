import { useState } from 'react'

const engine = import.meta.env.VITE_ENGINE === 'js' ? import('./solvers.js') : import('./python.js')

const ALGORITHMS = {
  backtracking: 'Backtracking',
  genetic: 'Genetic Algorithm',
  memetic: 'Memetic Algorithm',
}

const SETTINGS = [
  ['population_size', 'Population size', 1],
  ['max_generations', 'Max generations', 1],
  ['crossover_rate', 'Crossover rate', 0.05],
  ['mutation_rate', 'Mutation rate', 0.05],
]

const color = (i) => `hsl(${(i * 47) % 360} 70% 80%)`

const formatTime = (t) => (t < 1 ? `${(t * 1000).toFixed(1)} ms` : `${t.toFixed(2)} s`)

function parseItems(text, capacity) {
  const items = text.split(/[\s,]+/).filter(Boolean).map(Number)
  if (!items.length) return [items, 'Add at least one item']
  if (items.some((n) => !Number.isInteger(n) || n <= 0)) return [items, 'Sizes must be positive whole numbers']
  if (items.some((n) => n > capacity)) return [items, `Every item must fit in a bin (≤ ${capacity})`]
  return [items, '']
}

export default function App() {
  const [itemsText, setItemsText] = useState('4, 3, 5, 4, 1, 2, 4')
  const [capacity, setCapacity] = useState(8)
  const [chosen, setChosen] = useState(Object.keys(ALGORITHMS))
  const [params, setParams] = useState({ population_size: 100, max_generations: 200, crossover_rate: 0.8, mutation_rate: 0.1 })
  const [run, setRun] = useState(null)
  const [active, setActive] = useState('')
  const [loading, setLoading] = useState('')
  const [serverError, setServerError] = useState('')

  const capacityError = Number.isInteger(capacity) && capacity > 0 ? '' : 'Capacity must be a positive whole number'
  const [items, itemsError] = parseItems(itemsText, capacity)
  const canSolve = !itemsError && !capacityError && chosen.length > 0 && !loading

  function toggle(key) {
    setChosen(chosen.includes(key) ? chosen.filter((k) => k !== key) : [...chosen, key])
  }

  function randomItems() {
    const list = Array.from({ length: 12 }, () => 1 + Math.floor(Math.random() * capacity))
    setItemsText(list.join(', '))
  }

  async function solve() {
    setServerError('')
    try {
      const solver = await engine
      setLoading(solver.loaded ? 'Solving…' : 'Loading Python…')
      await new Promise((resolve) => setTimeout(resolve, 50))
      const results = await solver.solve({ items, capacity, params, algorithms: chosen })
      setRun({ items, capacity, results })
      setActive((results.find((r) => !r.error) || results[0]).name)
    } catch (error) {
      setServerError(`Something went wrong: ${error.message || error}`)
    }
    setLoading('')
  }

  const results = run ? run.results : []
  const solved = results.filter((r) => !r.error)
  const best = solved.reduce((a, b) => (!a || b.num_bins < a.num_bins || (b.num_bins === a.num_bins && b.time < a.time) ? b : a), null)
  const shown = results.find((r) => r.name === active)

  return (
    <div className="page">
      <header>
        <h1>Bin Packing Solver</h1>
        <p className="muted">Pack items into as few bins as possible and compare three algorithms.</p>
      </header>

      <section className="card inputs">
        <div className="field grow">
          <div className="row-between">
            <label htmlFor="items">Item sizes</label>
            <button className="link" onClick={randomItems}>Random</button>
          </div>
          <textarea id="items" rows="2" value={itemsText} onChange={(e) => setItemsText(e.target.value)} aria-invalid={!!itemsError} />
          <span className={itemsError ? 'error' : 'muted small'}>
            {itemsError || `${items.length} items · total size ${items.reduce((a, b) => a + b, 0)}`}
          </span>
        </div>

        <div className="field capacity">
          <label htmlFor="capacity">Bin capacity</label>
          <input id="capacity" type="number" min="1" value={capacity} onChange={(e) => setCapacity(Number(e.target.value))} aria-invalid={!!capacityError} />
          {capacityError && <span className="error">{capacityError}</span>}
        </div>

        <fieldset className="field full">
          <legend>Algorithms</legend>
          <div className="pills">
            {Object.entries(ALGORITHMS).map(([key, name]) => (
              <label key={key} className="pill">
                <input type="checkbox" checked={chosen.includes(key)} onChange={() => toggle(key)} />
                {name}
              </label>
            ))}
          </div>
          {chosen.includes('backtracking') && items.length > 15 && (
            <span className="muted small">Backtracking tries every option, so it can take a while with more than 15 items.</span>
          )}
        </fieldset>

        <details className="full">
          <summary>Advanced settings (GA / MA)</summary>
          <div className="settings">
            {SETTINGS.map(([key, label, step]) => (
              <div key={key} className="field">
                <label htmlFor={key}>{label}</label>
                <input id={key} type="number" step={step} min="0" value={params[key]} onChange={(e) => setParams({ ...params, [key]: Number(e.target.value) })} />
              </div>
            ))}
          </div>
        </details>

        <div className="full actions">
          {serverError && <span className="error">{serverError}</span>}
          <button className="primary" disabled={!canSolve} onClick={solve}>
            {loading || 'Solve'}
          </button>
        </div>
      </section>

      {!run && <p className="empty muted">Results will appear here after you press Solve.</p>}

      {run && (
        <>
          <h2>Results</h2>
          <div className="summary">
            {results.map((r) => (
              <button key={r.name} className={`card stat ${r.name === active ? 'active' : ''}`} onClick={() => setActive(r.name)} aria-pressed={r.name === active}>
                <div className="row-between">
                  <span className="stat-name">{ALGORITHMS[r.name]}</span>
                  {r === best && <span className="badge">Best</span>}
                </div>
                {r.error ? (
                  <span className="error">Not available</span>
                ) : (
                  <>
                    <span className="stat-value">{r.num_bins} <small>bins</small></span>
                    <span className="muted small">
                      Lower bound {r.lower_bound} · {(r.utilization * 100).toFixed(1)}% full · {formatTime(r.time)}
                    </span>
                  </>
                )}
              </button>
            ))}
          </div>

          {shown && (
            <section className="card">
              <h3>{ALGORITHMS[shown.name]}</h3>
              {shown.error ? (
                <p className="error">{shown.error}</p>
              ) : (
                <div className="bins">
                  {shown.bins.map((bin, b) => (
                    <div key={`${shown.name}-${b}`} className="bin-col">
                      <div className="bin">
                        {bin.map((i) => (
                          <div key={i} className="block" title={`Item ${i + 1} · size ${run.items[i]}`}
                            style={{ height: `${(run.items[i] / run.capacity) * 100}%`, background: color(i) }}>
                            {run.items[i]}
                          </div>
                        ))}
                      </div>
                      <span className="small">Bin {b + 1}</span>
                      <span className="muted small">{shown.loads[b]}/{run.capacity}</span>
                    </div>
                  ))}
                </div>
              )}
            </section>
          )}
        </>
      )}
    </div>
  )
}
