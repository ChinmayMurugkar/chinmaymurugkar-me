"""Lab 15.2 starter: build a small, honest eval harness.

Fill in the TODOs, then run:  pytest lab-15-2-eval-harness/tests -q
The tests use deterministic fake systems, so they are free and need no API key.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from math import comb
from typing import Callable

VALID_CATEGORIES = {"billing", "shipping", "account", "other"}
VALID_PRIORITIES = {"low", "normal", "urgent"}


def pass_hat_k(successes: int, trials: int, k: int) -> float:
    """Chance that k trials drawn from these results all pass: C(successes, k) / C(trials, k)."""
    # TODO 1: raise ValueError if k > trials; return 0.0 if successes < k
    raise NotImplementedError


def grade(case: dict, raw_output: str, judge: Callable[[dict, dict], bool] | None = None) -> list[str]:
    """Return failure reasons; [] means pass. Reasons used by the tests:
    invalid_json, schema, wrong_category, wrong_priority, missing_fact, judge_fail."""
    # TODO 2: parse JSON (invalid -> ["invalid_json"] and stop)
    # TODO 3: schema check against VALID_CATEGORIES / VALID_PRIORITIES
    # TODO 4: compare category and priority with case["expected"]
    # TODO 5: every string in case["expected"].get("reply_must_mention", []) must appear in the reply
    #         (case-insensitive); add "missing_fact" once
    # TODO 6: only if everything above passed and a judge is given, call judge(case, parsed_output)
    raise NotImplementedError


@dataclass
class Report:
    overall: dict
    by_slice: dict
    top_failures: list
    per_case: list = field(default_factory=list)


def run_eval(system: Callable[[str], tuple[str, float]], cases: list[dict], k: int = 3,
             judge: Callable[[dict, dict], bool] | None = None) -> Report:
    """system(input) returns (raw_output_text, cost_usd). Run every case k times."""
    # TODO 7: for each case, run k trials, grade each, count passes and cost, and count failure
    #         reasons (count a reason at most once per trial)
    # TODO 8: summarise overall and per slice: {"cases", "pass@1", f"pass^{k}", "cost_usd"}
    #         pass@1 = mean over cases of passes/trials; pass^k = mean over cases of pass_hat_k(...)
    #         round rates to 3 decimals and cost to 4
    # TODO 9: top_failures = the 3 most common reasons as (reason, count) pairs
    raise NotImplementedError


def render(report: Report) -> str:
    lines = [f"OVERALL  {report.overall}"]
    lines += [f"  {s:10} {v}" for s, v in report.by_slice.items()]
    lines.append(f"TOP FAILURES  {report.top_failures}")
    lines += [f"  FAILING  {r['id']} ({r['slice']}): {r['passes']}/{r['trials']}"
              for r in report.per_case if r["passes"] < r["trials"]]
    return "\n".join(lines)
