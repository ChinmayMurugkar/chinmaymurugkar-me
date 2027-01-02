"""Lab 15.6 starter: measure and cut the cost and latency of an LLM feature.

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
    # TODO 1: uncached input at full price, cache reads at CACHE_READ x, cache writes at CACHE_WRITE x,
    #         output at the output price; all per million tokens
    raise NotImplementedError


def cache_hit_rate(usages: Iterable[Usage]) -> float:
    # TODO 2: cache-read input tokens / all input tokens (uncached + read + written); 0.0 if none
    raise NotImplementedError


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
        # TODO 3: return a stored answer younger than the TTL (count a hit); otherwise call(),
        #         store (answer, now) and count a miss
        raise NotImplementedError


def time_to_first_token(stream: Iterable[str], clock: Callable[[], float] = time.perf_counter) -> tuple[float, float, str]:
    """Consume a text stream; return (seconds to first chunk, total seconds, full text)."""
    # TODO 4: record the time of the first non-empty chunk and the total time; join the text
    raise NotImplementedError
