"""Run every deterministic check and return the results."""

from aiops.checks.base import CheckResult, Status
from aiops.checks.system import check_disk, check_memory
from aiops.config import Settings

__all__ = ["CheckResult", "Status", "run_all", "overall"]


def run_all(settings: Settings) -> list[CheckResult]:
    results = [
        check_disk(p, settings.disk_warn_pct, settings.disk_crit_pct) for p in settings.disk_paths
    ]
    results.append(check_memory(settings.mem_warn_pct))
    return results


def overall(results: list[CheckResult]) -> Status:
    return max((r.status for r in results), default=Status.OK)
