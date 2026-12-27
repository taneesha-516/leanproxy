"""The trial: 5 tasks on every setup, then a table and the price of the full run.

python benchmarks/trial.py --model <model> --limit <dollars> --setup <setup>...  # SPENDS MONEY
python benchmarks/trial.py                                                       # free: table only

To run one task a second time, use bench.py. The table then shows both results.
"""

import sys
from collections import defaultdict
from statistics import mean
from typing import Any

import bench
from task_list import TASKS

TRIAL = ["bug-not-query", "bug-cache-eviction", "edit-multiply", "edit-between", "hunt-wrong-total"]
FULL_RUNS = len(TASKS) * 3  # for each setup
Row = dict[str, Any]


def total_cost(rows: list[Row]) -> float | None:
    costs = [row.get("cost") for row in rows]
    return None if None in costs else sum(costs)


def full_price(rows: list[Row]) -> float | None:
    """Average cost of the 5 tasks, times all runs. None if a task or a cost is missing."""
    tasks = [[row for row in rows if row["task"] == name] for name in TRIAL]
    if not all(tasks) or total_cost(rows) is None:
        return None
    # A task that ran twice must not count twice.
    return mean(mean(row["cost"] for row in same) for same in tasks) * FULL_RUNS


def money(value: float | None) -> str:
    return "unknown" if value is None else f"${value:.4f}"


def line(name: str, rows: list[Row]) -> str:
    def add(*names: str) -> int:
        return sum(row.get(n, 0) for row in rows for n in names)

    passes = f"{sum(row['passed'] for row in rows)}/{len(rows)}"
    tokens_in = add("input_new", "cache_read", "cache_write_5m", "cache_write_1h")
    seconds = f"{add('seconds'):.0f}s"
    cost = money(total_cost(rows))
    return f"{name:32}{passes:>8}{tokens_in:>12}{add('output'):>10}{cost:>12}{seconds:>8}"


def report(rows: list[Row]) -> str:
    models: dict[str, dict[str, list[Row]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if row["task"] in TRIAL:
            models[row["model"]][row["setup"]].append(row)
    if not models:
        return "No trial runs are saved yet."
    out = []
    for model, setups in models.items():
        head = f"{'passes':>8}{'tokens in':>12}{'out':>10}{'cost':>12}{'time':>8}"
        out += [f"Trial with {model}", f"{'setup':32}{head}"]
        out += [line(setup, runs) for setup, runs in setups.items()]
        again = [
            line(f"{setup}: {name}", [row])
            for setup, runs in setups.items()
            for name in TRIAL
            if len(same := [row for row in runs if row["task"] == name]) > 1
            for row in same
        ]
        out += ["", "The same task again:", *again] if again else []
        prices = {setup: full_price(runs) for setup, runs in setups.items()}
        out += ["", f"Price of the full run ({len(TASKS)} tasks, 3 times):"]
        out += [f"{setup:32}{money(price):>12}" for setup, price in prices.items()]
        known = [price for price in prices.values() if price is not None]
        total = sum(known) if len(known) == len(prices) else None
        out += [f"{'all setups':32}{money(total):>12}", ""]
    return "\n".join([*out, "Do not start the full run before both developers agree in writing."])


def main(args: list[str]) -> int:
    code = bench.main([*args, *TRIAL]) if args else 0
    print(report(bench.load()))
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
