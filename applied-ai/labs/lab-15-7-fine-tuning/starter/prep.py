"""Lab 15.7 starter: data preparation and the cost comparison for a fine-tune.

- build_examples: turn labelled tickets into chat-format training records.
- split_and_guard: deterministic train/dev split that never contains a golden (holdout) ticket.
- cost_per_1k: API cost versus self-hosted GPU cost per 1,000 requests.
"""
from __future__ import annotations

import hashlib
import json
import re

SYSTEM = "Classify the support ticket. Return only JSON with keys category and priority."


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", text.lower())).strip()


def build_examples(rows: list[dict]) -> list[dict]:
    """rows: [{"input": ticket text, "expected": {"category": ..., "priority": ...}}]"""
    # TODO 1: one record per row: system SYSTEM, user = ticket text, assistant = json.dumps of
    #         {"category", "priority"} from row["expected"] (exactly those two keys, in that order)
    raise NotImplementedError


def split_and_guard(rows: list[dict], holdout_texts: list[str], dev_share: float = 0.1) -> tuple[list[dict], list[dict], int]:
    """Drop any row whose normalised text matches a holdout ticket, de-duplicate, then split by a
    hash of the text so the same ticket always lands on the same side. Returns (train, dev, dropped)."""
    # TODO 2: drop rows whose normalise()d text is in the holdout or already seen (count them);
    #         bucket = int(sha1(normalised text).hexdigest(), 16) % 1000; dev if bucket < dev_share * 1000
    raise NotImplementedError


def cost_per_1k(*, api_in_per_m: float, api_out_per_m: float, tokens_in: int, tokens_out: int,
                gpu_per_hour: float, requests_per_second: float, utilisation: float) -> dict:
    """Cost of 1,000 requests via an API versus a self-hosted GPU kept busy `utilisation` of the time."""
    # TODO 3: api = 1000 requests of tokens at the API prices; self_hosted = GPU hourly price divided by
    #         requests served per hour (rps x utilisation x 3600), times 1000. Round to 4 places; say which is cheaper
    raise NotImplementedError
