import ast
import json
import math
import sys
import time
from pathlib import Path

ALGORITHMS = Path(__file__).parent / "algorithms"
sys.path.insert(0, str(ALGORITHMS))

from permutation_ga.genetic import genetic_algorithm
from memetic import memetic_algorithm
from grouping_ga.algorithm import grouping_algorithm


def load_functions(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    tree.body = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.Import, ast.ImportFrom))]
    namespace = {}
    exec(compile(tree, str(path), "exec"), namespace)
    return namespace


backtracking = load_functions(ALGORITHMS / "backtracking.py")


def run_backtracking(items, capacity):
    if any(size <= 0 or size > capacity for size in items):
        raise ValueError("Item exceeds bin capacity")
    backtracking["best"] = None
    backtracking["backtracking"](list(items), capacity, [])
    free = {}
    for index, size in enumerate(items):
        free.setdefault(size, []).append(index)
    return [[free[size].pop() for size in bin_sizes] for bin_sizes in backtracking["best"]]


SOLVERS = {
    "backtracking": lambda items, cap, params, history: run_backtracking(items, cap),
    "genetic": lambda items, cap, params, history: genetic_algorithm(items, cap, history=history, **params)[1],
    "memetic": lambda items, cap, params, history: memetic_algorithm(items, cap, history=history, **params)[1],
    "grouping": lambda items, cap, params, history: grouping_algorithm(
        items, cap, params["population_size"], params["max_generations"], history=history
    )[1],
}


def solve(name, items, capacity, params):
    start = time.perf_counter()
    history = []
    try:
        bins = SOLVERS[name](items, capacity, params, history)
    except Exception as error:
        return {"name": name, "error": str(error)}
    loads = [sum(items[i] for i in b) for b in bins]
    return {
        "name": name,
        "bins": bins,
        "loads": loads,
        "num_bins": len(bins),
        "lower_bound": math.ceil(sum(items) / capacity),
        "utilization": sum(loads) / (len(bins) * capacity),
        "time": time.perf_counter() - start,
        "history": history,
    }


def run(request):
    body = json.loads(request)
    results = [solve(name, body["items"], body["capacity"], body["params"]) for name in body["algorithms"]]
    return json.dumps(results)


if __name__ == "__main__":
    print(run(json.dumps({"items": [4, 3, 5, 4, 1, 2, 4], "capacity": 8, "params": {}, "algorithms": list(SOLVERS)})))
