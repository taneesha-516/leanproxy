"""Measure the sample shown on the website, one shrinking method at a time.

Run from the repository root: `python site/measure.py`. Copy the numbers into `src/main.js`.
The sample is made up to show every method. It says nothing about savings on real work.
"""

import json

from leanproxy.transforms import METHODS, new_optimiser

API = json.dumps(
    [{"id": i, "status": "open", "owner": f"user{i}", "tries": i % 3} for i in range(14)], indent=4
)
INSTALL = (
    "Collecting packages\n"
    + "".join(f"\rdownloading {i}%" for i in range(0, 101, 2))
    + "\ndone\n"
    + "ECONNREFUSED, retrying in 1s\n" * 40
    + "connected"
)
SEARCH = "\n".join(
    f"src/billing/invoices/render_invoice.py:{n}:    total = add_tax(line, rate={n})"
    for n in range(10, 34)
)
CODE = "def add_tax(line, rate):\n    return line.price * (1 + rate)\n"
RESULTS = [API, INSTALL, SEARCH, CODE, API]  # the agent asks the API twice
ORDER = ("json", "noise", "repeats", "paths", "duplicate")


def size(enabled: tuple[str, ...]) -> int:
    transform = new_optimiser({}, disabled=[m for m in METHODS if m not in enabled])
    return sum(len(transform(text)) for text in RESULTS)


if __name__ == "__main__":
    print("raw", size(()))
    for i, name in enumerate(ORDER, 1):
        print(name, size(ORDER[:i]))
