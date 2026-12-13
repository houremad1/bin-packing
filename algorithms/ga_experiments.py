import random
import statistics
import time

from memetic_experiments import (
    BASE,
    BIN_CAPACITY,
    ITEMS,
    LOWER_BOUND,
    RESULTS,
    RUNS,
    average_curve,
    plot,
    table,
)
from permutation_ga.genetic import genetic_algorithm


# Run the GA with one setting RUNS times and collect the averages.
def run_setting(params: dict) -> dict:
    runs = []
    for seed in range(RUNS):
        random.seed(seed)
        history = []
        fitness_history = []
        start = time.perf_counter()
        _, bins, _ = genetic_algorithm(
            ITEMS, BIN_CAPACITY, history=history, fitness_history=fitness_history, **params
        )
        runs.append(
            {
                "num_bins": len(bins),
                "time": time.perf_counter() - start,
                "history": history,
                "fitness_history": fitness_history,
            }
        )

    return {
        "avg_bins": statistics.mean(r["num_bins"] for r in runs),
        "best_bins": min(r["num_bins"] for r in runs),
        "avg_time": statistics.mean(r["time"] for r in runs),
        "avg_generations": statistics.mean(len(r["history"]) - 1 for r in runs),
        "bins_curve": average_curve([r["history"] for r in runs]),
        "fill_curve": average_curve([r["fitness_history"] for r in runs]),
    }


def experiment(title: str, file_name: str, settings: dict) -> str:
    print("Running:", title)
    results = {label: run_setting({**BASE, **change}) for label, change in settings.items()}
    plot(results, title, file_name)
    return table(results, title)


def main():
    RESULTS.mkdir(exist_ok=True)
    report = [
        "# Genetic Algorithm experiments",
        "",
        f"- Items: {len(ITEMS)} items, sizes 25-50, bin capacity {BIN_CAPACITY}",
        f"- Lower bound: {LOWER_BOUND} bins",
        f"- Every setting was run {RUNS} times, the numbers are averages",
        f"- Default settings: {BASE} (tournament, OX, swap)",
        "",
    ]

    # GA performance across the generations (separate plot).
    report.append(experiment("Genetic Algorithm", "ga_performance.png", {"GA": {}}))

    # Effect of the parent selection approach.
    report.append(
        experiment(
            "GA - Effect of parent selection",
            "ga_selection.png",
            {"Tournament": {"selection": "tournament"}, "Rank": {"selection": "rank"}},
        )
    )

    # Effect of the crossover approach.
    report.append(
        experiment(
            "GA - Effect of crossover",
            "ga_crossover.png",
            {"OX": {"crossover": "ox"}, "PMX": {"crossover": "pmx"}},
        )
    )

    # Effect of the mutation approach.
    report.append(
        experiment(
            "GA - Effect of mutation",
            "ga_mutation.png",
            {"Swap": {"mutation": "swap"}, "Inversion": {"mutation": "inversion"}},
        )
    )

    (RESULTS / "ga_results.md").write_text("\n".join(report), encoding="utf-8")
    print("Saved plots and tables in", RESULTS)


if __name__ == "__main__":
    main()
