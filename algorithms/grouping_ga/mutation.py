from math import ceil, exp, log
from .repair import repair


def mutate(solution, item_weights, capacity, k, rng):

    # Count bins that are not completely full
    incomplete = 0

    for load in solution["loads"]:
        if load < capacity:
            incomplete += 1

    if incomplete == 0:
        return solution

    # Calculate attenuation
    if incomplete == 1:
        attenuation = 1.0
    else:
        attenuation = exp(-log(incomplete) / max(k, 1e-15))

    # Calculate the elimination fraction
    fraction = (2 - incomplete / len(solution["bins"])) * attenuation

    # Calculate how many bins will be eliminated
    random_value = rng.random()

    eliminate_value = incomplete * fraction * (1 - random_value * attenuation)

    eliminate = ceil(eliminate_value)

    if eliminate < 1:
        eliminate = 1

    if eliminate > incomplete:
        eliminate = incomplete

    if not eliminate:
        return solution

    # Sort bins by their loads in descending order
    ranked = []

    for i in range(len(solution["bins"])):
        ranked.append(i)

    ranked.sort(
        key=lambda index: solution["loads"][index],
        reverse=True
    )

    # Keep the bins that will not be eliminated
    retained = []

    for index in ranked[:-eliminate]:
        retained.append(solution["bins"][index])

    # Collect items from eliminated bins
    free_items = []

    for index in ranked[-eliminate:]:
        for item_index in solution["bins"][index]:
            free_items.append(item_index)

    # Repair the solution
    return repair(
        retained,
        free_items,
        item_weights,
        capacity,
        rng,
        expanded=False
    )
