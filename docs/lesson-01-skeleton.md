# Lesson 1: Project skeleton

**Goal:** a repo that a teammate could clone and trust on day one, before any AI is involved.

## What's here

| File | Why it exists |
| --- | --- |
| `pyproject.toml` | One place for dependencies, lint rules and test config. `uv` reads it. |
| `src/aiops/config.py` | Every setting, typed and validated by pydantic. Bad values fail at startup, not at 3 AM. |
| `.env.example` | Documents every variable. The real `.env` is git-ignored. |
| `src/aiops/checks/` | Deterministic health checks. Plain Python, $0, testable with fake inputs. |
| `tests/` | Runs in about a second, never calls the model. |

## Concepts

- **Deterministic first.** `aiops check` exits 0/1/2 (OK/WARN/CRIT), so cron, n8n or any
  monitor can use it without the model. Most runs should end here.
- **Dependency injection for testability.** `check_disk(..., usage_fn=...)` takes the psutil
  function as a parameter. Tests pass a fake that returns 95%, so we test the CRIT path
  without filling a disk.
- **Config, not constants.** The same image runs at home and in Azure; only env vars differ.
- **Cost controls are config too.** `AIOPS_MAX_BUDGET_USD` has an upper bound of $1 in the
  schema, so a typo can't set it to $100.

## Try it

```bash
uv run pytest -v
uv run aiops check; echo "exit code: $?"
AIOPS_DISK_WARN_PCT=1 uv run aiops check; echo "exit code: $?"   # force a WARN
```

## Exercise

Add a `check_load()` for CPU load average (`psutil.getloadavg()`), WARN above
`2 × CPU count`. Write the test first with a fake.
