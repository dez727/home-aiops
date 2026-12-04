from types import SimpleNamespace

from aiops.checks import Status, overall
from aiops.checks.base import CheckResult
from aiops.checks.system import check_disk, check_memory


def fake_disk(percent: float, free: float = 50e9):
    return lambda _path: SimpleNamespace(percent=percent, free=free)


def test_disk_ok():
    r = check_disk("/", 80, 90, usage_fn=fake_disk(42))
    assert r.status is Status.OK
    assert "42% used" in r.summary


def test_disk_warn_and_crit_thresholds():
    assert check_disk("/", 80, 90, usage_fn=fake_disk(80)).status is Status.WARN
    assert check_disk("/", 80, 90, usage_fn=fake_disk(95)).status is Status.CRIT


def test_disk_unreadable_is_crit():
    def boom(_path):
        raise OSError("no such device")

    r = check_disk("/mnt/backup", 80, 90, usage_fn=boom)
    assert r.status is Status.CRIT
    assert "cannot read" in r.summary


def test_memory_warn():
    mem = SimpleNamespace(percent=93, available=1e9)
    assert check_memory(90, memory_fn=lambda: mem).status is Status.WARN


def test_overall_takes_worst():
    results = [
        CheckResult("a", Status.OK, ""),
        CheckResult("b", Status.CRIT, ""),
        CheckResult("c", Status.WARN, ""),
    ]
    assert overall(results) is Status.CRIT
    assert overall([]) is Status.OK
