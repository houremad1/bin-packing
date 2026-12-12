from .fitness import create_packing

def insert_items(bins, free_items, item_weights, cap,
                 *, decreasing=False, rng=None):
    loads = []
    for bin_items in bins:
        total_weight = 0
        for item_index in bin_items:
            total_weight += item_weights[item_index]
        loads.append(total_weight)

    if decreasing:
        order = sorted(
            free_items,
            key=lambda index: item_weights[index],
            reverse=True
        )
    else:
        order = []
        for index in free_items:
            if item_weights[index] > cap / 2:
                bins.append([index])
                loads.append(item_weights[index])
            else:
                order.append(index)
        rng.shuffle(order)

    for index in order:
        weight = item_weights[index]

        for bin_index, load in enumerate(loads):
            if load + weight <= cap:
                bins[bin_index].append(index)
                loads[bin_index] += weight
                break
        else:
            bins.append([index])
            loads.append(weight)
    return bins


def initialize_population(item_weights, cap, size, rng):
    population = []

    for _ in range(size):
        bins = []
        free_items = list(range(len(item_weights)))

        bins = insert_items(
            bins,
            free_items,
            item_weights,
            cap,
            rng=rng
        )

        solution = create_packing(bins, item_weights)
        population.append(solution)

    return population