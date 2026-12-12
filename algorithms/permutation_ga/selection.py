from .representation import Individual, fitness
from typing import List
import random


# Randomly select chromosomes from the population.
# Evaluate the fitness of each selected chromosome.
# Choose the chromosome with the best (lowest) fitness.
# Return a copy of the winner to avoid modifying the original.
def tournament_selection(
    population: List[Individual],
    items: List[int],
    bin_capacity: int,
    tournament_size: int = 3,
) -> Individual:

    if not population:
        raise ValueError("Population cannot be empty")
    if tournament_size > len(population) or tournament_size < 1:
        raise ValueError("Invalid tournament size")

    candidates = random.sample(population, tournament_size)
    fitness_values = []
    for chromosome in candidates:
        fitness_values.append(fitness(chromosome, items, bin_capacity))
    best_index = fitness_values.index(min(fitness_values))
    winner = candidates[best_index]

    return winner.copy()
