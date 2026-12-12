from collections import Counter
from math import floor


def create_controller():

    state = {
        "generations": 0,
        "incomplete_ratios": Counter(),
        "unique_total": 0.0
    }

    return state


def update_controller(
    state,
    incomplete_ratio,
    unique_ratio,
    size,
    elite,
    k_clone
):

    # 1. Update controller history
    state["generations"] += 1
    state["incomplete_ratios"][incomplete_ratio] += 1
    state["unique_total"] += unique_ratio

    # 2. Calculate crossover rate
    cross_total = 0.0

    for ratio, count in state["incomplete_ratios"].items():

        value = ratio ** (1 / k_clone)
        cross_total += count * value

    cross = cross_total / state["generations"]

    # 3. Calculate mutation rate
    mutate = state["unique_total"] / state["generations"]

    if mutate > 0.9:
        mutate = 0.9

    if mutate < 0.1:
        mutate = 0.1

    # 4. Calculate number of crossover pairs
    pairs = floor(size * cross / 2 + 0.5)

    pairs = min(pairs, size // 2, size - elite)

    # 5. Calculate number of chromosomes to mutate
    mutation_count = floor((size - elite) * mutate + 0.5)

    return pairs, mutation_count
if __name__ == "__main__":

    state = create_controller()

    pairs, mutation_count = update_controller(
        state,
        incomplete_ratio=0.6,
        unique_ratio=0.8,
        size=100,
        elite=5,
        k_clone=13.5
    )

    