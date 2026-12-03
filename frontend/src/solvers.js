export const loaded = true

const sumOf = (bin, items) => bin.reduce((total, i) => total + items[i], 0)
const randomInt = (n) => Math.floor(Math.random() * n)

function firstFit(order, items, cap) {
  const bins = []
  const loads = []
  for (const i of order) {
    const b = loads.findIndex((load) => load + items[i] <= cap)
    if (b === -1) {
      bins.push([i])
      loads.push(items[i])
    } else {
      bins[b].push(i)
      loads[b] += items[i]
    }
  }
  return bins
}

function fitness(order, items, cap) {
  const bins = firstFit(order, items, cap)
  return [bins.length, -bins.reduce((total, b) => total + (sumOf(b, items) / cap) ** 2, 0)]
}

const better = (a, b) => a[0] < b[0] || (a[0] === b[0] && a[1] < b[1])

function shuffle(n) {
  const order = [...Array(n).keys()]
  for (let i = n - 1; i > 0; i--) {
    const j = randomInt(i + 1)
    ;[order[i], order[j]] = [order[j], order[i]]
  }
  return order
}

function tournament(population) {
  const picks = Array.from({ length: 3 }, () => population[randomInt(population.length)])
  return picks.reduce((a, b) => (better(b.fit, a.fit) ? b : a))
}

function orderCrossover(a, b) {
  const n = a.length
  if (n < 2) return [[...a], [...b]]
  let start = randomInt(n)
  let end = randomInt(n)
  while (end === start) end = randomInt(n)
  if (start > end) [start, end] = [end, start]

  const child = (first, second) => {
    const c = Array(n).fill(null)
    for (let i = start; i <= end; i++) c[i] = first[i]
    const used = new Set(c.slice(start, end + 1))
    const rest = []
    for (let k = 1; k <= n; k++) {
      const gene = second[(end + k) % n]
      if (!used.has(gene)) rest.push(gene)
    }
    let pos = (end + 1) % n
    for (const gene of rest) {
      while (c[pos] !== null) pos = (pos + 1) % n
      c[pos] = gene
    }
    return c
  }
  return [child(a, b), child(b, a)]
}

function swapMutation(order, rate) {
  const mutated = [...order]
  if (mutated.length >= 2 && Math.random() < rate) {
    const i = randomInt(mutated.length)
    let j = randomInt(mutated.length)
    while (i === j) j = randomInt(mutated.length)
    ;[mutated[i], mutated[j]] = [mutated[j], mutated[i]]
  }
  return mutated
}

function localSearch(start, items, cap) {
  let bins = start.map((b) => [...b])
  let loads = bins.map((b) => sumOf(b, items))
  let improved = true
  while (improved) {
    improved = false

    move: for (let a = 0; a < bins.length; a++) {
      for (const i of [...bins[a]]) {
        for (let b = 0; b < bins.length; b++) {
          const size = items[i]
          if (a === b || loads[b] + size > cap) continue
          if (bins[a].length === 1 || 2 * size * (loads[b] + size - loads[a]) > 0) {
            bins[a].splice(bins[a].indexOf(i), 1)
            bins[b].push(i)
            loads[a] -= size
            loads[b] += size
            improved = true
            break move
          }
        }
      }
    }

    if (improved) {
      const keep = bins.map((_, k) => k).filter((k) => bins[k].length)
      bins = keep.map((k) => bins[k])
      loads = keep.map((k) => loads[k])
      continue
    }

    swap: for (let a = 0; a < bins.length; a++) {
      for (let b = a + 1; b < bins.length; b++) {
        for (const i of bins[a]) {
          for (const j of bins[b]) {
            if (items[i] === items[j]) continue
            const newA = loads[a] - items[i] + items[j]
            const newB = loads[b] - items[j] + items[i]
            if (newA > cap || newB > cap) continue
            if (newA ** 2 + newB ** 2 - loads[a] ** 2 - loads[b] ** 2 > 0) {
              bins[a].splice(bins[a].indexOf(i), 1, j)
              bins[b].splice(bins[b].indexOf(j), 1, i)
              loads[a] = newA
              loads[b] = newB
              improved = true
              break swap
            }
          }
        }
      }
    }
  }
  return bins
}

function improve(order, items, cap) {
  const bins = localSearch(firstFit(order, items, cap), items, cap)
  const flat = bins.flat()
  const sorted = [...bins]
    .sort((x, y) => sumOf(y, items) - sumOf(x, items))
    .flatMap((b) => [...b].sort((x, y) => items[y] - items[x]))
  let best = order
  let bestFit = fitness(order, items, cap)
  for (const candidate of [flat, sorted]) {
    const fit = fitness(candidate, items, cap)
    if (better(fit, bestFit)) {
      best = candidate
      bestFit = fit
    }
  }
  return best
}

function evolve(items, cap, params, memetic) {
  const { population_size: size, max_generations: generations, crossover_rate: crossRate, mutation_rate: mutRate } = params
  if (!Number.isInteger(size) || size < 3) throw new Error('Population size must be at least 3')
  if (!Number.isInteger(generations) || generations < 1) throw new Error('Max generations must be positive')
  if (!(crossRate >= 0 && crossRate <= 1)) throw new Error('Crossover rate must be between 0 and 1')
  if (!(mutRate >= 0 && mutRate <= 1)) throw new Error('Mutation rate must be between 0 and 1')

  const make = (order) => {
    const learned = memetic ? improve(order, items, cap) : order
    return { order: learned, fit: fitness(learned, items, cap) }
  }
  const bestOf = (list) => list.reduce((a, b) => (better(b.fit, a.fit) ? b : a))
  const lowerBound = Math.ceil(items.reduce((a, b) => a + b, 0) / cap)

  let population = Array.from({ length: size }, () => make(shuffle(items.length)))
  let best = bestOf(population)
  let noImprovement = 0

  for (let g = 0; g < generations && best.fit[0] > lowerBound && noImprovement < 50; g++) {
    const next = [...population].sort((a, b) => (better(a.fit, b.fit) ? -1 : better(b.fit, a.fit) ? 1 : 0)).slice(0, 2)
    while (next.length < size) {
      const p1 = tournament(population).order
      const p2 = tournament(population).order
      const [c1, c2] = Math.random() < crossRate ? orderCrossover(p1, p2) : [[...p1], [...p2]]
      next.push(make(swapMutation(c1, mutRate)))
      if (next.length < size) next.push(make(swapMutation(c2, mutRate)))
    }
    population = next
    const current = bestOf(population)
    if (better(current.fit, best.fit)) {
      best = current
      noImprovement = 0
    } else {
      noImprovement++
    }
  }
  return firstFit(best.order, items, cap)
}

function backtracking(items, cap) {
  if (items.some((size) => size > cap)) throw new Error('Item exceeds bin capacity')
  let best = null
  const search = (rest, bins) => {
    if (best && bins.length >= best.length) return
    if (rest.length === 0) {
      best = bins.map((b) => b.slice(1))
      return
    }
    const value = rest[0]
    for (let i = 0; i < bins.length; i++) {
      if (value <= bins[i][0]) {
        bins[i].push(value)
        bins[i][0] -= value
        search(rest.slice(1), bins)
        bins[i].pop()
        bins[i][0] += value
      }
    }
    bins.push([cap - value, value])
    search(rest.slice(1), bins)
    bins.pop()
  }
  search(items, [])
  const free = {}
  items.forEach((size, index) => (free[size] ||= []).push(index))
  return best.map((sizes) => sizes.map((size) => free[size].pop()))
}

const SOLVERS = {
  backtracking: (items, cap) => backtracking(items, cap),
  genetic: (items, cap, params) => evolve(items, cap, params, false),
  memetic: (items, cap, params) => evolve(items, cap, params, true),
}

export async function solve({ items, capacity, params, algorithms }) {
  const total = items.reduce((a, b) => a + b, 0)
  return algorithms.map((name) => {
    const start = performance.now()
    try {
      const bins = SOLVERS[name](items, capacity, params)
      return {
        name,
        bins,
        loads: bins.map((b) => sumOf(b, items)),
        num_bins: bins.length,
        lower_bound: Math.ceil(total / capacity),
        utilization: total / (bins.length * capacity),
        time: (performance.now() - start) / 1000,
      }
    } catch (error) {
      return { name, error: error.message }
    }
  })
}
