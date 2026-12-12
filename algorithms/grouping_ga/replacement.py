from collections import Counter


def replacement_slots(population, allowed):

    # 1. Sort allowed chromosomes from worst to best
    ordered = sorted(
        allowed,
        key=lambda i: population[i]["quality"]
    )

    # 2. Count quality occurrences
    counts = Counter()

    for chromosome in population:

        score = chromosome["quality"]
        counts[score] += 1

    # 3. Initialize replacement groups
    duplicates = []
    others = []

    # 4. Separate duplicates from others
    for i in ordered:

        score = population[i]["quality"]

        if counts[score] > 1:

            duplicates.append(i)
            counts[score] -= 1

        else:

            others.append(i)

    # 5. Return replacement priorities
    return duplicates + others
 