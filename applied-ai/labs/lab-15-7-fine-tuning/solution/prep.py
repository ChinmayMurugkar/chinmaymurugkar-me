"""Lab 15.7 reference solution: data preparation and the cost comparison for a fine-tune.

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
    out = []
    for r in rows:
        target = json.dumps({"category": r["expected"]["category"], "priority": r["expected"]["priority"]})
        out.append({"messages": [{"role": "system", "content": SYSTEM},
                                 {"role": "user", "content": r["input"]},
                                 {"role": "assistant", "content": target}]})
    return out


def split_and_guard(rows: list[dict], holdout_texts: list[str], dev_share: float = 0.1) -> tuple[list[dict], list[dict], int]:
    """Drop any row whose normalised text matches a holdout ticket, de-duplicate, then split by a
    hash of the text so the same ticket always lands on the same side. Returns (train, dev, dropped)."""
    banned = {normalise(t) for t in holdout_texts}
    seen, kept, dropped = set(), [], 0
    for r in rows:
        key = normalise(r["input"])
        if key in banned or key in seen:
            dropped += 1
            continue
        seen.add(key)
        kept.append(r)
    train, dev = [], []
    for r in kept:
        bucket = int(hashlib.sha1(normalise(r["input"]).encode()).hexdigest(), 16) % 1000
        (dev if bucket < dev_share * 1000 else train).append(r)
    return train, dev, dropped


def cost_per_1k(*, api_in_per_m: float, api_out_per_m: float, tokens_in: int, tokens_out: int,
                gpu_per_hour: float, requests_per_second: float, utilisation: float) -> dict:
    """Cost of 1,000 requests via an API versus a self-hosted GPU kept busy `utilisation` of the time."""
    api = 1000 * (tokens_in * api_in_per_m + tokens_out * api_out_per_m) / 1e6
    effective_rps = requests_per_second * utilisation
    gpu = gpu_per_hour / (effective_rps * 3600) * 1000
    return {"api": round(api, 4), "self_hosted": round(gpu, 4), "cheaper": "self_hosted" if gpu < api else "api"}
