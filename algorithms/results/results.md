# Memetic Algorithm experiments

- Items: 60 items, sizes 25-50, bin capacity 100
- Lower bound: 23 bins
- Every setting was run 5 times, the numbers are averages
- Default settings: {'population_size': 30, 'max_generations': 100, 'tournament_size': 3, 'crossover_rate': 0.8, 'mutation_rate': 0.1, 'elite_size': 2, 'patience': 50}

## Effect of local search

| Setting | Avg bins | Best bins | Avg time (s) | Avg generations |
|---|---|---|---|---|
| With local search (MA) | 24.00 | 24 | 2.25 | 67.8 |
| Without local search (GA) | 25.00 | 25 | 0.44 | 100.0 |

## Effect of population size

| Setting | Avg bins | Best bins | Avg time (s) | Avg generations |
|---|---|---|---|---|
| Population 10 | 24.00 | 24 | 0.62 | 79.0 |
| Population 30 | 24.00 | 24 | 2.28 | 67.8 |
| Population 60 | 24.00 | 24 | 6.02 | 76.2 |
| Population 100 | 24.00 | 24 | 10.44 | 76.0 |

## Effect of elitism

| Setting | Avg bins | Best bins | Avg time (s) | Avg generations |
|---|---|---|---|---|
| Elite size 0 | 24.00 | 24 | 3.05 | 67.0 |
| Elite size 2 | 24.00 | 24 | 2.25 | 67.8 |
| Elite size 6 | 24.00 | 24 | 2.53 | 79.0 |

## Effect of survivor selection

| Setting | Avg bins | Best bins | Avg time (s) | Avg generations |
|---|---|---|---|---|
| Generational + elitism | 24.00 | 24 | 2.27 | 67.8 |
| Mu + Lambda | 24.00 | 24 | 3.00 | 80.4 |

## MA - Effect of parent selection

| Setting | Avg bins | Best bins | Avg time (s) | Avg generations |
|---|---|---|---|---|
| Tournament | 24.00 | 24 | 2.32 | 67.8 |
| Rank | 24.00 | 24 | 5.67 | 83.4 |

## MA - Effect of crossover

| Setting | Avg bins | Best bins | Avg time (s) | Avg generations |
|---|---|---|---|---|
| OX | 24.00 | 24 | 2.27 | 67.8 |
| PMX | 24.00 | 24 | 2.34 | 77.6 |

## MA - Effect of mutation

| Setting | Avg bins | Best bins | Avg time (s) | Avg generations |
|---|---|---|---|---|
| Swap | 24.00 | 24 | 2.28 | 67.8 |
| Inversion | 24.00 | 24 | 2.53 | 72.4 |
