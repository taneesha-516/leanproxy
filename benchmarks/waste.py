"""Which kinds of tool result still use the most tokens. Keeps only counts, never text."""

import re
from typing import Any

LONG = 10_000  # characters
KNOWN = {"Read", "Edit", "Write", "Glob", "Grep"}
_TESTS = re.compile(r"^=+ .*\b(passed|failed|errors?)\b.* =+$|^Ran \d+ tests? in ", re.MULTILINE)


def kind(tool: str, text: str) -> str:
    """One of a few fixed names, so nothing from the text can end up in a saved result."""
    if tool in KNOWN:
        return tool
    if tool != "Bash":
        return "other tool"
    if _TESTS.search(text):
        return "test output"
    if "Traceback (most recent call last)" in text:
        return "error trace"
    return "long output" if len(text) >= LONG else "other command"


def tool_results(body: dict[str, Any]) -> dict[str, tuple[str, int]]:
    """For each tool result in a request: its id, kind and number of characters."""
    names: dict[str, str] = {}
    found = {}
    try:
        for message in body["messages"]:
            blocks = message["content"]
            for block in blocks if isinstance(blocks, list) else []:
                if block["type"] == "tool_use":
                    names[block["id"]] = block["name"]
                elif block["type"] == "tool_result":
                    content = block.get("content") or ""
                    if not isinstance(content, str):
                        content = "\n".join(part.get("text", "") for part in content)
                    used = block["tool_use_id"]
                    found[used] = (kind(names.get(used, ""), content), len(content))
    except (KeyError, TypeError, AttributeError):
        pass  # an unusual request is still sent; it only stays out of the count
    return found
