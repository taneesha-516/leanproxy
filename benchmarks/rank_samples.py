"""Rank the saved tool outputs in samples/ by size, before and after shrinking.

Tokens are estimated as characters / 4. Each file is one captured output, so this shows
which kinds of output are big, not how often an agent produces them.
"""

from pathlib import Path

from leanproxy.transforms import optimise

SAMPLES = Path(__file__).parent.parent / "samples"


def main() -> None:
    texts = {path.stem: path.read_text(encoding="utf-8") for path in SAMPLES.glob("*.txt")}
    total = sum(map(len, texts.values()))
    print(f"{'sample':15} {'~tokens':>8} {'share':>6} {'after':>8} {'saved':>6}")
    for name, text in sorted(texts.items(), key=lambda item: -len(item[1])):
        after = len(optimise(text))
        share, saved = len(text) / total, 1 - after / max(len(text), 1)
        print(f"{name:15} {len(text) // 4:8} {share:6.1%} {after // 4:8} {saved:6.1%}")


if __name__ == "__main__":
    main()
