# Home AIOps agent

A home lab operations agent built on the Claude Agent SDK, built one lesson at a time
and run like a production system: typed config, tests, evals, guardrails, audit logs.

Plan, architecture and Azure mapping: see the "Home AIOps Agent: Build Plan" doc.

## Quick start

Works the same on Windows (for development) and on the Ubuntu server (where it will run).

```bash
# 1. Install uv: https://docs.astral.sh/uv/getting-started/installation/
# 2. Install dependencies (creates .venv)
uv sync

# 3. Configure
cp .env.example .env        # then put your Console API key in .env

# 4. Deterministic checks only. Free, no model.
uv run aiops check

# 5. Checks, then the model only if something is wrong
uv run aiops explain
uv run aiops explain --force   # call the model anyway, to watch the loop

# Quality gates (CI runs these too)
uv run ruff check . && uv run ruff format --check .
uv run pytest
```

## Lessons

| # | Lesson | Notes |
| --- | --- | --- |
| 1 | Project skeleton | [docs/lesson-01-skeleton.md](docs/lesson-01-skeleton.md) |
| 2 | The agent loop | [docs/lesson-02-agent-loop.md](docs/lesson-02-agent-loop.md) |
| 3 | Custom tools | next |
