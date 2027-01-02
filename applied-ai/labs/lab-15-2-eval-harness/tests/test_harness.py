"""Offline tests for lab 15.2 (starter by default; LAB_IMPL=solution for the reference)."""
import importlib.util
import itertools
import json
import os
import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
impl = os.environ.get("LAB_IMPL", "starter")
spec = importlib.util.spec_from_file_location("harness", HERE.parent / impl / "harness.py")
h = importlib.util.module_from_spec(spec)
sys.modules["harness"] = h
spec.loader.exec_module(h)

CASE = {"id": "c1", "slice": "billing", "input": "charged twice",
        "expected": {"category": "billing", "priority": "normal", "reply_must_mention": ["refund"]}}


def out(category="billing", priority="normal", reply="We will refund the duplicate charge."):
    return json.dumps({"category": category, "priority": priority, "reply": reply})


def test_pass_hat_k_values():
    assert h.pass_hat_k(8, 8, 4) == 1.0
    assert h.pass_hat_k(3, 8, 4) == 0.0
    assert h.pass_hat_k(6, 8, 4) == pytest.approx(15 / 70)
    with pytest.raises(ValueError):
        h.pass_hat_k(2, 3, 4)


def test_grade_pass_and_reasons():
    assert h.grade(CASE, out()) == []
    assert h.grade(CASE, "not json") == ["invalid_json"]
    assert "wrong_category" in h.grade(CASE, out(category="shipping"))
    assert "schema" in h.grade(CASE, out(priority="asap"))
    assert h.grade(CASE, out(reply="Thanks for writing in.")) == ["missing_fact"]


def test_judge_only_runs_after_code_checks_pass():
    calls = []

    def judge(case, parsed):
        calls.append(parsed)
        return False

    assert h.grade(CASE, out(category="shipping"), judge) == ["wrong_category"]
    assert calls == []
    assert h.grade(CASE, out(), judge) == ["judge_fail"]
    assert len(calls) == 1


def test_run_eval_metrics_and_slices():
    cases = [dict(CASE, id="b1"), dict(CASE, id="b2"),
             {"id": "s1", "slice": "shipping", "input": "late parcel",
              "expected": {"category": "shipping", "priority": "normal"}}]
    flaky = itertools.cycle([out(), out(category="other")])   # b1/b2 alternate pass, fail

    def system(text):
        if text == "late parcel":
            return out(category="shipping", reply="On its way."), 0.001
        return next(flaky), 0.001

    r = h.run_eval(system, cases, k=4)
    assert r.by_slice["shipping"]["pass@1"] == 1.0 and r.by_slice["shipping"]["pass^4"] == 1.0
    assert r.by_slice["billing"]["pass@1"] == 0.5 and r.by_slice["billing"]["pass^4"] == 0.0
    assert r.overall["cases"] == 3 and r.overall["pass@1"] == pytest.approx(0.667, abs=0.001)
    assert r.overall["cost_usd"] == pytest.approx(0.012)
    assert r.top_failures[0] == ("wrong_category", 4)


def test_report_lists_failing_cases():
    r = h.run_eval(lambda t: ("garbage", 0.0), [CASE], k=2)
    text = h.render(r)
    assert "FAILING  c1 (billing): 0/2" in text and r.top_failures == [("invalid_json", 2)]
