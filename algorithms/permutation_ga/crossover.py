import random

from .representation import Individual


# Select two random crossover points.
# Copy a segment from the first parent to the child.
# Take the remaining genes from the second parent in the same order.
# Skip genes that already exist in the copied segment to avoid duplicates.
# Fill the empty positions in circular order.
# Repeat the process with swapped parents to create the second child.
def order_crossover(
    parent1: Individual, parent2: Individual
) -> tuple[Individual, Individual]:

    size = len(parent1)
    if size != len(parent2) or sorted(parent1) != sorted(parent2):
        raise ValueError("Parents must contain the same genes")
    if len(set(parent1)) != size:
        raise ValueError("Parents must be valid permutations")
    if size < 2:
        return parent1.copy(), parent2.copy()

    points = random.sample(range(size), 2)
    points.sort()
    start, end = points[0], points[1]

    def create_child(first_parent, second_parent):
        child = [None] * size
        child[start : end + 1] = first_parent[start : end + 1]
        used = set(child[start : end + 1])

        remaining = []
        for i in range(end + 1, end + 1 + size):
            gene = second_parent[i % size]
            if gene not in used:
                remaining.append(gene)

        position = (end + 1) % size
        for gene in remaining:
            while child[position] is not None:
                position = (position + 1) % size
            child[position] = gene
        return child

    child1 = create_child(parent1, parent2)
    child2 = create_child(parent2, parent1)
    return child1, child2
