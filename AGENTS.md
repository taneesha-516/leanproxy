<!-- bmad:context -->
<!-- Verified 2026-12-19 against 0706dbc. Managed by bmad-project-context; edits inside this block are replaced on refresh. Keep anything you want preserved outside the markers. -->

## leanproxy

Local proxy that shrinks tool results in Anthropic and OpenAI API requests without breaking the provider's prompt cache. Python 3.11+, FastAPI, httpx; ruff, strict mypy, pytest. Plan and weekly goals: `docs/build-guide.pdf`.

## Policy

- Transforms are pure `str -> str`: no clock, randomness or state. Never change how an earlier message is sent; `tests/test_cache_safety.py` must pass.
- Never rewrite file-read results (`LEAN_SKIP_TOOLS`), user text, system prompts, tool definitions or AI replies.
- Never log message text or API keys.
- On unexpected data, forward the request unchanged instead of raising.
- Never push to `main`. Use a branch `story/<epic.story>-<name>`; a PR needs partner review and green CI.
- The proxy has no auth: bind 127.0.0.1 only, except inside Docker.

## Where things are

- Gateway (Dev A): `app.py`, `adapters.py`, planned `usage.py`, `cli.py`. Shrinker (Dev B): `transforms.py`, planned `store.py`, benchmark in `benchmarks/run.py`. Edit the other dev's files only through their PR review.
- Handover contract: adapters call `rewrite_anthropic/openai(body, transform, skip_tools) -> Savings`. Change its signature only with both devs.

## Running and verifying

- Before a PR run the full chain from README "Develop", not `pytest` alone; CI also runs ruff, mypy and `benchmarks/run.py`.
- Every story adds tests. Keep a build session near 500 changed lines; split bigger work.

## Known pitfalls

- A shell `cat file` result is shrunk, so a later exact-match edit can fail with "old text not found". Add that shell tool to `LEAN_SKIP_TOOLS` instead of narrowing the transform.
<!-- /bmad:context -->
