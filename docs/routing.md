# When the cheaper model is used

Routing means: easy steps go to the user's cheaper model. It is not connected to the proxy yet
(story 5.2), and it will always be off until the user names a strong and a cheap model.

The code is in `src/leanproxy/router.py`. `tests/test_router.py` runs every example below.

## The rule

A step goes to the cheap model only if all three are true. Otherwise it stays on the model the
agent chose.

1. **It is simple.** The agent's last message only called `Read`, `Grep`, `Glob` or `LS`, and the
   answer is only the results of those tools: no error, no other text, and at most 4,000 characters
   together.
2. **The cheap model accepts the request.** Only settings and content that the provider's
   documentation allows for Claude Haiku 5.5, Sonnet 5.6 and Sonnet 5.5. For example, no images and
   no tools that run at the provider.
3. **It saves money.** See below.

A strange request or a model without a known price stays on the agent's model.

## Why a switch can cost money

The provider gives a large discount on old messages that a model has seen before. Each model has
its own discount. So on a switch the cheap model reads the whole conversation at full price once.

The rule compares two steps: this one, and the return to the strong model after it. It switches
only if that is cheaper in total. If the conversation is already on the cheap model, the price of
the switch is already paid, so a simple step stays there.

The rule does not know the exact number of tokens, so it guesses on the careful side: 4 characters
per token for the strong model, 3 for the cheap one, and 300 tokens for the answer.

## Examples

**These examples are made up.** Before routing is switched on for anyone, replace them with at
least 20 real steps from saved benchmark runs, and both developers must agree with every answer.

Strong is Claude Opus 5.6. "Old text" is everything sent before the last step.

| Step | Tool | Characters back | Old text | Cheap model | Used last | Answer |
| --- | --- | --- | --- | --- | --- | --- |
| Look at a short file | Read | 2,000 | 40,000 | haiku | strong | cheap |
| Search for a function name | Grep | 800 | 40,000 | haiku | strong | cheap |
| List the test files | Glob | 500 | 100,000 | haiku | strong | cheap |
| List a folder | LS | 300 | 100,000 | haiku | strong | cheap |
| A search that finds nothing | Grep | 20 | 200,000 | haiku | strong | cheap |
| The first small look | Read | 1,000 | 20,000 | haiku | none | cheap |
| Exactly at the size limit | Read | 4,000 | 40,000 | haiku | strong | cheap |
| Just over the size limit | Read | 4,001 | 40,000 | haiku | strong | agent |
| A long file | Read | 30,000 | 40,000 | haiku | strong | agent |
| Test results | Bash | 900 | 40,000 | haiku | strong | agent |
| A small change to a file | Edit | 100 | 40,000 | haiku | strong | agent |
| A new file | Write | 100 | 40,000 | haiku | strong | agent |
| A web page | WebFetch | 2,000 | 40,000 | haiku | strong | agent |
| The user asks for a plan | none | 200 | 40,000 | haiku | strong | agent |
| The user asks for a bug fix | none | 3,000 | 100,000 | haiku | strong | agent |
| A very long conversation | Read | 1,000 | 400,000 | haiku | strong | agent |
| The same, already on the cheap model | Read | 1,000 | 400,000 | haiku | cheap | cheap |
| Second small look in a row | Grep | 600 | 60,000 | haiku | cheap | cheap |
| A plan, after small looks | none | 200 | 60,000 | haiku | cheap | agent |
| Test results, after small looks | Bash | 900 | 60,000 | haiku | cheap | agent |
| Small look, with Sonnet as the cheap model | Read | 1,000 | 40,000 | sonnet | strong | agent |
| The same, already on Sonnet | Read | 1,000 | 40,000 | sonnet | cheap | cheap |
