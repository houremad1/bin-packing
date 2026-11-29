
import random
import math
import time
from typing import List

from genetic_algorithm import (
    Individual,
    decode,
    fitness,
    initialize_population,
    tournament_selection,
    order_crossover,
    swap_mutation,
    apply_elitism
)
# termination

def termination(
    generation: int,
    max_generations: int,
    best_fitness: tuple[int, float],
    items: List[int],
    bin_capacity: int,
    no_improvement: int,
    patience: int = 50,
) -> bool:
    if bin_capacity <= 0:
        raise ValueError("Bin capacity must be positive")
    if max_generations < 1:
        raise ValueError("Maximum generations must be positive")
    if patience < 1:
        raise ValueError("Patience must be positive")
    if generation < 0 or no_improvement < 0:
        raise ValueError("Counters cannot be negative")

    if generation >= max_generations:
        return True

    # Stop when the theoretical minimum number of bins is reached:
    # the solution cannot use fewer bins than this.
    lower_bound = math.ceil(sum(items) / bin_capacity)
    if best_fitness[0] == lower_bound:
        return True

    if no_improvement >= patience:
        return True

    return False


# Local search (hill-climbing) on a packing.
# Works directly on bins (lists of item indices).
# Two neighbourhood moves:
#   MOVE : move one item to another bin that has room.
#   SWAP : exchange two items between two bins if both still fit.
# A step is accepted only if it removes a bin, or increases sum(load^2)
# (bins become more unbalanced -> a bin is closer to being emptied).
# Every accepted step strictly improves the fitness, so the loop always stops,
# and the packing always stays feasible (no bin ever exceeds its capacity).
def local_search(
    bins: List[List[int]], items: List[int], bin_capacity: int
) -> List[List[int]]:

    bins = [list(b) for b in bins]
    loads = [sum(items[i] for i in b) for b in bins]

    improved = True
    while improved:
        improved = False

        # ---------------- MOVE ----------------
        for a in range(len(bins)):
            for i in list(bins[a]):
                size = items[i]
                for b in range(len(bins)):
                    if a == b or loads[b] + size > bin_capacity:
                        continue
                    empties_a = len(bins[a]) == 1
                    gain = 2 * size * (loads[b] + size - loads[a])
                    if empties_a or gain > 0:
                        bins[a].remove(i)
                        bins[b].append(i)
                        loads[a] -= size
                        loads[b] += size
                        improved = True
                        break
                if improved:
                    break
            if improved:
                break

        if improved:
            keep = [k for k in range(len(bins)) if bins[k]]  # drop empty bins
            bins = [bins[k] for k in keep]
            loads = [loads[k] for k in keep]
            continue

        # ---------------- SWAP ----------------
        for a in range(len(bins)):
            for b in range(a + 1, len(bins)):
                for i in bins[a]:
                    for j in bins[b]:
                        si, sj = items[i], items[j]
                        if si == sj:
                            continue
                        new_a = loads[a] - si + sj
                        new_b = loads[b] - sj + si
                        if new_a > bin_capacity or new_b > bin_capacity:
                            continue
                        gain = new_a**2 + new_b**2 - loads[a] ** 2 - loads[b] ** 2
                        if gain > 0:
                            bins[a].remove(i)
                            bins[b].remove(j)
                            bins[a].append(j)
                            bins[b].append(i)
                            loads[a], loads[b] = new_a, new_b
                            improved = True
                            break
                    if improved:
                        break
                if improved:
                    break
            if improved:
                break

    return bins


# Individual learning (the "meme").
# 1. Decode the chromosome into bins (First Fit).
# 2. Improve the bins with local_search().
# 3. Write the improvement back into the chromosome (Lamarckian learning).
#
# Subtle point: the GA's fitness() always re-decodes a chromosome with First Fit,
# and First Fit on a re-ordered chromosome does not always rebuild exactly the
# same bins. So we try a few ways of flattening the improved bins into a
# chromosome and keep the best one, but never one that is worse than the
# original chromosome. => improve() can never make an individual worse.
def improve(
    chromosome: Individual, items: List[int], bin_capacity: int
) -> Individual:

    bins = decode(chromosome, items, bin_capacity)
    bins = local_search(bins, items, bin_capacity)

    # candidate 1: bin after bin, in the order local search produced
    candidate1 = [i for b in bins for i in b]

    # candidate 2: fullest bins first, biggest items first inside each bin
    sorted_bins = sorted(bins, key=lambda b: -sum(items[i] for i in b))
    candidate2 = [i for b in sorted_bins for i in sorted(b, key=lambda i: -items[i])]

    best = chromosome.copy()
    best_fitness = fitness(best, items, bin_capacity)
    for candidate in (candidate1, candidate2):
        candidate_fitness = fitness(candidate, items, bin_capacity)
        if candidate_fitness < best_fitness:
            best, best_fitness = candidate, candidate_fitness
    return best


# The Memetic Algorithm: a standard GA loop with 3 additions (marked  <<< MA ).
def memetic_algorithm(
    items: List[int],
    bin_capacity: int,
    population_size: int = 100,
    max_generations: int = 200,
    tournament_size: int = 3,
    crossover_rate: float = 0.8,
    mutation_rate: float = 0.1,
    elite_size: int = 2,
    patience: int = 50,
    history: list | None = None,
) -> tuple[Individual, List[List[int]], tuple[int, float]]:

    # 0. Input validation
    if not items:
        raise ValueError("Items cannot be empty")

    if type(bin_capacity) is not int or bin_capacity <= 0:
        raise ValueError("Bin capacity must be a positive integer")

    if any(type(size) is not int or size <= 0 for size in items):
        raise ValueError("Item sizes must be positive integers")

    if any(size > bin_capacity for size in items):
        raise ValueError("Item exceeds bin capacity")

    if type(population_size) is not int or population_size < 2:
        raise ValueError("Population size must be at least 2")

    if type(max_generations) is not int or max_generations < 1:
        raise ValueError("Maximum generations must be positive")

    if type(tournament_size) is not int or not 1 <= tournament_size <= population_size:
        raise ValueError("Invalid tournament size")

    if not 0 <= crossover_rate <= 1:
        raise ValueError("Crossover rate must be between 0 and 1")

    if not 0 <= mutation_rate <= 1:
        raise ValueError("Mutation rate must be between 0 and 1")

    if type(elite_size) is not int or not 0 <= elite_size < population_size:
        raise ValueError("Invalid elite size")

    if type(patience) is not int or patience < 1:
        raise ValueError("Patience must be positive")

    # 1. Initialize population
    population = initialize_population(items, population_size)

    # <<< MA (change 1): every individual of the first generation learns
    population = [improve(c, items, bin_capacity) for c in population]

    # 2. Find the initial best chromosome
    best_chromosome = min(
        population, key=lambda chromosome: fitness(chromosome, items, bin_capacity)
    ).copy()

    best_fitness = fitness(best_chromosome, items, bin_capacity)

    generation = 0
    no_improvement = 0
    if history is not None:
        history.append(best_fitness[0])  # best number of bins per generation

    # 3. Repeat until a termination condition is reached
    while not termination(
        generation,
        max_generations,
        best_fitness,
        items,
        bin_capacity,
        no_improvement,
        patience,
    ):

        # 4. Preserve the best chromosomes
        new_population = apply_elitism(population, items, bin_capacity, elite_size)

        # 5. Generate offspring
        while len(new_population) < population_size:

            # Parent selection
            parent1 = tournament_selection(
                population, items, bin_capacity, tournament_size
            )

            parent2 = tournament_selection(
                population, items, bin_capacity, tournament_size
            )

            # Crossover
            if random.random() < crossover_rate:
                child1, child2 = order_crossover(parent1, parent2)
            else:
                child1 = parent1.copy()
                child2 = parent2.copy()

            # Mutation
            child1 = swap_mutation(child1, mutation_rate)
            child2 = swap_mutation(child2, mutation_rate)

            # <<< MA (change 2): each new child learns (local search) before joining
            child1 = improve(child1, items, bin_capacity)

            # Add offspring to the new population
            new_population.append(child1)

            if len(new_population) < population_size:
                # <<< MA (change 3): same for the second child
                child2 = improve(child2, items, bin_capacity)
                new_population.append(child2)

        # 6. Replace the old population
        population = new_population

        # 7. Find the best chromosome in this generation
        current_best = min(
            population, key=lambda chromosome: fitness(chromosome, items, bin_capacity)
        )

        current_fitness = fitness(current_best, items, bin_capacity)

        # 8. Update the global best solution
        if current_fitness < best_fitness:
            best_chromosome = current_best.copy()
            best_fitness = current_fitness
            no_improvement = 0
        else:
            no_improvement += 1

        generation += 1
        if history is not None:
            history.append(best_fitness[0])

    # 9. Decode the best chromosome
    best_bins = decode(best_chromosome, items, bin_capacity)

    # 10. Return the final solution
    return best_chromosome, best_bins, best_fitness


# Performance metrics : solution quality + computation time.
# Returns everything the comparison display needs for the MA.
def run_with_metrics(items: List[int], bin_capacity: int, **params) -> dict:
    history = []
    start = time.perf_counter()
    chromosome, bins, fit = memetic_algorithm(
        items, bin_capacity, history=history, **params
    )
    elapsed = time.perf_counter() - start

    lower_bound = math.ceil(sum(items) / bin_capacity)
    loads = [sum(items[i] for i in b) for b in bins]
    return {
        "algorithm": "Memetic Algorithm",
        "chromosome": chromosome,
        "bins": bins,
        "num_bins": len(bins),
        "theoretical_min_bins": lower_bound,
        "avg_utilization": sum(loads) / (len(bins) * bin_capacity),
        "time_seconds": elapsed,
        "generations": len(history) - 1,
        "history": history,  # best bin count after each generation (for plots)
    }


if __name__ == "__main__":
    items = [4, 7, 2, 5, 8, 3, 6, 4]
    bin_capacity = 10

    best_chromosome, best_bins, best_fitness = memetic_algorithm(
        items=items,
        bin_capacity=bin_capacity,
        population_size=100,
        max_generations=200,
        tournament_size=3,
        crossover_rate=0.8,
        mutation_rate=0.1,
        elite_size=2,
        patience=50,
    )

    print("Items:", items)
    print("Bin capacity:", bin_capacity)
    print("Best chromosome:", best_chromosome)
    print("Best fitness:", best_fitness)
    print("Number of bins:", len(best_bins))
    print("Theoretical minimum:", math.ceil(sum(items) / bin_capacity))

    print("\nBin Packing Result:")
    for i, bin_items in enumerate(best_bins):
        sizes = [items[index] for index in bin_items]
        load = sum(sizes)
        print(f"Bin {i + 1}: {sizes} | Load: {load}/{bin_capacity}")

    print("\nMetrics:")
    m = run_with_metrics(items, bin_capacity)
    print("Bins used:", m["num_bins"], "| Theoretical min:", m["theoretical_min_bins"])
    print("Avg utilization: {:.1%}".format(m["avg_utilization"]))
    print("Time: {:.3f}s | Generations: {}".format(m["time_seconds"], m["generations"]))
