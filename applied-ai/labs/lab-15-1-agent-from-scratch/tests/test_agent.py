"""Offline tests for lab 15.1. They test starter/agent.py by default.

    pytest lab-15-1-agent-from-scratch/tests -q                  # your code
    LAB_IMPL=solution pytest lab-15-1-agent-from-scratch/tests -q # the reference
"""
import importlib.util
import os
import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "common"))
from fake_client import FakeAnthropic, text, tool_call  # noqa: E402

impl = os.environ.get("LAB_IMPL", "starter")
spec = importlib.util.spec_from_file_location("agent", HERE.parent / impl / "agent.py")
agent_mod = importlib.util.module_from_spec(spec)
sys.modules["agent"] = agent_mod            # dataclasses need the module registered
spec.loader.exec_module(agent_mod)
Agent, Tool = agent_mod.Agent, agent_mod.Tool

ORDERS = {"48213": {"status": "delivered", "total": 42.0}}


def get_order(order_id: str):
    if order_id not in ORDERS:
        raise KeyError(f"no order {order_id}; check the id with the customer")
    return ORDERS[order_id]


TOOLS = [Tool("get_order", "Look up an order by id.",
              {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]},
              get_order)]


def make(script, **kw):
    client = FakeAnthropic(script)
    return Agent(client, TOOLS, system="You are a support agent.", **kw), client


def last_user_results(client, call_index):
    return client.requests[call_index]["messages"][-1]["content"]


def test_answers_directly_without_tools():
    agent, client = make([text("Hello! How can I help?")])
    r = agent.run("hi")
    assert r.status == "done" and r.answer == "Hello! How can I help?" and r.steps == 1
    assert client.requests[0]["tools"][0]["name"] == "get_order"


def test_runs_tool_and_feeds_result_back():
    agent, client = make([tool_call("get_order", {"order_id": "48213"}, id="abc"), text("It was delivered.")])
    r = agent.run("where is order 48213?")
    assert r.status == "done" and r.steps == 2
    res = last_user_results(client, 1)
    assert res[0]["type"] == "tool_result" and res[0]["tool_use_id"] == "abc"
    assert "delivered" in res[0]["content"] and res[0]["is_error"] is False


def test_parallel_tool_calls_answered_in_one_message():
    agent, client = make([
        tool_call("get_order", {"order_id": "48213"}, id="a",
                  also=[{"id": "b", "name": "get_order", "input": {"order_id": "48213"}}]),
        text("Both checked."),
    ])
    agent.run("check twice")
    res = last_user_results(client, 1)
    assert [x["tool_use_id"] for x in res] == ["a", "b"]


def test_tool_exception_becomes_error_result_and_loop_continues():
    agent, client = make([tool_call("get_order", {"order_id": "999"}), text("I could not find that order.")])
    r = agent.run("order 999?")
    res = last_user_results(client, 1)
    assert r.status == "done" and res[0]["is_error"] is True and "no order 999" in res[0]["content"]


def test_unknown_tool_is_an_error_not_a_crash():
    agent, client = make([tool_call("delete_everything", {}), text("Sorry.")])
    r = agent.run("do something")
    res = last_user_results(client, 1)
    assert r.status == "done" and res[0]["is_error"] is True and "Unknown tool" in res[0]["content"]


def test_stops_at_max_steps():
    script = [tool_call("get_order", {"order_id": str(i)}, id=f"t{i}") for i in range(10)]
    agent, _ = make(script, max_steps=3)
    r = agent.run("loop")
    assert r.status == "max_steps" and r.steps == 3


def test_stops_at_budget():
    big = {"input_tokens": 100_000, "output_tokens": 1_000}         # about $0.315 per call at the lab prices
    script = [tool_call("get_order", {"order_id": str(i)}, id=f"t{i}", usage=big) for i in range(5)]
    agent, _ = make(script, max_cost_usd=0.50)
    r = agent.run("expensive")
    assert r.status == "budget" and r.steps == 2 and r.cost_usd == pytest.approx(0.63, abs=0.01)


def test_detects_no_progress():
    script = [tool_call("get_order", {"order_id": "48213"}, id=f"t{i}") for i in range(5)]
    agent, _ = make(script, repeat_limit=3)
    r = agent.run("same thing again and again")
    assert r.status == "stuck" and r.steps == 3


def test_truncation_is_not_an_answer():
    agent, _ = make([{"stop_reason": "max_tokens", "content": [{"type": "text", "text": "The refund poli"}]}])
    r = agent.run("long answer")
    assert r.status == "truncated" and r.answer is None
