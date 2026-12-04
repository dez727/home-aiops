"""Lesson 2: the agent loop.

query() starts a Claude Code process, sends the prompt, and yields messages
as they happen:

  SystemMessage    subtype "init": session id, model, tools the agent can see
  AssistantMessage what Claude said; content is TextBlock / ToolUseBlock / ThinkingBlock
  UserMessage      tool results flowing back to Claude (none yet: no tools)
  ResultMessage    always last: final text, turns, cost, usage, session id

In this lesson the agent has NO tools. Our deterministic checks gather the
facts and we hand them over as text; the model's only job is judgment:
"is this a problem, why, and what should Dez do?". Lesson 3 replaces the
pasted facts with tools the agent calls itself.
"""

from dataclasses import dataclass

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    SystemMessage,
    TextBlock,
    ToolUseBlock,
    query,
)

from aiops.checks import CheckResult
from aiops.config import Settings

SYSTEM_PROMPT = """You are the on-call SRE for a home lab (Proxmox host, an Ubuntu \
Docker server running Minecraft, n8n, NGINX Proxy and other services).
You receive results of deterministic health checks.
Reply in at most 5 short lines:
1. Severity: OK, WARN or CRIT.
2. What is wrong, in plain words.
3. The most likely cause.
4. One concrete next step, as a command if possible.
Never invent facts that are not in the check results."""


@dataclass
class AgentRun:
    text: str
    cost_usd: float
    turns: int
    session_id: str
    ok: bool


def build_options(settings: Settings) -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        model=settings.model,
        tools=[],  # no built-in tools (Bash, Read, Write...). Lesson 3 adds ours.
        setting_sources=[],  # ignore any CLAUDE.md / settings files on this machine
        max_turns=settings.max_turns,
        max_budget_usd=settings.max_budget_usd,
    )


def build_prompt(results: list[CheckResult]) -> str:
    lines = "\n".join(r.as_line() for r in results)
    return f"Health check results:\n{lines}\n\nAssess them."


async def explain(results: list[CheckResult], settings: Settings, trace: bool = False) -> AgentRun:
    run = AgentRun(text="", cost_usd=0.0, turns=0, session_id="", ok=False)
    try:
        async for message in query(prompt=build_prompt(results), options=build_options(settings)):
            if trace:
                _print_trace(message)
            if isinstance(message, ResultMessage):
                run.text = message.result or ""
                run.cost_usd = message.total_cost_usd or 0.0
                run.turns = message.num_turns
                run.session_id = message.session_id
                run.ok = message.subtype == "success" and not message.is_error
    except Exception as exc:  # query() raises after yielding an error result
        if not run.text:
            run.text = f"Agent run failed: {exc}"
    return run


def _print_trace(message: object) -> None:
    """Show every message so you can watch the loop happen."""
    if isinstance(message, SystemMessage):
        print(f"  · system/{message.subtype}")
    elif isinstance(message, AssistantMessage):
        for block in message.content:
            if isinstance(block, TextBlock):
                print(f"  · assistant text ({len(block.text)} chars)")
            elif isinstance(block, ToolUseBlock):
                print(f"  · assistant wants tool {block.name}({block.input})")
    elif isinstance(message, ResultMessage):
        print(
            f"  · result/{message.subtype}: {message.num_turns} turn(s), "
            f"${message.total_cost_usd or 0:.4f}"
        )
    else:
        print(f"  · {type(message).__name__}")
