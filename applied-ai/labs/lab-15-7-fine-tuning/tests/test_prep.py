"""Offline tests for lab 15.7 (starter by default; LAB_IMPL=solution for the reference)."""
import importlib.util
import json
import os
import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
LAB = HERE.parent
impl = os.environ.get("LAB_IMPL", "starter")
spec = importlib.util.spec_from_file_location("prep", LAB / impl / "prep.py")
p = importlib.util.module_from_spec(spec)
sys.modules["prep"] = p
spec.loader.exec_module(p)


def test_build_examples_chat_format():
    ex = p.build_examples([{"input": "charged twice", "expected": {"category": "billing", "priority": "normal", "reply_must_mention": ["x"]}}])
    msgs = ex[0]["messages"]
    assert [m["role"] for m in msgs] == ["system", "user", "assistant"]
    assert json.loads(msgs[2]["content"]) == {"category": "billing", "priority": "normal"}


def test_holdout_never_reaches_training():
    golden = [json.loads(l)["input"] for l in open(LAB.parent / "common" / "golden_triage.jsonl")]
    rows = [{"input": golden[0].upper() + "  ", "expected": {"category": "billing", "priority": "normal"}},
            {"input": "a new ticket", "expected": {"category": "other", "priority": "low"}},
            {"input": "A new ticket!", "expected": {"category": "other", "priority": "low"}}]
    train, dev, dropped = p.split_and_guard(rows, golden)
    texts = [p.normalise(r["input"]) for r in train + dev]
    assert dropped == 2 and texts == ["a new ticket"]


def test_split_is_stable_and_roughly_sized():
    rows = [json.loads(l) for l in open(LAB / "tickets.jsonl")]
    a = p.split_and_guard(rows, [], dev_share=0.1)
    b = p.split_and_guard(list(reversed(rows)), [], dev_share=0.1)
    assert {p.normalise(r["input"]) for r in a[1]} == {p.normalise(r["input"]) for r in b[1]}
    share = len(a[1]) / (len(a[0]) + len(a[1]))
    assert 0.03 < share < 0.2


def test_cost_model():
    c = p.cost_per_1k(api_in_per_m=1.0, api_out_per_m=5.0, tokens_in=400, tokens_out=20,
                      gpu_per_hour=2.0, requests_per_second=20, utilisation=0.25)
    assert c["api"] == pytest.approx(0.5) and c["self_hosted"] == pytest.approx(0.1111, abs=1e-4)
    assert c["cheaper"] == "self_hosted"
    low = p.cost_per_1k(api_in_per_m=1.0, api_out_per_m=5.0, tokens_in=400, tokens_out=20,
                        gpu_per_hour=2.0, requests_per_second=20, utilisation=0.01)
    assert low["cheaper"] == "api"
