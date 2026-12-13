# Genetic Algorithm experiments

- Items: 60 items, sizes 25-50, bin capacity 100
- Lower bound: 23 bins
- Every setting was run 5 times, the numbers are averages
- Default settings: {'population_size': 30, 'max_generations': 100, 'tournament_size': 3, 'crossover_rate': 0.8, 'mutation_rate': 0.1, 'elite_size': 2, 'patience': 50} (tournament, OX, swap)

## Genetic Algorithm

| Setting | Avg bins | Best bins | Avg time (s) | Avg generations |
|---|---|---|---|---|
| GA | 25.00 | 25 | 0.47 | 100.0 |

## GA - Effect of parent selection

| Setting | Avg bins | Best bins | Avg time (s) | Avg generations |
|---|---|---|---|---|
| Tournament | 25.00 | 25 | 0.46 | 100.0 |
| Rank | 25.00 | 25 | 2.78 | 100.0 |

## GA - Effect of crossover

| Setting | Avg bins | Best bins | Avg time (s) | Avg generations |
|---|---|---|---|---|
| OX | 25.00 | 25 | 0.47 | 100.0 |
| PMX | 25.00 | 25 | 0.47 | 100.0 |

## GA - Effect of mutation

| Setting | Avg bins | Best bins | Avg time (s) | Avg generations |
|---|---|---|---|---|
| Swap | 25.00 | 25 | 0.47 | 100.0 |
| Inversion | 25.00 | 25 | 0.43 | 92.2 |
