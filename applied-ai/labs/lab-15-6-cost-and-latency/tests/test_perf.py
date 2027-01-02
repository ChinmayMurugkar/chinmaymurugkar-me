"""Offline tests for lab 15.6 (starter by default; LAB_IMPL=solution for the reference)."""
import importlib.util
import itertools
import os
import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
impl = os.environ.get("LAB_IMPL", "starter")
spec = importlib.util.spec_from_file_location("perf", HERE.parent / impl / "perf.py")
p = importlib.util.module_from_spec(spec)
sys.modules["perf"] = p
spec.loader.exec_module(p)


def test_cost_with_and_without_cache():
    cold = p.Usage(input_tokens=500, output_tokens=200, cache_creation_input_tokens=6000)
    warm = p.Usage(input_tokens=500, output_tokens=200, cache_read_input_tokens=6000)
    none = p.Usage(input_tokens=6500, output_tokens=200)
    m = "claude-sonnet-5-5"
    assert p.cost(m, none) == pytest.approx((6500 * 3 + 200 * 15) / 1e6)
    assert p.cost(m, cold) == pytest.approx((500 * 3 + 6000 * 3 * 1.25 + 200 * 15) / 1e6)
    assert p.cost(m, warm) == pytest.approx((500 * 3 + 6000 * 0.3 + 200 * 15) / 1e6)
    assert p.cost(m, warm) < p.cost(m, none) < p.cost(m, cold)


def test_cache_hit_rate():
    us = [p.Usage(500, 100, cache_creation_input_tokens=6000)] + [p.Usage(500, 100, cache_read_input_tokens=6000)] * 9
    assert p.cache_hit_rate(us) == pytest.approx(54000 / 65000)
    assert p.cache_hit_rate([]) == 0.0


def test_router_sends_hard_questions_to_the_big_model():
    assert p.route("Do gift cards expire?") == "claude-haiku-5-5"
    assert p.route("Why was I charged twice and can you compare it with my contract?") == "claude-sonnet-5-5"


def test_response_cache_hits_normalised_repeats_and_expires():
    now = [1000.0]
    cache = p.ResponseCache(ttl_s=60, clock=lambda: now[0])
    calls = []
    call = lambda: calls.append(1) or "30 days"  # noqa: E731
    assert cache.get_or_call("Refund window?", "v3", "haiku", call) == "30 days"
    assert cache.get_or_call("  refund WINDOW ", "v3", "haiku", call) == "30 days"
    assert cache.hits == 1 and cache.misses == 1 and len(calls) == 1
    cache.get_or_call("Refund window?", "v4", "haiku", call)          # new prompt version, new key
    now[0] += 61
    cache.get_or_call("Refund window?", "v3", "haiku", call)          # expired
    assert len(calls) == 3


def test_time_to_first_token():
    ticks = itertools.count(0.0, 0.25)
    first, total, text = p.time_to_first_token(["", "Hel", "lo", "!"], clock=lambda: next(ticks))
    assert first == 0.25 and total == 0.5 and text == "Hello!"
