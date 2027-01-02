"""Lab 15.6 reference solution: measure and cut the cost and latency of an LLM feature.

Four levers, each measurable: prompt caching (pay less to re-read a long stable prefix),
routing (send easy requests to a smaller model), an exact response cache (skip repeat calls),
and streaming (show the first words sooner).
"""
from __future__ import annotations

import hashlib
import re
import time
from dataclasses import dataclass
from typing import Callable, Iterable

# Illustrative prices, dollars per million tokens: (input, output). Cache read 0.1x, 5-minute write 1.25x.
PRICES = {"claude-haiku-5-5": (1.0, 5.0), "claude-sonnet-5-5": (3.0, 15.0)}
CACHE_READ, CACHE_WRITE = 0.10, 1.25


@dataclass
class Usage:
    input_tokens: int
    output_tokens: int
    cache_read_input_tokens: int = 0
    cache_creation_input_tokens: int = 0


def cost(model: str, u: Usage) -> float:
    p_in, p_out = PRICES[model]
    return (u.input_tokens * p_in
            + u.cache_read_input_tokens * p_in * CACHE_READ
            + u.cache_creation_input_tokens * p_in * CACHE_WRITE
            + u.output_tokens * p_out) / 1e6


def cache_hit_rate(usages: Iterable[Usage]) -> float:
    read = total = 0
    for u in usages:
        read += u.cache_read_input_tokens
        total += u.input_tokens + u.cache_read_input_tokens + u.cache_creation_input_tokens
    return read / total if total else 0.0


HARD_HINTS = re.compile(r"\b(why|compare|explain|dispute|legal|contract|several|all my|and also)\b", re.I)


def route(question: str) -> str:
    """A deliberately simple router: long or complex-sounding questions go to the bigger model.
    In production, train a classifier on labelled traffic and measure it (lessons 0.8 and 11.5)."""
    if len(question.split()) > 40 or HARD_HINTS.search(question):
        return "claude-sonnet-5-5"
    return "claude-haiku-5-5"


def normalise(q: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", q.lower())).strip()


class ResponseCache:
    """Exact-match cache on the normalised question plus prompt and model versions (not semantic; lesson 0.8)."""

    def __init__(self, ttl_s: float = 3600, clock: Callable[[], float] = time.time):
        self.ttl, self.clock, self.store = ttl_s, clock, {}
        self.hits = self.misses = 0

    def key(self, question: str, prompt_version: str, model: str) -> str:
        return hashlib.sha256(f"{prompt_version}|{model}|{normalise(question)}".encode()).hexdigest()

    def get_or_call(self, question: str, prompt_version: str, model: str, call: Callable[[], str]) -> str:
        k = self.key(question, prompt_version, model)
        hit = self.store.get(k)
        if hit and self.clock() - hit[1] < self.ttl:
            self.hits += 1
            return hit[0]
        self.misses += 1
        answer = call()
        self.store[k] = (answer, self.clock())
        return answer


def time_to_first_token(stream: Iterable[str], clock: Callable[[], float] = time.perf_counter) -> tuple[float, float, str]:
    """Consume a text stream; return (seconds to first chunk, total seconds, full text)."""
    start, first, parts = clock(), None, []
    for chunk in stream:
        if first is None and chunk:
            first = clock() - start
        parts.append(chunk)
    total = clock() - start
    return (first if first is not None else total), total, "".join(parts)
