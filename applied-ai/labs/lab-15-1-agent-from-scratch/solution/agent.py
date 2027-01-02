"""Lab 15.1 reference solution: an agent loop on the raw Anthropic Messages API, no framework.

Read this only after your own starter/agent.py passes the tests, or after you are properly stuck.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Callable

# Illustrative prices in dollars per million tokens. Check current pricing before relying on them.
PRICE_IN, PRICE_OUT = 3.0, 15.0


@dataclass
class Tool:
    name: str
    description: str
    input_schema: dict
    fn: Callable[..., Any]

    def spec(self) -> dict:
        return {"name": self.name, "description": self.description, "input_schema": self.input_schema}


@dataclass
class Result:
    status: str                 # "done" | "max_steps" | "budget" | "stuck" | "truncated"
    answer: str | None
    steps: int
    cost_usd: float
    trace: list[dict] = field(default_factory=list)


def _as_dict(block) -> dict:
    """Real SDK blocks are pydantic models; the offline fake uses simple namespaces."""
    return block.model_dump(exclude_none=True) if hasattr(block, "model_dump") else dict(vars(block))


class Agent:
    def __init__(self, client, tools: list[Tool], system: str, model: str = "claude-sonnet-5-5",
                 max_steps: int = 12, max_cost_usd: float = 0.50, max_tokens: int = 1024,
                 repeat_limit: int = 3):
        self.client, self.system, self.model = client, system, model
        self.tools = {t.name: t for t in tools}
        self.max_steps, self.max_cost_usd = max_steps, max_cost_usd
        self.max_tokens, self.repeat_limit = max_tokens, repeat_limit

    def _cost(self, usage) -> float:
        return usage.input_tokens * PRICE_IN / 1e6 + usage.output_tokens * PRICE_OUT / 1e6

    def _run_tool(self, block) -> dict:
        tool = self.tools.get(block.name)
        if tool is None:
            content, is_error = f"Unknown tool '{block.name}'. Available: {sorted(self.tools)}", True
        else:
            try:
                out = tool.fn(**block.input)
                content = out if isinstance(out, str) else json.dumps(out, sort_keys=True)
                is_error = False
            except Exception as e:                           # actionable error back to the model
                content, is_error = f"{type(e).__name__}: {e}", True
        return {"type": "tool_result", "tool_use_id": block.id, "content": content, "is_error": is_error}

    def run(self, task: str) -> Result:
        messages: list[dict] = [{"role": "user", "content": task}]
        cost, trace, seen = 0.0, [], {}
        for step in range(1, self.max_steps + 1):
            resp = self.client.messages.create(
                model=self.model, system=self.system, max_tokens=self.max_tokens,
                tools=[t.spec() for t in self.tools.values()], messages=messages,
            )
            cost += self._cost(resp.usage)
            messages.append({"role": "assistant", "content": [_as_dict(b) for b in resp.content]})
            trace.append({"step": step, "stop_reason": resp.stop_reason, "cost_usd": round(cost, 6)})

            if resp.stop_reason == "max_tokens":
                return Result("truncated", None, step, cost, trace)
            if resp.stop_reason != "tool_use":
                answer = "".join(b.text for b in resp.content if b.type == "text")
                return Result("done", answer, step, cost, trace)

            calls = [b for b in resp.content if b.type == "tool_use"]
            for b in calls:                                  # no-progress detection
                key = (b.name, json.dumps(b.input, sort_keys=True))
                seen[key] = seen.get(key, 0) + 1
                if seen[key] >= self.repeat_limit:
                    return Result("stuck", None, step, cost, trace)

            results = [self._run_tool(b) for b in calls]     # all results in ONE user message
            messages.append({"role": "user", "content": results})
            trace[-1]["tools"] = [b.name for b in calls]

            if cost >= self.max_cost_usd:
                return Result("budget", None, step, cost, trace)
        return Result("max_steps", None, self.max_steps, cost, trace)
