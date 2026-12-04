"""Shared types for deterministic checks."""

from dataclasses import dataclass, field
from enum import IntEnum


class Status(IntEnum):
    """Ordered so max() over results gives the overall status."""

    OK = 0
    WARN = 1
    CRIT = 2


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: Status
    summary: str
    details: dict[str, object] = field(default_factory=dict)

    def as_line(self) -> str:
        return f"[{self.status.name}] {self.name}: {self.summary}"
