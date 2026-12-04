"""We don't call the model in unit tests. We test what we send it.
(Lesson 6 adds evals that do call the model, on recorded scenarios.)"""

from aiops.agent_loop import build_options, build_prompt
from aiops.checks.base import CheckResult, Status
from aiops.config import Settings


def test_prompt_contains_every_result():
    results = [
        CheckResult("disk /", Status.CRIT, "95% used, 2.0 GB free"),
        CheckResult("memory", Status.OK, "40% used"),
    ]
    prompt = build_prompt(results)
    assert "[CRIT] disk /: 95% used" in prompt
    assert "[OK] memory" in prompt


def test_options_are_locked_down():
    opts = build_options(Settings(model="haiku", max_budget_usd=0.05, max_turns=4))
    assert opts.tools == []  # no built-in tools
    assert opts.setting_sources == []  # no local settings leak in
    assert opts.max_budget_usd == 0.05
    assert opts.max_turns == 4
    assert opts.model == "haiku"
