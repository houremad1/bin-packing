from typing import List
from .representation import Individual, fitness

# Create a copy of the current population.
# Calculate the fitness of each chromosome.
# Sort chromosomes from best fitness to worst.
# Select the best chromosomes according to elite_size.
# Copy the selected chromosomes unchanged.
def apply_elitism(
    population: List[Individual],
    items: List[int],
    bin_capacity: int,
    elite_size: int = 2,
) -> List[Individual]:

    if elite_size < 0 or elite_size > len(population):
        raise ValueError("Invalid elite size")

    sorted_population = population.copy()
    #  sorted_population.sort(
    #     key=lambda chromosome: fitness(chromosome, items, bin_capacity)
    # )
    fitness_values = []
    for chromosome in sorted_population:
        fitness_values.append(fitness(chromosome, items, bin_capacity))

    for i in range(len(sorted_population)):
        for j in range(i + 1, len(sorted_population)):
            if fitness_values[i] > fitness_values[j]:
                fitness_values[i], fitness_values[j] = (
                    fitness_values[j],
                    fitness_values[i],
                )
                sorted_population[i], sorted_population[j] = (
                    sorted_population[j],
                    sorted_population[i],
                )
    elites = [chromosome.copy() for chromosome in sorted_population[:elite_size]]
    return elites
