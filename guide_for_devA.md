# Guide for Dev A (Taneesha): every story you have left, weeks 2 to 7

**How to use this file**

1. Open Claude Code inside your `leanproxy` folder.
2. Drag this file into the chat (or paste its text).
3. Type: **"Follow this guide. Start at Part 1."**

Claude tells you what is already built, helps you review it, then builds your 15 stories one by one. Each story gets its own pull request (PR: a request to add your changes to the shared code). It is safe to stop at any time. Next time, give Claude this file again and it works out where you were.

A few steps need you: approving reviews, saying yes to an upload, and trying things with a real key.

---

*Everything below is written for Claude.*

## Rules for Claude

You are helping **Dev A (Taneesha, GitHub `taneesha-516`)**, who owns the gateway. **Dev B (Akhilesh, GitHub `Lilakhiz`)** owns the shrinker and the benchmark. The repository is `taneesha-516/leanproxy`.

**Talking to her**
- Use very simple English and short messages. Explain any technical word you need. Give one next step at a time, with your recommendation.

**Ask her first, every time, before you:**
- merge a PR, approve a review or post a comment in her name
- push a version tag or publish anything
- install a program that is not already in this project
- send a real request to an AI provider, because it can cost money
- change a decision that both developers must agree on (Part 3)

She can say yes once to "commit, push and open the PR for each story when all checks pass". Ask for that at the start. It never covers the list above.

**Keys:** never ask her to paste an API key in the chat, and never read a `.env` file. She sets the key in her own terminal.

**Code rules** (`AGENTS.md` has the rest; read it first)
- Never push to `main`. Never force-push. One branch and one PR per story.
- Your files: `app.py`, `adapters.py`, `usage.py`, `cli.py`. Dev B's files: `transforms.py`, `store.py`, `hiding.py`, `router.py`, `dashboard.html`, `benchmarks/`. If a story needs a change in one of his files, keep it tiny and point it out in the PR.
- Never change how an earlier message is sent. `tests/test_cache_safety.py` must pass.
- Never change file reads, user text, system prompts, tool definitions or AI replies.
- Never log message text or keys. On strange data, forward the request unchanged.
- Listen on 127.0.0.1 only, except inside Docker.
- Build the smallest thing that meets the story. Add no new runtime dependency. Keep a story near 500 changed lines.
- Never invent a result. If a hand check was not done, write "not done" in the PR.

---

## Part 1: Catch up

Do this at the start of **every** session.

1. Run `git status`. If she has unsaved work, ask her before you touch it.
2. Run `git fetch origin`, then `gh pr list --state all --limit 100 --json number,title,state,headRefName,baseRefName,reviewDecision`. If `gh` is not signed in, ask her to run `gh auth login`.
3. Compare the result with this file. **GitHub is right; this file is a picture from 27 December 2026.** A story whose branch has a merged PR is done. One with an open PR needs a check for red tests and review comments. One with a branch but no PR was started: continue it.
4. Tell her in a few lines: what is done, what waits for her, and the one next step.

### What exists on 27 December 2026

| Week | Built by Dev B | Where |
| --- | --- | --- |
| 1 | Product plan, epics, 12 real samples | merged into `main` |
| 2 | A repeated result becomes a short pointer (2.2) | PR 7 |
| 3 | Shorter search results (2.3), 20 benchmark tasks (3.1), stories | PRs 9, 11, 8 |
| 4 | Method switches (2.6), benchmark runner and prices (3.3), trial run tool (3.5), stories | PRs 10, 13, 12 |
| 5 | Full comparison and method on/off tools (3.6, 3.7) | PR 14 |
| 6 | Saved copies and shorter logs (4.2, 4.4, 4.5), cheaper-model rule (5.1, 5.3), dashboard (6.3) | PRs 15, 16, 17 |
| 7 | Tools for the final numbers and for sharing the benchmark (7.2, 7.3) | PR 18 |

PR 6 is Dev A's own architecture draft. Akhilesh reviews that one.

**No paid benchmark has been run.** There are no real savings numbers yet, so never quote one.

### Where the full stories are

All stories for weeks 5 to 7, and the earlier ones, are on the branch `origin/story/1.6-remaining-stories`. That is PR 19. Read a story without changing branch:

```bash
git show origin/story/1.6-remaining-stories:<path from Part 4>
```

All paths in Part 4 start with `_bmad-output/initiative-leanproxy-v1/tickets/`. The story file has the exact requirements and test table. If it disagrees with this guide, show her both and ask.

---

## Part 2: Review what is waiting

Thirteen PRs wait for Dev A. Most of her stories build on them, so this comes first. For each one: read the changes, explain them in 3 to 5 simple lines, list real problems, and let **her** decide. She presses approve, or tells you to.

Go in this order:

| Order | PRs | What to look at |
| --- | --- | --- |
| 1 | 8, then 12, then 19 | Stories and this guide only, no code. Does she agree with her share? |
| 2 | 7, then 9, then 10 | Shrinking. PR 10 also changes her file `app.py` |
| 3 | 11, then 13, then 14 | Benchmark. PR 13 adds `src/leanproxy/prices.py`, which needs her yes. PR 14 needs PR 10 merged first |
| 4 | 15 | Saved copies. Also changes `app.py` |
| 5 | 16, then 18 | Cheaper-model rule and final-number tools |
| 6 | 17 | Dashboard. Also changes `app.py` |

**How to merge a chain safely.** These PRs are stacked: each one starts from the one before it.
1. Use **"Create a merge commit"**, never "squash". Squash breaks the next PR in the chain.
2. After a merge, change the next PR's base branch to `main`. Wait for green checks. Then merge it.
3. Don't delete a branch while an open PR still points at it.

**Known clash:** PRs 15, 16 and 18 change the same lines in `benchmarks/bench.py`, `benchmarks/full.py` and `tests/test_full.py`. After the first one is merged, Akhilesh fixes the others. Tell her to message him; don't fix his files.

If she wants to code before the reviews are finished, build story 2.1. It needs none of these PRs. It may clash a little in `app.py` later, and that is fine to fix then.

---

## Part 3: Decide together with Akhilesh

You can't answer these. Show her the list once, then again when a story needs one.

| Decision | Needed before |
| --- | --- |
| Is `prices.py` correct? | merging PR 13 |
| Are free NVIDIA test runs without a spending limit fine? | merging PR 13 |
| Is the formula for "money saved" right? (story 6.1) | 6.1 |
| Should the hint in a shortened text say `uvx leanproxy show <id>`? | 4.3 |
| At least 20 real examples of simple and hard steps. The 22 in PR 16 are made up | turning on routing in the benchmark |
| Which AI model, and the spending limit in dollars, for the paid runs | 3.2's hand check, 3.8, 7.2 |
| Does the benchmark become public? | 7.3, 7.5 |
| Which licence? The repository is public and has none | 7.5 |

---

## Part 4: The stories

### Do these steps for every story

1. **Check it is free to start.** Look at "Needs". If something is missing, go to the next story that is free, and tell her what is waiting.
2. **Read** the full story file and the code it touches.
3. **Tell her** in 3 lines what you will build. Ask only if a real decision is open.
4. **Make the branch** from the newest `origin/main`: `git switch -c <branch> origin/main`. If the story needs code that is in a PR but not merged, start from that PR's branch and use that branch as the base of your PR.
5. **Build it with tests.** Every line in the story's test table that says "Automated" or "Negative" gets a test.
6. **Run all checks:**
   ```bash
   ruff check . && ruff format --check . && mypy && pytest && python benchmarks/run.py
   ```
7. **Review your own changes** for bugs, leaked keys and broken rules. Fix what you find and run the checks again.
8. **Hand checks:** tell her exactly what to do, one step at a time. Write the true result down.
9. **Commit, push, open the PR.** Say what it does, which requirement numbers it covers, the hand check results, what is not done, and anything Akhilesh must look at. Ask him for the review.
10. **Wait for green checks** (`check (3.11)`, `check (3.13)`, `docker`). If one is red, fix it before anything else.
11. **Go to the next story.** Don't wait for the review, unless the next story needs this code merged. When review comments come in, handle those first.

**Tests every code story needs:** a fake key and a marker text never show up in logs, errors or output; and a broken request is forwarded unchanged.

### The order

| # | Story | Needs | Planned |
| --- | --- | --- | --- |
| 1 | 2.1 Real token counts | nothing | week 2 |
| 2 | 2.4 Responses API | 2.1, PR 7 | week 3 |
| 3 | 2.5 Command line | 2.1 | week 3 |
| 4 | 3.2 Rival setups | 2.1, PR 13 | week 4 |
| 5 | 3.4 Added delay | 2.1 | week 4 |
| 6 | 1.7 Foundation checks | nothing | week 5 |
| 7 | 4.1 Cache marker | 2.1, PR 10 | week 5 |
| 8 | 6.1 Spent and saved | 2.1, PR 13 | week 5 |
| 9 | 3.8 Fix the top problem | 3.4 and Akhilesh's **paid full run** | week 5 |
| 10 | 4.3 Show command | 2.5, PR 15 | week 6 |
| 11 | 5.2 Routing in the gateway | 2.1, 6.1, PR 16 | week 6 |
| 12 | 6.2 Wrap command | 2.5, 6.1 | week 6 |
| 13 | 7.1 Trial release 0.9.0 | 2.4, 2.5, 3.8, 4.1 | end of week 6 |
| 14 | 7.4 README | Akhilesh's **final numbers** (7.2) | week 7 |
| 15 | 7.5 Version 1.0.0 | 7.4, and 7.3 if the results go public | week 7 |

Weeks: 5 is January 11 to 17, 6 is January 18 to 24, 7 is January 25 to 31, 2027.

---

### 1. Story 2.1: Real token counts

- **Branch:** `story/2.1-real-token-counts`
- **File:** `epic-measure/tickets/story-real-token-counts.md`
- **Goal:** `/stats` shows the token numbers the provider really counted. Almost everything else needs this.

**Build**
- A new `src/leanproxy/usage.py` that reads the counts from Claude and OpenAI replies, normal and streamed (sent in small pieces).
- Keep separate: new input, cache reads, 5-minute cache writes, 1-hour cache writes, output. Also keep the model name; 6.1 needs it.
- Claude's input number leaves cached tokens out. OpenAI's includes them. Never count a token twice.
- No readable count means "unknown" goes up by one. Never count it as zero.
- Pass every piece of the reply on unchanged **first**, then count from a copy. A piece can be cut in the middle of a line or a character.
- Don't add a "send me usage" option to OpenAI requests.
- Keep the old estimate on `/stats`.

**Hand check:** 5 real requests, at least 1 streamed and 1 that uses the cache. `/stats` must equal the provider's numbers.

### 2. Story 2.4: Responses API

- **Branch:** `story/2.4-responses-api`
- **File:** `epic-measure/tickets/story-responses-api.md`
- **Goal:** OpenAI's newer `/v1/responses` format gets the same shrinking and counting.

**Build**
- `rewrite_responses(body, transform, skip_tools) -> Savings` in `adapters.py`, the same shape as the other two. Don't change those two.
- Text parts are called `input_text` here, not `text`.
- If the request doesn't name the tool behind a result, leave that result unchanged. It could be a file read.
- Call the transform in the order the results appear. For skipped results, do what the other two adapters do: show the text to the transform, but send the original.
- Its counts go into the same totals, normal and streamed.
- Add this format to the cache-safety tests.

**Also fix here, in a separate commit:** a known bug in `_shrink` in `app.py`. One broken character (a "lone surrogate") in a new result makes the proxy send the whole request unshrunk, so old messages change. Encode with `ensure_ascii=True` and add the case to the cache-safety tests. This comes from Dev A's architecture draft in PR 6. It is not in the story file, so tell her and skip it if it is already fixed.

**Hand check (this story is high risk):** one real file-edit task through this format, before merging.

### 3. Story 2.5: Command line

- **Branch:** `story/2.5-command-line`
- **File:** `epic-measure/tickets/story-command-line.md`
- **Goal:** start the proxy and see the totals from the terminal.

**Build**
- A new `src/leanproxy/cli.py` with Python's built-in `argparse`. Point the `leanproxy` command in `pyproject.toml` at it, and keep `python -m leanproxy` working.
- `leanproxy` alone starts on 127.0.0.1:8787, as today.
- `--port` works on both commands and wins over `LEAN_PORT`. `LEAN_HOST` and `LEAN_PORT` keep working.
- `leanproxy stats` prints the same numbers as `/stats`.
- No proxy running: an error that names the address. Port taken: an error that names the port. Both end with an exit code that is not 0.

**Hand check:** none.

### 4. Story 3.2: Rival setups

- **Branch:** `story/3.2-rival-setups`
- **File:** `epic-proof/tickets/story-rival-setups.md`
- **Goal:** the two rivals, Headroom and TokenLean, run on this computer in a fair way.

**Build**
- Written steps to install and start each rival. Use only their official pages, and ask her before installing.
- Write down the exact version, and every changed setting with the reason.
- Both listen on 127.0.0.1 only. Switch off their model switching, and Headroom's anonymous usage reporting.
- If a rival can't run under the same rules, the benchmark lists it as "not compared" with the reason and no cost number. Add a test for that. It touches Dev B's `benchmarks/`, so point it out in the PR.
- See "Benchmark runs" in the README of PR 13 for how the runner connects to another proxy.

**Hand check:** one real reply through each rival; the provider's page shows the same model for all 4 setups. Akhilesh then follows the steps too.

### 5. Story 3.4: Added delay

- **Branch:** `story/3.4-added-delay`
- **File:** `epic-proof/tickets/story-added-delay.md`
- **Goal:** know how much time the proxy adds.

**Build**
- Measure from "request fully received" to "sent on". The provider's own time doesn't count.
- Show the p95 on `/stats` (95 of 100 requests are faster than this number).
- **The field must be called `added_delay_p95_ms`, in milliseconds.** The benchmark already reads that name.
- Before any request it is `null`, never 0. The benchmark reads `null` as unknown.
- Keep only a limited number of past delays, so memory doesn't grow forever.

**Hand check (free):** 100 large requests made from the saved samples, with a fake provider. Under 100 ms is needed, under 50 ms is good. Write the number and the computer in the PR.

### 6. Story 1.7: Foundation checks

- **Branch:** `story/1.7-foundation-checks`
- **File:** `epic-foundation/tickets/story-foundation-checks.md`
- **Goal:** be sure the base works. **No change to the proxy's code.** Do it in any free hour.

**Check and write down**
- `main` can't be merged with red tests. On 27 December, GitHub's rules already required `check (3.11)`, `check (3.13)`, `docker` and 1 approval. Look again, and look at closed PR 1.
- One real question in Claude Code through the proxy: a normal answer, and `/stats` counts it.
- `uvx leanproxy` from outside the project folder answers on 127.0.0.1:8787.
- Can Claude Desktop use the proxy? Try for half a day at most. Write yes or no, with the steps, in the Notes of `epic-foundation/epic-foundation.md`. "No" is a fine answer.

**Hand check:** the whole story is done by hand, together with her.

### 7. Story 4.1: Cache marker

- **Branch:** `story/4.1-cache-marker`
- **File:** `epic-smart-cuts/tickets/story-cache-marker.md`
- **Goal:** some agents forget to ask Claude for the cheap cached price. The proxy asks for them.

**Build**
- Read Claude's current prompt caching documentation first.
- If a Claude request has no `cache_control` **anywhere** (system, tools, messages), add `"cache_control": {"type": "ephemeral"}` at the top level. If there is one anywhere, add nothing.
- Leave OpenAI requests alone.
- `cache-marker` in `LEAN_DISABLE_METHODS` switches it off. The list of names is `METHODS` in Dev B's `transforms.py`: add the one name and point it out in the PR.
- `x-leanproxy: off` and `LEAN_ENABLED` must switch it off too.
- It must also work when no text got shorter. Today `_shrink` sends the original request in that case.

**Hand check:** the same long request sent twice, with and without the proxy. Cached tokens go up.

### 8. Story 6.1: Spent and saved

- **Branch:** `story/6.1-spend-and-saved`
- **File:** `epic-wrapper-savings-view/tickets/story-spend-and-saved.md`
- **Goal:** `/stats` shows money, not only tokens.

**Build**
- Use `cost(...)` in `src/leanproxy/prices.py`. Don't write a second price table. If OpenAI prices are missing, add them from OpenAI's official page with the date you read them.
- **The fields must be called `spent_usd` and `saved_usd_estimate`.** The dashboard already reads those names.
- Formula, once both agree: `saved tokens = characters removed / 4`, then `saved money = saved tokens x (input cost of this request / input tokens of this request)`. Most repeated text is billed at the cheap cached price, so using the full price would make the saving look far too big.
- A model with no price counts as unknown, never as zero.

**Hand check:** none. Akhilesh must agree with the formula.

### 9. Story 3.8: Fix the top problem

- **Branch:** `story/3.8-fix-top-problem`
- **File:** `epic-proof/tickets/story-fix-top-problem.md`
- **Goal:** fix the biggest problem that the full benchmark finds.

**STOP: this needs the paid full comparison (3.6), which Akhilesh runs.** If there are no real results yet, skip to story 10 and come back.

**Build**
- Choose **one** problem, together with her and Akhilesh.
- First write a test that fails on the old code. Then fix it.
- If the fix is in `transforms.py`, Akhilesh must agree first.
- If there is no real bug and the delay is under 50 ms, close the story with that written down. Don't invent work.

**Hand check:** the same tasks before and after, and the p95 delay on the largest requests under 100 ms. This costs money, so ask first.

### 10. Story 4.3: Show command

- **Branch:** `story/4.3-show-command`
- **File:** `epic-smart-cuts/tickets/story-show-command.md`
- **Goal:** when the proxy hides part of a long text, `leanproxy show <id>` brings all of it back.

**Build**
- Use `Store().load(id)` from Dev B's `store.py` (PR 15). It returns the text, or `None`.
- Print the exact same bytes, also on Windows: emoji and Windows line ends must survive.
- Unknown id: an error that says the text is gone after 24 hours. Wrong form, for example `../../secret`: refuse without opening any file. Both exit with a code that is not 0.
- When a tool result comes from a `leanproxy show` command, send it unchanged in all three formats. Otherwise the proxy hides it again and the AI never sees it.
- Decide first: `leanproxy show` or `uvx leanproxy show` in the hint (Part 3). The hint is in Dev B's `hiding.py`.

**Hand check:** none.

### 11. Story 5.2: Routing in the gateway

- **Branch:** `story/5.2-route-in-gateway`
- **File:** `epic-routing/tickets/story-route-in-gateway.md`
- **Goal:** send simple steps to a cheaper model, only if the user asks for it.

**Build**
- **The two settings must be called `LEAN_STRONG_MODEL` and `LEAN_CHEAP_MODEL`.** The benchmark looks for those names.
- None set: nothing changes. Only one set: refuse to start and name the missing one.
- Call `route(body, last_model, strong, cheap)` from Dev B's `router.py` (PR 16). It returns a model and a reason. If the model comes back empty or the call fails, keep the agent's model.
- Change only the model name in the request.
- To remember the last model, keep a short code (a hash) per conversation in memory, never its text, and only a limited number of them.
- `/stats` counts tokens and money under the model that was really sent.
- Add a cache-safety test. This story is high risk.

**Hand check:** none. Akhilesh measures it later with the benchmark.

### 12. Story 6.2: Wrap command

- **Branch:** `story/6.2-wrap-command`
- **File:** `epic-wrapper-savings-view/tickets/story-wrap-command.md`
- **Goal:** `leanproxy wrap claude` starts everything with one command.

**Build**
- Start a proxy on a free port of 127.0.0.1, then start Claude Code connected to it. Two at once must not mix.
- When Claude Code ends, crashes or gets Ctrl+C: stop the proxy and return the same exit code. Make this work on Windows too.
- Show money spent and saved in the status line. Read Claude Code's current documentation for how to do that.
- If she already has a status line, leave it. Never change a user's settings file.
- Unknown or missing agent: an error that lists the agents that work. For v1 that is only Claude Code.

**Hand check:** one question in the wrapped Claude Code. The status line shows the same numbers as `/stats`, and no proxy is left running after quitting.

### 13. Story 7.1: Trial release 0.9.0

- **Branch:** `story/7.1-trial-release`
- **File:** `epic-release/tickets/story-trial-release.md`
- **Goal:** a trial version that others can install.

**STOP: needs 2.4, 2.5, 3.8 and 4.1 merged.** Unfinished routing, dashboard or smart cuts don't hold it back.

**Build**
- A test that sends normal, failing and broken requests with a fake key and a marker text. Neither may appear in any log, error or file, except the saved copies.
- Set the version to 0.9.0 in `pyproject.toml` and `src/leanproxy/__init__.py`.

**After the PR is merged**
1. Ask her. A version number on PyPI (the public Python store) can **never** be used twice.
2. Push the tag `v0.9.0` on `main`. She or Akhilesh approves the release on GitHub.

**Hand check:** `uvx leanproxy@0.9.0` on a computer that never had it, for example Akhilesh's, with one real reply.

### 14. Story 7.4: README

- **Branch:** `story/7.4-readme`
- **File:** `epic-release/tickets/story-readme.md`
- **Goal:** a stranger can install, use and remove leanproxy with only the README.

**STOP: needs Akhilesh's real final numbers (7.2).** You can prepare the install, connect and undo parts earlier. Leave the numbers out until they exist.

> **Before Akhilesh starts the final run:** the version must already say 1.0.0 in `pyproject.toml` and `src/leanproxy/__init__.py`, in a small merged PR. No code may change after that run, or the numbers belong to different code. Remind her.

**Build**
- How to install, connect and undo.
- The same numbers as the final report, never rounded up.
- A section that says where leanproxy loses.
- A line telling users to start a new conversation after they change a setting or the version.

**Hand check:** a friend follows only the README, with no help, and gets one real reply. Then the friend undoes it.

### 15. Story 7.5: Version 1.0.0

- **Branch:** `story/7.5-version-one`
- **File:** `epic-release/tickets/story-version-one.md`
- **Goal:** the real release.

**STOP: needs 7.4, and also 7.3 if the results go public.** Also needed: no open bug that damages a request or a file (both agree), and the licence question answered.

**Do**
1. Check the version already says 1.0.0 and that no code changed since the final run.
2. Ask her. Then push the tag `v1.0.0` on `main`. She or Akhilesh approves the release on GitHub.
3. Check that 1.0.0 is on PyPI and that the Docker image has the same version.
4. The Docker line in the README must open the port on 127.0.0.1 only: `-p 127.0.0.1:8787:8787`.

**Hand check:** `uvx leanproxy` on another computer, and the Docker image, each with an answer. Write the results in the PR.

---

## When you get stuck

- **The next story is waiting for something:** do another free one. If none is free, tell her exactly what is missing and who can fix it, then stop.
- **A test fails and you don't know why:** show her. Never delete or weaken a test to make it green.
- **The plan and the code disagree:** the code on `main` shows what is true today. Ask her which one should change.

**All done when** all 15 stories are merged and 1.0.0 starts on another computer.
