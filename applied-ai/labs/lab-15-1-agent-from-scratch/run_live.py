"""Measure your agent on 10 live tasks with the real Anthropic API.

    export ANTHROPIC_API_KEY=...          # set it in your shell; never paste it into code
    python lab-15-1-agent-from-scratch/run_live.py            # runs starter/
    LAB_IMPL=solution python lab-15-1-agent-from-scratch/run_live.py

Target for this lab: at least 9 of 10 tasks correct, every run ending with a status
other than an error, and total cost reported. Record the numbers before and after each change.
"""
import importlib.util
import json
import os
import pathlib
import sys

import anthropic

HERE = pathlib.Path(__file__).resolve().parent
impl = os.environ.get("LAB_IMPL", "starter")
spec = importlib.util.spec_from_file_location("agent", HERE / impl / "agent.py")
mod = importlib.util.module_from_spec(spec)
sys.modules["agent"] = mod
spec.loader.exec_module(mod)

ORDERS = {
    "48213": {"status": "delivered", "total": 42.00, "customer": "C-7", "delivered": "2026-12-20"},
    "48214": {"status": "in_transit", "total": 18.50, "customer": "C-7", "eta": "2027-01-04"},
    "50001": {"status": "cancelled", "total": 99.99, "customer": "C-9"},
}
REFUND_POLICY = "Refunds are allowed within 30 days of delivery for delivered orders. Cancelled orders are refunded automatically."


def get_order(order_id: str):
    if order_id not in ORDERS:
        raise KeyError(f"no order {order_id}; ask the customer to check the id")
    return ORDERS[order_id]


def get_policy(topic: str):
    return REFUND_POLICY if "refund" in topic.lower() else "No policy found for that topic."


TOOLS = [
    mod.Tool("get_order", "Look up one order by its id. Returns status, total and dates.",
             {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}, get_order),
    mod.Tool("get_policy", "Fetch the store policy text for a topic such as 'refunds'.",
             {"type": "object", "properties": {"topic": {"type": "string"}}, "required": ["topic"]}, get_policy),
]
SYSTEM = ("You are a store support agent. Use tools to look up facts; never guess order details or policy. "
          "Today is 2027-01-01. Answer in one or two sentences.")


def main():
    tasks = [json.loads(l) for l in open(HERE / "tasks.jsonl")]
    agent = mod.Agent(anthropic.Anthropic(), TOOLS, SYSTEM, max_steps=8, max_cost_usd=0.10)
    correct, total_cost = 0, 0.0
    for t in tasks:
        r = agent.run(t["task"])
        ok = r.status == "done" and all(s.lower() in (r.answer or "").lower() for s in t["must_include"])
        correct += ok
        total_cost += r.cost_usd
        print(f"{'PASS' if ok else 'FAIL'}  {r.status:9} steps={r.steps} ${r.cost_usd:.4f}  {t['task'][:60]}")
    print(f"\n{correct}/{len(tasks)} correct, total ${total_cost:.3f}")


if __name__ == "__main__":
    main()
