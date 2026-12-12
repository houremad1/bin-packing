from itertools import zip_longest
from .repair import repair

def ordered(parent):
    bin_data = []

    for bin_items, load in zip(parent["bins"], parent["loads"]):
        bin_data.append((bin_items, load))

    bin_data.sort(key=lambda pair: (-pair[1], len(pair[0])))

    ordered_bins = []
    for bin_items, load in bin_data:
        ordered_bins.append(bin_items)

    return ordered_bins

def crossover(parent1, parent2, item_weights, capacity, rng):

    used = set()
    bins = []

    # Sort bins of both parents
    parent1_bins = ordered(parent1)
    parent2_bins = ordered(parent2)

    # Combine bins from both parents
    for bin1, bin2 in zip_longest(parent1_bins, parent2_bins):

        if rng.random() < 0.5:
            pair = (bin1, bin2)
        else:
            pair = (bin2, bin1)

        for group in pair:
            if group is not None and used.isdisjoint(group):
                bins.append(group)
                used.update(group)

    # Find items that were not selected
    free_items = []

    for i in range(len(item_weights)):
        if i not in used:
            free_items.append(i)

    # Repair the new solution
    return repair(
        bins,
        free_items,
        item_weights,
        capacity,
        rng,
        expanded=True
    )
