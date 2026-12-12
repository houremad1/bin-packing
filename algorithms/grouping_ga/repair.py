from itertools import combinations
from .fitness import create_packing
from .initialization import insert_items


def exchange(bin_items, load, free_items, item_weights,
             capacity, out_count, in_count, expanded):

    # Try different combinations of outgoing items
    for outgoing in combinations(bin_items, out_count):

        old_weight = 0
        for index in outgoing:
            old_weight += item_weights[index]

        # Try different combinations of incoming items
        for incoming in combinations(free_items, in_count):

            new_weight = 0
            for index in incoming:
                new_weight += item_weights[index]

            if new_weight > old_weight + capacity - load:
                continue

            if new_weight < old_weight:
                continue

            if expanded and out_count == 2 and new_weight == old_weight:
                continue

            # Remove outgoing items from the bin
            for index in outgoing:
                bin_items.remove(index)

            # Remove incoming items from free items
            for index in incoming:
                free_items.remove(index)

            # Add incoming items to the bin
            for index in incoming:
                bin_items.append(index)

            # Return outgoing items to free items
            for index in outgoing:
                free_items.append(index)

            free_items.sort(key=lambda index: item_weights[index])

            return True

    return False


def repair(bins, free_items, item_weights, capacity, rng, *, expanded):

    # Convert bins into lists
    new_bins = []

    for bin_items in bins:
        new_bin = list(bin_items)
        new_bins.append(new_bin)

    bins = new_bins

    # Sort free items by weight
    free_items.sort(key=lambda index: item_weights[index])

    # Sort bins by total weight in descending order
    bins.sort(
        key=lambda bin_items: sum(
            item_weights[index] for index in bin_items
        ),
        reverse=True
    )

    # Select exchange modes
    if expanded:
        modes = ((2, 1), (2, 2), (1, 1))
    else:
        modes = ((2, 1), (2, 2))

    # Try to repair each bin
    for bin_items in bins:

        if not free_items:
            break

        load = 0
        for index in bin_items:
            load += item_weights[index]

        for out_count, in_count in modes:

            success = exchange(
                bin_items,
                load,
                free_items,
                item_weights,
                capacity,
                out_count,
                in_count,
                expanded
            )

            if success:
                break

    # Insert remaining items and create the final solution
    bins = insert_items(
        bins,
        free_items,
        item_weights,
        capacity,
        decreasing=expanded,
        rng=rng
    )

    solution = create_packing(bins, item_weights)

    return solution
