"""Offline tests for lab 15.3 (starter by default; LAB_IMPL=solution for the reference)."""
import importlib.util
import os
import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
impl = os.environ.get("LAB_IMPL", "starter")
spec = importlib.util.spec_from_file_location("compare", HERE.parent / impl / "compare.py")
m = importlib.util.module_from_spec(spec)
sys.modules["compare"] = m
spec.loader.exec_module(m)


def run(passes: dict, cost=0.01, k=3):
    return [{"id": i, "slice": "s", "passes": p, "trials": k, "cost": cost} for i, p in passes.items()]


def test_clear_improvement_ships():
    base = run({f"c{i}": 1 for i in range(10)})
    cand = run({f"c{i}": 3 for i in range(10)})
    r = m.compare(base, cand)
    assert r["gains"] == 20 and r["losses"] == 0 and r["significant"] and r["verdict"] == "ship"
    assert r["better"] == sorted(f"c{i}" for i in range(10)) and r["worse"] == []


def test_noise_is_inconclusive():
    base = run({"a": 2, "b": 3, "c": 1, "d": 2})
    cand = run({"a": 3, "b": 2, "c": 2, "d": 2})
    r = m.compare(base, cand)
    assert r["gains"] == 2 and r["losses"] == 1 and not r["significant"] and r["verdict"] == "inconclusive"


def test_regression_is_rejected():
    base = run({f"c{i}": 3 for i in range(8)})
    cand = run({f"c{i}": 1 for i in range(8)})
    assert m.compare(base, cand)["verdict"] == "reject"


def test_better_but_too_expensive_is_not_shipped():
    base = run({f"c{i}": 1 for i in range(10)}, cost=0.010)
    cand = run({f"c{i}": 3 for i in range(10)}, cost=0.015)
    r = m.compare(base, cand)
    assert r["cost_change"] == pytest.approx(0.5) and r["verdict"] == "inconclusive"


def test_mismatched_cases_raise():
    with pytest.raises(ValueError):
        m.compare(run({"a": 1}), run({"b": 1}))
