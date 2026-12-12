import random
from typing import List

# Generate a random chromosome using permutation encoding.
# Each gene represents a unique item index, not its size.
# The chromosome determines the order in which items will
# be packed using the First Fit algorithm.
# This representation ensures that every item appears
# exactly once and supports Order Crossover (OX).
Individual = List[int]


def encode(items: List[int]) -> Individual:
    chromosome = list(range(len(items)))
    random.shuffle(chromosome)
    return chromosome


def decode(
    chromosome: Individual, items: List[int], bin_capacity: int
) -> List[List[int]]:
    # Decode a chromosome into bins using First Fit.
    # Each gene is an item index. Items are processed in
    # chromosome order and placed into the first bin with
    # enough remaining capacity.
    # A new bin is created when no existing bin can fit the item.
    if any(size > bin_capacity for size in items):
        raise ValueError("Item exceeds bin capacity")
    bins = []
    loads = []
    for item_index in chromosome:
        item_size = items[item_index]
        for i in range(len(bins)):
            if loads[i] + item_size <= bin_capacity:
                bins[i].append(item_index)
                loads[i] += item_size
                break

        else:
            bins.append([item_index])
            loads.append(item_size)

    return bins


#   Evaluate a chromosome using lexicographic fitness.
#     First priority: Minimize the number of bins.
#     Second priority: Maximize squared bin utilization.
#     Lower fitness values indicate better solutions.
def fitness(
    chromosome: Individual, items: List[int], bin_capacity: int
) -> tuple[int, float]:
    bins = decode(chromosome, items, bin_capacity)
    num_bins = len(bins)
    utilization_score = 0
    for bin_items in bins:
        bin_load = sum(items[index] for index in bin_items)
        utilization_score += (bin_load / bin_capacity) ** 2
    return (num_bins, -utilization_score)


# Generate the initial population for the Genetic Algorithm.
# Each individual is a randomly shuffled permutation
# of item indices, created using encode().
def initialize_population(items: List[int], population_size: int) -> List[Individual]:

    if type(population_size) is not int or population_size < 1:
        raise ValueError("Population size must be a positive integer")

    population = []
    for _ in range(population_size):
        population.append(encode(items))
    return population