# Lab 15.6: Cutting cost and latency, measured before and after

Companion code for lesson 15.6 of *The Applied AI Book*.

**Target:** all 5 offline tests pass; then, live, versus the baseline, cut cost per question by at
least 60% and median time to first token by at least 50%, with no fewer correct answers.

## Steps
1. Fill in TODO 1 to TODO 4 in `starter/perf.py`; run `pytest lab-15-6-cost-and-latency/tests -q`.
2. `python lab-15-6-cost-and-latency/make_handbook.py` (already run; regenerates the long prefix).
3. With `ANTHROPIC_API_KEY` set: `python lab-15-6-cost-and-latency/run_live.py`. Run it twice.
4. Record each row. If a lever hurts correctness, fix or drop it (for example, tighten the router).
5. Compare with `solution/perf.py` last.
