import random

from .representation import Individual

# Check the mutation probability before applying mutation.
# Randomly select two different positions in the chromosome.
# Swap the genes at the selected positions.
# Return the modified chromosome while preserving a valid permutation.
def swap_mutation(chromosome: Individual, mutation_rate: float = 0.1) -> Individual:

    if mutation_rate < 0 or mutation_rate > 1:
        raise ValueError("Mutation rate must be between 0 and 1")

    mutated = chromosome.copy()
    if len(mutated) >= 2 and random.random() < mutation_rate:
        i = random.randint(0, len(mutated) - 1)
        j = random.randint(0, len(mutated) - 1)
        while i == j:
            j = random.randint(0, len(mutated) - 1)
        mutated[i], mutated[j] = mutated[j], mutated[i]
    return mutated
