# Lesson 2: The agent loop

**Goal:** see exactly what happens between "send a prompt" and "get an answer".

## The loop

`query(prompt, options)` launches the Claude Code engine that the SDK bundles and streams
messages back as an async iterator:

| Message | When | What to read from it |
| --- | --- | --- |
| `SystemMessage` (`init`) | First | Session id, model, the tools the agent can see |
| `AssistantMessage` | Each model turn | `TextBlock` (words) or `ToolUseBlock` (a tool call request) |
| `UserMessage` | After each tool runs | The tool result going back to the model |
| `ResultMessage` | Always last | `result`, `num_turns`, `total_cost_usd`, `usage`, `session_id`, `subtype` |

A **turn** is one model response. With tools, the loop is: model asks for a tool, the SDK
runs it, the result goes back, the model takes another turn, until it answers in plain text.
This lesson has no tools, so expect exactly one turn.

## Options we set, and why

```python
ClaudeAgentOptions(
    system_prompt=SYSTEM_PROMPT,  # replaces the default coding-assistant prompt
    model="haiku",                # cheapest model; evals will tell us if it's enough
    tools=[],                     # no Bash/Read/Write. The agent can only talk.
    setting_sources=[],           # don't load CLAUDE.md or settings from this machine
    max_turns=6,                  # stop runaway loops
    max_budget_usd=0.05,          # hard spend cap per run
)
```

`ResultMessage.subtype` tells you how it ended: `success`, `error_max_turns`,
`error_max_budget_usd` or `error_during_execution`. Production code must handle all four;
`agent_loop.explain()` does.

## Try it

```bash
uv run aiops explain --force          # watch each message print as it arrives
AIOPS_DISK_WARN_PCT=1 uv run aiops explain   # a fake WARN, so the model runs for real
AIOPS_MODEL=sonnet uv run aiops explain --force   # compare cost and quality
```

Write down the cost line for Haiku and Sonnet. That comparison is your first, informal eval.

## Why paste facts instead of giving tools?

Here *our code* decides what the model sees. That's the safest and cheapest pattern, and
often enough. Its limit: the model can't dig deeper ("show me the last 50 log lines").
Lesson 3 gives it tools to ask for more, and lessons 4 and 5 put limits on those tools.
