"""Host checks: disk and memory. Pure Python, no model, no cost.

The psutil calls are passed in as parameters so tests can feed fake numbers.
"""

from collections.abc import Callable
from typing import Any

import psutil

from aiops.checks.base import CheckResult, Status


def _grade(pct: float, warn: float, crit: float) -> Status:
    if pct >= crit:
        return Status.CRIT
    if pct >= warn:
        return Status.WARN
    return Status.OK


def check_disk(
    path: str,
    warn_pct: float,
    crit_pct: float,
    usage_fn: Callable[[str], Any] = psutil.disk_usage,
) -> CheckResult:
    try:
        usage = usage_fn(path)
    except OSError as exc:
        return CheckResult(f"disk {path}", Status.CRIT, f"cannot read: {exc}")
    free_gb = usage.free / 1e9
    status = _grade(usage.percent, warn_pct, crit_pct)
    return CheckResult(
        name=f"disk {path}",
        status=status,
        summary=f"{usage.percent:.0f}% used, {free_gb:.1f} GB free",
        details={"percent": usage.percent, "free_gb": round(free_gb, 1)},
    )


def check_memory(
    warn_pct: float,
    memory_fn: Callable[[], Any] = psutil.virtual_memory,
) -> CheckResult:
    mem = memory_fn()
    status = Status.WARN if mem.percent >= warn_pct else Status.OK
    return CheckResult(
        name="memory",
        status=status,
        summary=f"{mem.percent:.0f}% used, {mem.available / 1e9:.1f} GB available",
        details={"percent": mem.percent},
    )
