"""Lab 15.3 reference solution: compare two eval runs case by case.

Input: two per-case result lists from lab 15.2's run_eval (report.per_case), same cases, same k.
Output: which cases got better or worse, a McNemar-style test on per-trial outcomes, the cost change,
and a verdict: "ship", "reject" or "inconclusive".
"""
from __future__ import annotations


def compare(baseline: list[dict], candidate: list[dict], max_cost_increase: float = 0.20) -> dict:
    b = {r["id"]: r for r in baseline}
    c = {r["id"]: r for r in candidate}
    if set(b) != set(c):
        raise ValueError("runs must cover the same case ids")

    better = sorted(i for i in b if c[i]["passes"] > b[i]["passes"])
    worse = sorted(i for i in b if c[i]["passes"] < b[i]["passes"])

    # Pair trial outcomes within each case: gains = extra passes, losses = lost passes.
    gains = sum(max(0, c[i]["passes"] - b[i]["passes"]) for i in b)
    losses = sum(max(0, b[i]["passes"] - c[i]["passes"]) for i in b)
    stat = (gains - losses) ** 2 / (gains + losses) if gains + losses else 0.0
    significant = stat > 3.84

    cost_b = sum(r["cost"] for r in baseline)
    cost_c = sum(r["cost"] for r in candidate)
    cost_change = (cost_c - cost_b) / cost_b if cost_b else 0.0

    if significant and gains > losses and cost_change <= max_cost_increase:
        verdict = "ship"
    elif significant and losses > gains:
        verdict = "reject"
    else:
        verdict = "inconclusive"
    return {"better": better, "worse": worse, "gains": gains, "losses": losses,
            "mcnemar": round(stat, 2), "significant": significant,
            "cost_change": round(cost_change, 3), "verdict": verdict}
