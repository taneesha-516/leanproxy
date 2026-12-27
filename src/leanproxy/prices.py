"""What one request costs, from the provider's own token counts."""

import re
from typing import NamedTuple


class Price(NamedTuple):
    """US dollars per million tokens. Cache writes are a fixed multiple of `input`."""

    input: float
    cache_read: float
    output: float


# Read on 2026-12-26 from https://platform.claude.com/docs/en/about-claude/pricing
PRICES = {
    "claude-fable-5-2": Price(8, 0.20, 40),
    "claude-fable-5-1": Price(10, 0.25, 50),
    "claude-fable-5": Price(10, 1, 50),
    "claude-opus-5-6": Price(4, 0.20, 20),
    "claude-opus-5-5": Price(4, 0.20, 20),
    "claude-opus-5": Price(5, 0.50, 25),
    "claude-sonnet-5-6": Price(2, 0.10, 10),
    "claude-sonnet-5-5": Price(2, 0.10, 10),
    "claude-sonnet-5": Price(2, 0.20, 10),
    "claude-sonnet-4-6": Price(3, 0.30, 15),
    "claude-haiku-5-5": Price(0.10, 0.01, 0.50),
    "claude-haiku-4-5": Price(1, 0.10, 5),
}
# These models cost more for the whole request once its prompt is over LONG_PROMPT tokens.
LONG_PROMPT = 100_000
LONG_PRICES = {"claude-haiku-5-5": Price(0.50, 0.05, 2.50)}


def cost(
    model: str,
    input_new: int,
    cache_read: int,
    cache_write_5m: int,
    cache_write_1h: int,
    output: int,
) -> float | None:
    """US dollars for one request, or None if we do not know the model's price."""
    name = re.sub(r"-\d{8}$", "", model)  # claude-haiku-4-5-20251001
    price = PRICES.get(name)
    if input_new + cache_read + cache_write_5m + cache_write_1h > LONG_PROMPT:
        price = LONG_PRICES.get(name, price)
    if price is None:
        return None
    written = 1.25 * cache_write_5m + 2 * cache_write_1h
    dollars = price.input * (input_new + written) + price.cache_read * cache_read
    return (dollars + price.output * output) / 1_000_000
