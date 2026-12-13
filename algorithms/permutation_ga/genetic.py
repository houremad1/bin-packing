import random
from typing import List
import math

from .representation import (
    Individual,
    encode,
    decode,
    fitness,
    initialize_population,
)

from .selection import tournament_selection, rank_selection
from .crossover import order_crossover, pmx_crossover
from .mutation import swap_mutation, inversion_mutation
from .survivor_selection import apply_elitism


SELECTION_METHODS = ("tournament", "rank")
CROSSOVER_METHODS = ("ox", "pmx")
MUTATION_METHODS = ("swap", "inversion")


# Choose a parent with the selected parent selection method.
def select_parent(
    population: List[Individual],
    items: List[int],
    bin_capacity: int,
    selection: str = "tournament",
    tournament_size: int = 3,
) -> Individual:
    if selection == "rank":
        return rank_selection(population, items, bin_capacity)
    return tournament_selection(population, items, bin_capacity, tournament_size)


# Create two children with the selected crossover method.
def apply_crossover(
    parent1: Individual, parent2: Individual, crossover: str = "ox"
) -> tuple[Individual, Individual]:
    if crossover == "pmx":
        return pmx_crossover(parent1, parent2)
    return order_crossover(parent1, parent2)


# Mutate a chromosome with the selected mutation method.
def apply_mutation(
    chromosome: Individual, mutation_rate: float = 0.1, mutation: str = "swap"
) -> Individual:
    if mutation == "inversion":
        return inversion_mutation(chromosome, mutation_rate)
    return swap_mutation(chromosome, mutation_rate)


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

    lower_bound = math.ceil(sum(items) / bin_capacity)

    if generation >= max_generations:
        return True

    if best_fitness[0] == lower_bound:
        return True

    if no_improvement >= patience:
        return True

    return False


def genetic_algorithm(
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
    fitness_history: list | None = None,
    selection: str = "tournament",
    crossover: str = "ox",
    mutation: str = "swap",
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

    if selection not in SELECTION_METHODS:
        raise ValueError("Selection must be one of " + str(SELECTION_METHODS))

    if crossover not in CROSSOVER_METHODS:
        raise ValueError("Crossover must be one of " + str(CROSSOVER_METHODS))

    if mutation not in MUTATION_METHODS:
        raise ValueError("Mutation must be one of " + str(MUTATION_METHODS))

    # 1. Initialize population
    population = initialize_population(items, population_size)

    # 2. Find the initial best chromosome
    best_chromosome = min(
        population, key=lambda chromosome: fitness(chromosome, items, bin_capacity)
    ).copy()

    best_fitness = fitness(best_chromosome, items, bin_capacity)

    generation = 0
    no_improvement = 0
    if history is not None:
        history.append(best_fitness[0])
    if fitness_history is not None:
        fitness_history.append(-best_fitness[1])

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
            parent1 = select_parent(
                population, items, bin_capacity, selection, tournament_size
            )

            parent2 = select_parent(
                population, items, bin_capacity, selection, tournament_size
            )

            # Crossover
            if random.random() < crossover_rate:
                child1, child2 = apply_crossover(parent1, parent2, crossover)
            else:
                child1 = parent1.copy()
                child2 = parent2.copy()

            # Mutation
            child1 = apply_mutation(child1, mutation_rate, mutation)
            child2 = apply_mutation(child2, mutation_rate, mutation)

            # Add offspring to the new population
            new_population.append(child1)

            if len(new_population) < population_size:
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
        if fitness_history is not None:
            fitness_history.append(-best_fitness[1])

    # 9. Decode the best chromosome
    best_bins = decode(best_chromosome, items, bin_capacity)

    # 10. Return the final solution
    return best_chromosome, best_bins, best_fitness


if __name__ == "__main__":
    items = [6] * 20 + [5] * 20
    bin_capacity = 10
    history = []

    best_chromosome, best_bins, best_fitness = genetic_algorithm(
        items=items,
        bin_capacity=bin_capacity,
        population_size=100,
        max_generations=200,
        tournament_size=3,
        crossover_rate=0.8,
        mutation_rate=0.1,
        elite_size=2,
        patience=50,
        history=history,
    )

    print("History:", history)
    print("Generations:", len(history) - 1)
