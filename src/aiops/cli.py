"""Command line entry point.

aiops check            deterministic checks only, never calls the model
aiops explain          checks first; calls the model only if something is wrong
aiops explain --force  call the model even when everything is OK (for learning)
"""

import asyncio

import typer

from aiops.agent_loop import explain as run_agent
from aiops.checks import Status, overall, run_all
from aiops.config import get_settings

app = typer.Typer(no_args_is_help=True, add_completion=False)


@app.command()
def check() -> None:
    """Run deterministic checks. Exit code 0 = OK, 1 = WARN, 2 = CRIT."""
    results = run_all(get_settings())
    for r in results:
        typer.echo(r.as_line())
    raise typer.Exit(int(overall(results)))


@app.command()
def explain(
    force: bool = typer.Option(False, help="Call the model even if all checks pass."),
    trace: bool = typer.Option(True, help="Print each message from the agent loop."),
) -> None:
    """Run checks, then ask Claude to explain any problem."""
    settings = get_settings()
    results = run_all(settings)
    for r in results:
        typer.echo(r.as_line())

    if overall(results) == Status.OK and not force:
        typer.echo("\nAll checks OK. Skipped the model ($0.00).")
        return

    typer.echo(f"\nAsking {settings.model} (budget ${settings.max_budget_usd:.2f})...")
    run = asyncio.run(run_agent(results, settings, trace=trace))
    typer.echo(f"\n{run.text}\n")
    typer.echo(f"cost ${run.cost_usd:.4f} · turns {run.turns} · session {run.session_id}")
    if not run.ok:
        raise typer.Exit(3)


if __name__ == "__main__":
    app()
