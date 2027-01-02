# Lab 15.5: Reliable structured outputs and idempotent tools

Companion code for lesson 15.5 of *The Applied AI Book*.

**Target:** all 7 offline tests pass; then, live, 10 of 10 invoices valid against the schema, at
most 0.3 repairs per invoice on average, and every field right on at least 9 of 10.

## Steps
1. Fill in TODO 1 to TODO 4 in `starter/reliable.py`; run `pytest lab-15-5-structured-outputs/tests -q`.
2. With `ANTHROPIC_API_KEY` set: `python lab-15-5-structured-outputs/run_live.py`.
3. Read every DIFF line: is it the model, the schema, or the label? Change one thing, re-run.
4. Compare with `solution/reliable.py` last.
