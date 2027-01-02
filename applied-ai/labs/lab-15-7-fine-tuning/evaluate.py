"""Score the fine-tuned adapter and a prompted API model on the same golden set (category + priority).

Serve the adapter first, for example:
    vllm serve Qwen/Qwen3-1.7B --enable-lora --lora-modules triage=lab-15-7-fine-tuning/out/triage-lora
Then:
    export ANTHROPIC_API_KEY=...          # in your shell, never in code
    python lab-15-7-fine-tuning/evaluate.py

Target: the fine-tuned model matches or beats prompted Claude Haiku (with the best prompt from lab 15.3)
on category + priority accuracy, at lower cost per 1,000 requests at your stated volume (prep.cost_per_1k),
with p50 latency reported for both.
"""
import json
import pathlib
import statistics
import sys
import time

import anthropic
from openai import OpenAI

LAB = pathlib.Path(__file__).resolve().parent
cases = [json.loads(l) for l in open(LAB.parent / "common" / "golden_triage.jsonl")]
SYSTEM = "Classify the support ticket. Return only JSON with keys category and priority."
local = OpenAI(base_url="http://localhost:8000/v1", api_key="not-needed")   # vLLM's OpenAI-compatible server
claude = anthropic.Anthropic()


def score(name, ask):
    right, lat = 0, []
    for c in cases:
        t0 = time.perf_counter()
        raw = ask(c["input"])
        lat.append(time.perf_counter() - t0)
        try:
            out = json.loads(raw[raw.find("{"): raw.rfind("}") + 1])
            right += out.get("category") == c["expected"]["category"] and out.get("priority") == c["expected"]["priority"]
        except ValueError:
            pass
    print(f"{name:22} accuracy {right}/{len(cases)}  p50 latency {statistics.median(lat):.2f}s")


score("fine-tuned (vLLM)", lambda t: local.chat.completions.create(
    model="triage", max_tokens=40, messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": t}]
).choices[0].message.content)
score("prompted Claude Haiku", lambda t: "".join(b.text for b in claude.messages.create(
    model="claude-haiku-5-5", max_tokens=60, system=SYSTEM, messages=[{"role": "user", "content": t}]).content if b.type == "text"))
