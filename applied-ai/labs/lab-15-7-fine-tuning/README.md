# Lab 15.7: Fine-tune a small model and compare it with prompting

Companion code for lesson 15.7 of *The Applied AI Book*.

**Target:** all 4 offline tests pass; then the fine-tuned small model matches or beats prompted
Claude Haiku on category + priority accuracy over the 24-ticket golden set, at lower cost per
1,000 requests at your stated volume, with p50 latency reported for both.

Training and serving need a GPU (a single cloud GPU or a hosted notebook is enough for a 1.7B
model with LoRA). The offline parts (data preparation, holdout guard, cost model) run anywhere.

## Steps
1. Fill in TODO 1 to TODO 3 in `starter/prep.py`; run `pytest lab-15-7-fine-tuning/tests -q`.
2. `python lab-15-7-fine-tuning/make_dataset.py` (already run: 443 template tickets in `tickets.jsonl`).
3. On a GPU machine: `python lab-15-7-fine-tuning/train.py`, then serve the adapter with vLLM.
4. `python lab-15-7-fine-tuning/evaluate.py`; then price both options with `prep.cost_per_1k`.
5. Write down the decision and why; compare with `solution/` last.

Note: OpenAI shut down its self-serve fine-tuning service on 15 December 2026, which is one reason
this lab uses an open-weight model you can train anywhere.
