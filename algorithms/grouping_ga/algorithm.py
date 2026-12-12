from random import Random

from .controller import create_controller, update_controller
from .crossover import crossover
from .fitness import result_key
from .initialization import initialize_population
from .lower_bound import l2_bound
from .mutation import mutate
from .replacement import replacement_slots
from .schedule import calculate_rates, create_schedule
from .selection import parent_pairs


def grouping_algorithm(
    items: list[int],
    bin_capacity: int,
    population_size: int = 100,
    max_generations: int = 200,
    elite_size: int = 2,
    patience: int = 50,
    history: list[int] | None = None,
    seed: int | None = None,
):
    if not items:
        raise ValueError("Items cannot be empty")
    if type(bin_capacity) is not int or bin_capacity <= 0:
        raise ValueError("Bin capacity must be a positive integer")
    if any(type(weight) is not int or weight <= 0 for weight in items):
        raise ValueError("Item weights must be positive integers")
    if max(items) > bin_capacity:
        raise ValueError("Item exceeds bin capacity")
    if type(population_size) is not int or population_size < 2:
        raise ValueError("Population size must be at least 2")
    if type(elite_size) is not int or not 0 <= elite_size < population_size:
        raise ValueError("Elite size must be between zero and population size minus one")
    if type(max_generations) is not int or max_generations < 1:
        raise ValueError("Maximum generations must be a positive integer")
    if type(patience) is not int or patience < 1:
        raise ValueError("Patience must be a positive integer")

    rng = Random(seed)
    bound = l2_bound(items, bin_capacity)
    schedule = create_schedule()
    state = create_controller()
    population = initialize_population(items, bin_capacity, population_size, rng)
    best = min(population, key=result_key)
    no_improvement = 0
    if history is not None:
        history.append(len(best["bins"]))

    for generation in range(max_generations):
        if len(best["bins"]) == bound or no_improvement >= patience:
            break

        # Rank indices so parent selection and replacement refer to the same slots.
        ranked = sorted(range(population_size), key=lambda i: result_key(population[i]))
        protected = set(ranked[:elite_size])
        allowed = ranked[elite_size:]

        # Measure diversity by quality, as in replacement_slots.
        total_bins = sum(len(p["bins"]) for p in population)
        incomplete = sum(load < bin_capacity for p in population for load in p["loads"])
        unique = len({p["quality"] for p in population})
        k_clone, k_normal = calculate_rates(generation, max_generations, schedule)
        pair_count, mutation_count = update_controller(
            state, incomplete / total_bins, unique / population_size,
            population_size, elite_size, k_clone,
        )

        # Build every child before overwriting any of its potential parents.
        pairs = parent_pairs(ranked, pair_count, protected, rng)
        children = [
            crossover(population[i], population[j], items, bin_capacity, rng)
            for i, j in pairs
        ]
        slots = replacement_slots(population, allowed)
        for index, child in zip(slots, children):
            population[index] = child

        # Save improvements even if mutation later changes a successful child.
        previous_best = best
        best = min([best, *children], key=result_key)
        if len(best["bins"]) > bound:
            # Keep the highest-ranked representative of each score as the original.
            seen = {population[i]["quality"] for i in protected}
            clones = []
            originals = []
            for index in sorted(allowed, key=lambda i: result_key(population[i])):
                score = population[index]["quality"]
                if score in seen:
                    clones.append((index, k_clone))
                else:
                    originals.append((index, k_normal))
                    seen.add(score)

            rng.shuffle(clones)
            rng.shuffle(originals)
            for index, k in (clones + originals)[:mutation_count]:
                population[index] = mutate(population[index], items, bin_capacity, k, rng)
                best = min(best, population[index], key=result_key)
                if len(best["bins"]) == bound:
                    break

        if result_key(best) < result_key(previous_best):
            no_improvement = 0
        else:
            no_improvement += 1
        if history is not None:
            history.append(len(best["bins"]))

    bins = [list(group) for group in best["bins"]]
    return best, bins, result_key(best)
