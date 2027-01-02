"""Measure cost and latency before and after each lever, with a quality check.

    export ANTHROPIC_API_KEY=...            # in your shell, never in code
    python lab-15-6-cost-and-latency/run_live.py

Target: versus the baseline, cut cost per question by at least 60% and median time to first token
by at least 50%, with no fewer correct answers. Run each configuration twice before believing it.
Prompt caching has a minimum prefix length that depends on the model (see Anthropic's prompt caching
docs); if the cache hit rate stays at 0%, lengthen the handbook in make_handbook.py.
"""
import importlib.util
import json
import os
import pathlib
import statistics
import sys

import anthropic

LAB = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("perf", LAB / os.environ.get("LAB_IMPL", "starter") / "perf.py")
p = importlib.util.module_from_spec(spec)
sys.modules["perf"] = p
spec.loader.exec_module(p)

client = anthropic.Anthropic()
HANDBOOK = (LAB / "handbook.md").read_text()
QUESTIONS = [json.loads(l) for l in open(LAB / "questions.jsonl")]


def ask(q, model, use_cache):
    system = [{"type": "text", "text": "Answer support questions from this handbook in one or two sentences.\n\n" + HANDBOOK}]
    if use_cache:
        system[0]["cache_control"] = {"type": "ephemeral"}
    with client.messages.stream(model=model, max_tokens=200, system=system,
                                messages=[{"role": "user", "content": q}]) as s:
        ttft, total, text = p.time_to_first_token(s.text_stream)
        u = s.get_final_message().usage
    usage = p.Usage(u.input_tokens, u.output_tokens, u.cache_read_input_tokens or 0, u.cache_creation_input_tokens or 0)
    return text, usage, ttft, total


def run(name, use_cache=False, use_router=False, use_response_cache=False):
    cache = p.ResponseCache()
    costs, ttfts, usages, correct = [], [], [], 0
    for item in QUESTIONS:
        model = p.route(item["q"]) if use_router else "claude-sonnet-5-5"
        if use_response_cache:
            hit_before = cache.hits
            result = {}
            answer = cache.get_or_call(item["q"], "v1", model, lambda: result.setdefault("r", ask(item["q"], model, use_cache))[0])
            if cache.hits > hit_before:
                costs.append(0.0); ttfts.append(0.0)
            else:
                _, u, ttft, _ = result["r"]; usages.append(u); costs.append(p.cost(model, u)); ttfts.append(ttft)
        else:
            answer, u, ttft, _ = ask(item["q"], model, use_cache)
            usages.append(u); costs.append(p.cost(model, u)); ttfts.append(ttft)
        correct += all(m.lower() in answer.lower() for m in item["must"])
    print(f"{name:28} cost/q ${sum(costs) / len(costs):.5f}  median TTFT {statistics.median(ttfts):.2f}s  "
          f"cache hit {p.cache_hit_rate(usages):.0%}  correct {correct}/{len(QUESTIONS)}")


run("1 baseline (Sonnet)")
run("2 + prompt caching", use_cache=True)
run("3 + routing", use_cache=True, use_router=True)
run("4 + response cache", use_cache=True, use_router=True, use_response_cache=True)
