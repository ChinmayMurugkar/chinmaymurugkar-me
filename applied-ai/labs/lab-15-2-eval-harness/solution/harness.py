"""Lab 15.2 reference solution: a small, honest eval harness.

Runs a system on a golden set k times per case, grades each output with code graders and an
optional model judge, and reports pass@1, pass^k, cost and the most common failure reasons,
overall and per slice.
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
    """Chance that k trials drawn from these results all pass (unbiased, as in tau-bench)."""
    if k > trials:
        raise ValueError("k cannot exceed the number of trials")
    return comb(successes, k) / comb(trials, k) if successes >= k else 0.0


def grade(case: dict, raw_output: str, judge: Callable[[dict, dict], bool] | None = None) -> list[str]:
    """Return a list of failure reasons; an empty list means the output passed."""
    try:
        out = json.loads(raw_output)
    except (json.JSONDecodeError, TypeError):
        return ["invalid_json"]
    reasons = []
    if out.get("category") not in VALID_CATEGORIES or out.get("priority") not in VALID_PRIORITIES:
        reasons.append("schema")
    if out.get("category") != case["expected"]["category"]:
        reasons.append("wrong_category")
    if out.get("priority") != case["expected"]["priority"]:
        reasons.append("wrong_priority")
    for fact in case["expected"].get("reply_must_mention", []):
        if fact.lower() not in str(out.get("reply", "")).lower():
            reasons.append("missing_fact")
            break
    if judge is not None and not reasons and not judge(case, out):
        reasons.append("judge_fail")                     # only judge outputs that pass code checks
    return reasons


@dataclass
class Report:
    overall: dict
    by_slice: dict
    top_failures: list
    per_case: list = field(default_factory=list)


def run_eval(system: Callable[[str], tuple[str, float]], cases: list[dict], k: int = 3,
             judge: Callable[[dict, dict], bool] | None = None) -> Report:
    per_case, failures = [], Counter()
    for case in cases:
        results, cost = [], 0.0
        for _ in range(k):
            raw, c = system(case["input"])
            reasons = grade(case, raw, judge)
            results.append(not reasons)
            failures.update(set(reasons))
            cost += c
        per_case.append({"id": case["id"], "slice": case.get("slice", "all"),
                         "passes": sum(results), "trials": k, "cost": cost})

    def summarise(rows):
        n = len(rows)
        return {"cases": n,
                "pass@1": round(sum(r["passes"] / r["trials"] for r in rows) / n, 3),
                f"pass^{k}": round(sum(pass_hat_k(r["passes"], r["trials"], k) for r in rows) / n, 3),
                "cost_usd": round(sum(r["cost"] for r in rows), 4)}

    slices = defaultdict(list)
    for r in per_case:
        slices[r["slice"]].append(r)
    return Report(overall=summarise(per_case),
                  by_slice={s: summarise(rows) for s, rows in sorted(slices.items())},
                  top_failures=failures.most_common(3),
                  per_case=per_case)


def render(report: Report) -> str:
    lines = [f"OVERALL  {report.overall}"]
    lines += [f"  {s:10} {v}" for s, v in report.by_slice.items()]
    lines.append(f"TOP FAILURES  {report.top_failures}")
    lines += [f"  FAILING  {r['id']} ({r['slice']}): {r['passes']}/{r['trials']}"
              for r in report.per_case if r["passes"] < r["trials"]]
    return "\n".join(lines)
