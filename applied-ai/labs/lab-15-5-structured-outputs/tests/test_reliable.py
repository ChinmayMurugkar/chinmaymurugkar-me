"""Offline tests for lab 15.5 (starter by default; LAB_IMPL=solution for the reference)."""
import importlib.util
import json
import os
import pathlib
import random
import sys
from datetime import date

import pytest

HERE = pathlib.Path(__file__).resolve().parent
impl = os.environ.get("LAB_IMPL", "starter")
spec = importlib.util.spec_from_file_location("reliable", HERE.parent / impl / "reliable.py")
r = importlib.util.module_from_spec(spec)
sys.modules["reliable"] = r
spec.loader.exec_module(r)

GOOD = {"vendor": "Acme GmbH", "invoice_number": "INV-204", "issue_date": "2026-12-03", "currency": "eur", "total": 1180.0}


def scripted(*outputs):
    calls = []

    def call(messages):
        calls.append([m.copy() for m in messages])
        return outputs[len(calls) - 1]
    return call, calls


def test_parse_json_accepts_fences_and_prose():
    assert r.parse_json('```json\n{"a": 1}\n```') == {"a": 1}
    assert r.parse_json('Here you go: {"a": 1} Thanks!') == {"a": 1}
    with pytest.raises(ValueError):
        r.parse_json("no json here")


def test_valid_first_time_needs_no_repair():
    call, calls = scripted(json.dumps(GOOD))
    inv, repairs = r.extract_with_repair(call, "invoice text")
    assert repairs == 0 and inv.currency == "EUR" and inv.issue_date == date(2026, 12, 3) and len(calls) == 1


def test_repair_sends_the_exact_error_back():
    bad = dict(GOOD, total=-5)
    call, calls = scripted(json.dumps(bad), json.dumps(GOOD))
    inv, repairs = r.extract_with_repair(call, "invoice text")
    assert repairs == 1 and inv.total == 1180.0
    repair_msg = calls[1][-1]["content"]
    assert calls[1][-2]["role"] == "assistant" and "total" in repair_msg and "greater than 0" in repair_msg


def test_gives_up_after_max_repairs():
    call, calls = scripted("nope", "still nope", "nope again")
    with pytest.raises(r.ExtractionFailed):
        r.extract_with_repair(call, "invoice text", max_repairs=2)
    assert len(calls) == 3


def test_idempotent_refund_under_retries():
    svc = r.RefundService()
    first = svc.refund("48213", 42.0, "key-1")
    again = svc.refund("48213", 42.0, "key-1")           # the client retried after a timeout
    assert first == again and len(svc.refunds) == 1
    svc.refund("48213", 42.0, "key-2")                    # a genuinely new request
    assert len(svc.refunds) == 2
    with pytest.raises(r.ConflictError):
        svc.refund("48213", 99.0, "key-1")


def test_retry_only_retryable_with_backoff():
    sleeps, attempts = [], []

    def flaky():
        attempts.append(1)
        if len(attempts) < 3:
            raise r.RetryableError("429")
        return "ok"

    assert r.retry(flaky, sleep=sleeps.append, rng=random.Random(0)) == "ok"
    assert len(attempts) == 3 and len(sleeps) == 2 and sleeps[0] <= 0.5 and sleeps[1] <= 1.0

    def bad_request():
        attempts.append(1)
        raise ValueError("400 bad request")

    attempts.clear()
    with pytest.raises(ValueError):
        r.retry(bad_request, sleep=sleeps.append)
    assert len(attempts) == 1


def test_retry_gives_up():
    with pytest.raises(r.RetryableError):
        r.retry(lambda: (_ for _ in ()).throw(r.RetryableError("503")), max_attempts=3, sleep=lambda s: None)
