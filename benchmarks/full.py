"""The full comparison: 20 tasks, 3 times on every setup, and its report.

python benchmarks/full.py --model <model> --limit <dollars> --setup <setup>...  # SPENDS MONEY
python benchmarks/full.py --methods --model <model> --limit <dollars>           # SPENDS MONEY
python benchmarks/full.py --hiding --model <model> --limit <dollars>            # SPENDS MONEY
python benchmarks/full.py                                                       # free: report only
python benchmarks/full.py --published                    # free: report of the published results
python benchmarks/full.py --publish --since <date>       # free: write the files to publish

--methods runs leanproxy with one shrinking method off at a time, once for each task.
--hiding runs leanproxy with one hiding method on at a time, once for each task.
Start a stopped command again and it only does the runs that are not saved yet.
After a change in leanproxy, add --since <date> so that older runs do not count.
"""

import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import date
from statistics import mean
from typing import Any

import bench
from publish import PUBLISHED, private
from task_list import TASKS
from trial import money

from leanproxy.hiding import HIDERS
from leanproxy.transforms import METHODS

Row = dict[str, Any]
WITHOUT = "leanproxy-no-"
WORTH_IT = 0.02  # keep a method if the tasks cost at least this much more without it
MAX_LOST = 2  # routing may pass at most this many runs fewer, out of 60
# These runs did not get a fair chance, so they are done again. Their cost still counts.
UNFAIR = ("limit", "never finished", "runner error")


def chosen(rows: list[Row], rounds: int) -> list[Row]:
    """The first runs of each task and setup. Later ones are ignored: nobody picks the best."""
    seen: Counter[tuple[str, str, str]] = Counter()
    out = []
    for row in rows:
        key = (row["model"], row["setup"], row["task"])
        if not any(note in UNFAIR for note in row["note"].split(", ")) and seen[key] < rounds:
            seen[key] += 1
            out.append(row)
    return out


def known_cost(rows: list[Row]) -> list[float]:
    return [row["cost"] for row in rows if row["cost"] is not None]


def comparison(setups: dict[str, list[Row]], rounds: int) -> list[str]:
    head = f"{'passes':>10}{'cost':>12}{'per run':>12}{'delay p95':>12}"
    out = [f"{'setup':32}{head}"]
    for setup, rows in setups.items():
        costs = known_cost(rows)
        passes = f"{sum(row['passed'] for row in rows)}/{len(rows)}"
        # The highest p95 of all runs: the p95 of all requests together is never above it.
        delays = [row.get("delay_p95_ms") for row in rows]
        delay = "unknown" if None in delays else f"{max(delays):.0f} ms"
        delay = delay if setup == "leanproxy" else "-"
        total = money(sum(costs) if costs else None)
        each = money(mean(costs) if costs else None)
        out.append(f"{setup:32}{passes:>10}{total:>12}{each:>12}{delay:>12}")
    full = len(TASKS) * rounds
    short = [f"{setup} has {len(rows)}" for setup, rows in setups.items() if len(rows) < full]
    if short:
        out.append(f"NOT COMPLETE, do not compare yet. Of {full} runs: {', '.join(short)}.")
    return out


def where_we_lose(setups: dict[str, list[Row]], rounds: int) -> list[str]:
    """Every task where leanproxy cost more or passed less than another setup."""
    by_task: dict[str, dict[str, list[Row]]] = defaultdict(lambda: defaultdict(list))
    for setup, rows in setups.items():
        for row in rows:
            by_task[setup][row["task"]].append(row)
    others = [setup for setup in setups if setup not in bench.LEANPROXY]
    if "leanproxy" not in setups or not others:
        return []
    losses, unsure = [], []
    for task in TASKS:
        ours = by_task["leanproxy"][task]
        for setup in others:
            theirs = by_task[setup][task]
            if ours and theirs:
                mine, other = (mean(row["passed"] for row in rows) for rows in (ours, theirs))
                if mine < other:
                    counts = [f"{sum(r['passed'] for r in x)}/{len(x)}" for x in (ours, theirs)]
                    losses.append(f"  {task}: passed {counts[0]}, {setup} {counts[1]}")
                a, b = known_cost(ours), known_cost(theirs)
                if a and b and mean(a) > mean(b):
                    prices = f"{money(mean(a))} per run, {setup} {money(mean(b))}"
                    losses.append(f"  {task}: cost {prices}")
            if any(len(known_cost(rows)) < rounds for rows in (ours, theirs)):
                unsure.append(f"  {task} with {setup}")
    out = ["", "Where leanproxy lost:", *(losses or ["  no task in these runs"])]
    if unsure:
        out += ["Not enough runs with a known cost to be sure:", *unsure]
    return out


def all_runs(rows: list[Row], counted: list[Row]) -> list[str]:
    """Nothing is hidden: how many runs there are, and why some are not in the tables."""
    failed = sum(not row["passed"] for row in counted)
    unfair = sum(any(n in UNFAIR for n in row["note"].split(", ")) for row in rows)
    extra = len(rows) - len(counted) - unfair
    total = f"All saved runs: {len(rows)}. In the tables: {len(counted)}, {failed} failed."
    out = ["", total]
    if unfair or extra:
        out.append(f"Left out: {unfair} that the benchmark itself cut short, {extra} extra.")
    codes = sorted({r.get("code", "unknown") for r in counted if r["setup"] in bench.LEANPROXY})
    if codes:
        out.append(f"Version of the leanproxy code: {', '.join(codes)}")
    if len(codes) > 1 or any(code == "unknown" or "-changed" in code for code in codes):
        out.append("NOT FINAL: final runs must all use one saved version of the code.")
    return out


def waste(rows: list[Row]) -> list[str]:
    kinds: Counter[str] = Counter()
    for row in rows:
        kinds.update(row.get("tool_chars", {}))
    top = [f"  {name}: about {chars // 4} tokens" for name, chars in kinds.most_common(2)]
    return ["", "Biggest waste left in tool results with leanproxy:", *top] if top else []


def methods(setups: dict[str, list[Row]]) -> list[str]:
    """What each method is worth, from the runs with only that method off (or on, if it hides)."""
    by_task: dict[str, dict[str, list[Row]]] = defaultdict(lambda: defaultdict(list))
    for setup, rows in setups.items():
        for row in rows:
            by_task[setup][row["task"]].append(row)
    # method -> the setup with it on, the setup with it off
    pairs: dict[str, tuple[str, str]] = {}
    if any(WITHOUT + name in setups for name in METHODS):
        pairs |= {name: ("leanproxy", WITHOUT + name) for name in METHODS}
    if any(bench.WITH + name in setups for name in HIDERS):
        pairs |= {name: (bench.WITH + name, "leanproxy") for name in HIDERS}
    if not pairs:
        return []
    out = ["", f"{'method':12}{'tasks':>7}{'cost without it':>18}{'advice':>9}  breaks"]
    for name, (with_it, without_it) in pairs.items():
        on, off = by_task[with_it], by_task[without_it]
        both = [task for task in TASKS if on[task] and off[task]]
        breaks = [
            task
            for task in both
            if any(row["passed"] for row in off[task])
            and not any(row["passed"] for row in on[task])
        ]
        priced = [task for task in both if known_cost(on[task]) and known_cost(off[task])]
        cost_on = sum(mean(known_cost(on[task])) for task in priced)
        cost_off = sum(mean(known_cost(off[task])) for task in priced)
        more = cost_off / cost_on - 1 if cost_on else None
        advice = "unknown"
        if more is not None and len(priced) == len(TASKS):
            advice = "keep" if more >= WORTH_IT and not breaks else "off"
        shown = "unknown" if more is None else f"{more:+.1%}"
        tasks = ", ".join(breaks) or "-"
        out.append(f"{name:12}{len(priced):>7}{shown:>18}{advice:>9}  {tasks}")
    return [*out, "Advice only. Run a broken task 3 times first: one run can fail by luck."]


def routing(setups: dict[str, list[Row]]) -> list[str]:
    """Is routing worth it? The numbers themselves are in the comparison."""
    plain, routed = setups.get("leanproxy", []), setups.get(bench.ROUTING, [])
    if not routed:
        return []
    names = " and ".join(sorted({row["cheap_model"] for row in routed}))
    steps = sum(row.get("cheap_requests", 0) for row in routed)
    out = ["", f"Routing sent {steps} steps to {names}."]
    if not steps:
        return [*out, "So these runs say nothing about routing."]
    full = len(TASKS) * 3
    if any(len(known_cost(rows)) < full for rows in (plain, routed)):
        return [*out, f"No advice yet: it needs {full} runs with a known cost, with and without."]
    dearer = sum(known_cost(routed)) > sum(known_cost(plain))
    lost = sum(row["passed"] for row in plain) - sum(row["passed"] for row in routed)
    advice = "describe it as an experiment" if dearer or lost > MAX_LOST else "it is worth using"
    return [*out, f"Advice: {advice}. It stays off by default either way."]


def report(rows: list[Row], rounds: int = 3) -> str:
    models: dict[str, dict[str, list[Row]]] = defaultdict(lambda: defaultdict(list))
    counted = chosen(rows, rounds)
    for row in counted:
        models[row["model"]][row["setup"]].append(row)
    out = []
    for model, setups in models.items():
        compared = {k: v for k, v in setups.items() if not k.startswith((WITHOUT, bench.WITH))}
        out += [f"Comparison with {model}", *comparison(compared, rounds)]
        out += where_we_lose(compared, rounds)
        out += all_runs(
            [row for row in rows if row["model"] == model],
            [row for row in counted if row["model"] == model],
        )
        out += [*waste(setups.get("leanproxy", [])), *methods(setups), *routing(setups), ""]
    unknown = [f"  {r['id']} {r['setup']} {r['task']}" for r in rows if r["cost"] is None]
    if unknown:
        out += ["Cost unknown, so not in the costs above:", *unknown]
    return "\n".join(out).strip() or "No runs are saved yet."


def publish(rows: list[Row], rounds: int) -> int:
    """Write the results and their report, unless something in them looks private."""
    lines = "".join(json.dumps(row) + "\n" for row in rows)
    if problems := private(lines):
        print("Not published. These lines need a look first:", *problems, sep="\n")
        return 1
    if not rows:
        print("No runs are saved yet.")
        return 1
    PUBLISHED.write_text(lines, encoding="utf-8", newline="\n")
    text = report(rows, rounds) + "\n"
    PUBLISHED.with_suffix(".txt").write_text(text, encoding="utf-8", newline="\n")
    print(text + f"\nWritten: {PUBLISHED} and {PUBLISHED.with_suffix('.txt')}")
    return 0


def main(args: list[str]) -> int:
    formatter = argparse.RawDescriptionHelpFormatter
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=formatter, allow_abbrev=False
    )
    parser.add_argument("--rounds", type=int, choices=(1, 2, 3), help="runs per task: normally 3")
    parser.add_argument("--methods", action="store_true", help="one method off at a time")
    parser.add_argument("--hiding", action="store_true", help="one hiding method on at a time")
    parser.add_argument("--since", type=date.fromisoformat, help="ignore runs before this date")
    free = parser.add_mutually_exclusive_group()
    free.add_argument("--published", action="store_true", help="report the published results")
    free.add_argument("--publish", action="store_true", help="write the files to publish")
    own, rest = parser.parse_known_args(args)
    if (own.published or own.publish) and (rest or own.methods or own.hiding):
        parser.error("--published and --publish only read saved runs: leave out the rest")
    if own.published:
        if not PUBLISHED.exists():
            parser.error("no results are published yet")
        lines = PUBLISHED.read_text(encoding="utf-8").splitlines()
        print(report([json.loads(line) for line in lines], own.rounds or 3))
        return 0

    def saved() -> list[Row]:
        since = own.since.isoformat() if own.since else ""
        return [row for row in bench.load() if row["date"] >= since]

    def done(model: str) -> Counter[tuple[str, str]]:
        rows = [row for row in saved() if row["model"] == model]
        return Counter((row["task"], row["setup"]) for row in chosen(rows, rounds))

    if own.publish:
        return publish(saved(), own.rounds or 3)
    rounds = own.rounds or (1 if (own.methods or own.hiding) and rest else 3)
    code = 0
    if rest:
        if own.methods:
            rest += [x for name in METHODS for x in ("--setup", WITHOUT + name)]
        if own.hiding:
            rest += [x for name in HIDERS for x in ("--setup", bench.WITH + name)]
        code = bench.main([*rest, *list(TASKS) * rounds], done)
    print(report(saved(), own.rounds or 3))
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
