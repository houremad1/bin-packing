import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "algorithms"))

from genetic import genetic_algorithm
from memetic import memetic_algorithm

try:
    from backtracking import backtracking
except ImportError:
    def backtracking(items, bin_capacity):
        raise NotImplementedError("algorithms/backtracking.py is not added yet")


SOLVERS = {
    "backtracking": lambda items, cap, params: backtracking(items, cap),
    "genetic": lambda items, cap, params: genetic_algorithm(items, cap, **params)[1],
    "memetic": lambda items, cap, params: memetic_algorithm(items, cap, **params)[1],
}


def solve(name, items, capacity, params):
    start = time.perf_counter()
    try:
        bins = SOLVERS[name](items, capacity, params)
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
    }


def run(request):
    body = json.loads(request)
    results = [solve(name, body["items"], body["capacity"], body["params"]) for name in body["algorithms"]]
    return json.dumps(results)


if __name__ == "__main__":
    print(run(json.dumps({"items": [4, 3, 5, 4, 1, 2, 4], "capacity": 8, "params": {}, "algorithms": list(SOLVERS)})))
