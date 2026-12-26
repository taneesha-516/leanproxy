"""Savings gate: fail CI if the transforms save less than the floor on fixed samples.

Measures characters in generated tool outputs. It guards against regressions only; it is
not evidence of real-world savings. M2 adds a live benchmark that measures cost.
"""

import json
import sys

from leanproxy.transforms import optimise

SAMPLES = {
    "pretty_json": json.dumps(
        [{"id": i, "status": "ok", "owner": f"user{i}"} for i in range(50)], indent=4
    ),
    "retry_log": "\n".join(["starting"] + ["ECONNREFUSED, retrying in 1s"] * 80 + ["up"]),
    "progress_bar": "".join(f"\rdownloading {i}%" for i in range(101)) + "\ndone\n",
    "search_results": "\n".join(
        f"src/shop/orders_{i // 10}.py:{i * 7}:    total = price * {i}" for i in range(60)
    ),
    "ordinary_code": "def add(a, b):\n    return a + b\n" * 3,
}
FLOOR = 0.30


def main() -> int:
    before = after = 0
    for name, text in SAMPLES.items():
        result = optimise(text)
        before += len(text)
        after += len(result)
        print(f"{name:15} {len(text):6} -> {len(result):6}  {1 - len(result) / len(text):6.1%}")
    saved = 1 - after / before
    print(f"total saved: {saved:.1%} (floor {FLOOR:.0%})")
    return 0 if saved >= FLOOR else 1


if __name__ == "__main__":
    sys.exit(main())
