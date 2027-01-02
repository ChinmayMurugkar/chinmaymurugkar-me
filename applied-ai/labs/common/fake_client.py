"""A scripted stand-in for anthropic.Anthropic, so lab tests run offline and free.

Each scripted response is a dict:
    {"stop_reason": "tool_use" | "end_turn" | "max_tokens",
     "content": [{"type": "text", "text": "..."},
                 {"type": "tool_use", "id": "t1", "name": "get_order", "input": {...}}],
     "usage": {"input_tokens": 1200, "output_tokens": 80}}          # optional

The fake records every request in .requests so tests can inspect what the agent sent.
"""
from __future__ import annotations

import copy
from types import SimpleNamespace


def _block(d: dict) -> SimpleNamespace:
    return SimpleNamespace(**d)


class _Messages:
    def __init__(self, outer: "FakeAnthropic"):
        self._outer = outer

    def create(self, **kwargs):
        self._outer.requests.append(copy.deepcopy(kwargs))
        if not self._outer.script:
            raise RuntimeError("FakeAnthropic: script exhausted (the agent made more calls than expected)")
        r = self._outer.script.pop(0)
        usage = r.get("usage", {"input_tokens": 1000, "output_tokens": 50})
        return SimpleNamespace(
            stop_reason=r["stop_reason"],
            content=[_block(b) for b in r["content"]],
            usage=SimpleNamespace(**usage),
        )


class FakeAnthropic:
    def __init__(self, script: list[dict]):
        self.script = list(script)
        self.requests: list[dict] = []
        self.messages = _Messages(self)


def text(t: str, usage: dict | None = None) -> dict:
    return {"stop_reason": "end_turn", "content": [{"type": "text", "text": t}],
            **({"usage": usage} if usage else {})}


def tool_call(name: str, args: dict, id: str = "t1", usage: dict | None = None, also: list | None = None) -> dict:
    content = [{"type": "tool_use", "id": id, "name": name, "input": args}]
    for extra in also or []:
        content.append({"type": "tool_use", **extra})
    return {"stop_reason": "tool_use", "content": content, **({"usage": usage} if usage else {})}
