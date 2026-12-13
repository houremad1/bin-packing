import math
import random
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from memetic import run_with_metrics


RESULTS = Path(__file__).parent / "results"
RUNS = 5

# Same test problem for every experiment (fixed seed so results can be repeated).
random.seed(3)
ITEMS = [random.randint(25, 50) for _ in range(60)]
BIN_CAPACITY = 100
LOWER_BOUND = math.ceil(sum(ITEMS) / BIN_CAPACITY)

# Default settings. Each experiment changes only one of them.
BASE = {
    "population_size": 30,
    "max_generations": 100,
    "tournament_size": 3,
    "crossover_rate": 0.8,
    "mutation_rate": 0.1,
    "elite_size": 2,
    "patience": 50,
}


# Run one setting RUNS times and collect the averages.
def run_setting(params: dict) -> dict:
    runs = []
    for seed in range(RUNS):
        random.seed(seed)
        runs.append(run_with_metrics(ITEMS, BIN_CAPACITY, **params))

    return {
        "avg_bins": statistics.mean(r["num_bins"] for r in runs),
        "best_bins": min(r["num_bins"] for r in runs),
        "avg_time": statistics.mean(r["time_seconds"] for r in runs),
        "avg_generations": statistics.mean(r["generations"] for r in runs),
        "bins_curve": average_curve([r["history"] for r in runs]),
        "fill_curve": average_curve([r["fitness_history"] for r in runs]),
    }


# Runs stop at different generations, so shorter runs are extended
# with their last value before taking the average per generation.
def average_curve(curves: list) -> list:
    length = max(len(c) for c in curves)
    padded = [c + [c[-1]] * (length - len(c)) for c in curves]
    return [statistics.mean(values) for values in zip(*padded)]


# Two plots per figure: best number of bins and best fill score per generation.
def plot(results: dict, title: str, file_name: str):
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    for label, r in results.items():
        top.plot(r["bins_curve"], label=label)
        bottom.plot(r["fill_curve"], label=label)

    top.axhline(LOWER_BOUND, color="gray", linestyle="--", label="Lower bound")
    top.set_ylabel("Best number of bins")
    top.legend()
    top.set_title(title)
    bottom.set_ylabel("Best fill score (sum of fill²)")
    bottom.set_xlabel("Generation")
    fig.tight_layout()
    fig.savefig(RESULTS / file_name, dpi=120)
    plt.close(fig)


def table(results: dict, title: str) -> str:
    lines = [
        f"## {title}",
        "",
        "| Setting | Avg bins | Best bins | Avg time (s) | Avg generations |",
        "|---|---|---|---|---|",
    ]
    for label, r in results.items():
        lines.append(
            f"| {label} | {r['avg_bins']:.2f} | {r['best_bins']} | "
            f"{r['avg_time']:.2f} | {r['avg_generations']:.1f} |"
        )
    return "\n".join(lines) + "\n"


def experiment(title: str, file_name: str, settings: dict) -> tuple[str, dict]:
    print("Running:", title)
    results = {label: run_setting({**BASE, **change}) for label, change in settings.items()}
    plot(results, title, file_name)
    return table(results, title), results


def main():
    RESULTS.mkdir(exist_ok=True)
    report = [
        "# Memetic Algorithm experiments",
        "",
        f"- Items: {len(ITEMS)} items, sizes 25-50, bin capacity {BIN_CAPACITY}",
        f"- Lower bound: {LOWER_BOUND} bins",
        f"- Every setting was run {RUNS} times, the numbers are averages",
        f"- Default settings: {BASE}",
        "",
    ]

    # Effect of local search (MA vs the same loop without local search = GA).
    text, results = experiment(
        "Effect of local search",
        "local_search.png",
        {"With local search (MA)": {}, "Without local search (GA)": {"use_local_search": False}},
    )
    report.append(text)

    # Separate plot of the MA performance across the generations.
    # (the GA plot is made by ga_experiments.py)
    plot({"MA": results["With local search (MA)"]}, "Memetic Algorithm", "ma_performance.png")

    # Effect of population size.
    report.append(
        experiment(
            "Effect of population size",
            "population_size.png",
            {f"Population {size}": {"population_size": size} for size in (10, 30, 60, 100)},
        )[0]
    )

    # Effect of elitism.
    report.append(
        experiment(
            "Effect of elitism",
            "elitism.png",
            {f"Elite size {size}": {"elite_size": size} for size in (0, 2, 6)},
        )[0]
    )

    # Effect of the survivor selection approach.
    report.append(
        experiment(
            "Effect of survivor selection",
            "survivor_selection.png",
            {
                "Generational + elitism": {"survivor_selection": "generational"},
                "Mu + Lambda": {"survivor_selection": "mu_plus_lambda"},
            },
        )[0]
    )

    # Effect of the parent selection approach.
    report.append(
        experiment(
            "MA - Effect of parent selection",
            "ma_selection.png",
            {"Tournament": {"selection": "tournament"}, "Rank": {"selection": "rank"}},
        )[0]
    )

    # Effect of the crossover approach.
    report.append(
        experiment(
            "MA - Effect of crossover",
            "ma_crossover.png",
            {"OX": {"crossover": "ox"}, "PMX": {"crossover": "pmx"}},
        )[0]
    )

    # Effect of the mutation approach.
    report.append(
        experiment(
            "MA - Effect of mutation",
            "ma_mutation.png",
            {"Swap": {"mutation": "swap"}, "Inversion": {"mutation": "inversion"}},
        )[0]
    )

    (RESULTS / "results.md").write_text("\n".join(report), encoding="utf-8")
    print("Saved plots and tables in", RESULTS)


if __name__ == "__main__":
    main()
