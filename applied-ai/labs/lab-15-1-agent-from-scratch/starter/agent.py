"""Lab 15.1 starter: build an agent loop on the raw Anthropic Messages API, no framework.

Fill in every TODO. Run the tests with:
    pytest lab-15-1-agent-from-scratch/tests -q
They use a fake client, so they are free and need no API key.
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
        # TODO 1: dollars for one response from usage.input_tokens and usage.output_tokens
        raise NotImplementedError

    def _run_tool(self, block) -> dict:
        # TODO 2: run the named tool with block.input and return a tool_result block:
        #   {"type": "tool_result", "tool_use_id": block.id, "content": <str>, "is_error": <bool>}
        # Unknown tools and exceptions must NOT crash the loop: return is_error=True with a useful message.
        raise NotImplementedError

    def run(self, task: str) -> Result:
        messages: list[dict] = [{"role": "user", "content": task}]
        cost, trace, seen = 0.0, [], {}
        for step in range(1, self.max_steps + 1):
            # TODO 3: call self.client.messages.create(...) with model, system, max_tokens, tools, messages
            # TODO 4: add the response's cost; append the assistant turn: [_as_dict(b) for b in resp.content]
            # TODO 5: stop_reason "max_tokens" -> Result("truncated", ...)
            # TODO 6: stop_reason other than "tool_use" -> Result("done", <joined text blocks>, ...)
            # TODO 7: count (tool name, args) pairs; the repeat_limit-th identical call -> Result("stuck", ...)
            # TODO 8: run every tool_use block and append ALL results in ONE user message
            # TODO 9: if cost >= max_cost_usd -> Result("budget", ...)
            raise NotImplementedError
        return Result("max_steps", None, self.max_steps, cost, trace)
