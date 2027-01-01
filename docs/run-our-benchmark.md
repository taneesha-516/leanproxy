# Run our benchmark yourself

The benchmark lets an AI agent (Claude Code) do small coding tasks, with and without leanproxy. It
saves the cost and whether the agent passed.

## 1. Install

You need git, Python 3.11 or newer and [Claude Code](https://code.claude.com/docs/en/setup).

```bash
git clone https://github.com/taneesha-516/leanproxy
cd leanproxy
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

## 2. See our results (free)

```bash
python benchmarks/full.py --published
```

This adds up the runs in `benchmarks/published.jsonl` again, so you can check our totals in
`benchmarks/published.txt`. It says so if no results are published yet.

## 3. Run one task

**This spends your own money**, and the agent can run any command on your computer. The command
starts no new request after `--limit` (US dollars) is reached. The last request can go a little
over it, so also set a limit on Anthropic's website.

Put your Anthropic API key in `ANTHROPIC_API_KEY`:

```bash
read -rs ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY    # paste the key, then press Enter
```

In Windows PowerShell:

```powershell
$env:ANTHROPIC_API_KEY = [Net.NetworkCredential]::new('', (Read-Host -AsSecureString)).Password
```

Then run one task without and with leanproxy:

```bash
python benchmarks/bench.py --model claude-haiku-4-5 --limit 1 --setup no-proxy --setup leanproxy bug-not-query
```

It prints one line for each run, with PASS or FAIL and the cost. Both are saved in
`benchmarks/results.jsonl`, on your computer only.

## 4. Run more

- All task names: `python benchmarks/tasks.py list`
- Everything, 20 tasks 3 times: see "Benchmark runs" in the [README](../README.md).

Your numbers will differ a little from ours: an AI agent does not work the same way twice.
