"""Lab 15.3 starter: compare two eval runs case by case and decide whether to ship.

Fill in the TODOs, then run:  pytest lab-15-3-prompt-iteration/tests -q
"""
from __future__ import annotations


def compare(baseline: list[dict], candidate: list[dict], max_cost_increase: float = 0.20) -> dict:
    """baseline and candidate are report.per_case lists from lab 15.2:
    [{"id", "slice", "passes", "trials", "cost"}, ...] over the same case ids and the same k.

    Return {"better": [ids], "worse": [ids], "gains": int, "losses": int, "mcnemar": float,
            "significant": bool, "cost_change": float, "verdict": "ship" | "reject" | "inconclusive"}
    """
    # TODO 1: raise ValueError if the two runs do not cover the same ids
    # TODO 2: better / worse = sorted ids whose pass count rose / fell
    # TODO 3: gains = total extra passes, losses = total lost passes, summed over cases
    # TODO 4: mcnemar = (gains - losses)^2 / (gains + losses), 0.0 if no change; significant if > 3.84
    # TODO 5: cost_change = relative change in total cost (candidate vs baseline)
    # TODO 6: verdict: "ship" if significant, gains > losses and cost_change <= max_cost_increase;
    #         "reject" if significant and losses > gains; otherwise "inconclusive"
    raise NotImplementedError
