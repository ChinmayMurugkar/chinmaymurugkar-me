# Lab 15.2: An eval harness

Companion code for lesson 15.2 of *The Applied AI Book*.

**Target:** all 5 offline tests pass; then a saved live report for the baseline triage prompt (v1)
with pass@1, pass^3, cost and the top three failure reasons, overall and for each of four slices.

## Steps
1. Fill in TODO 1 to TODO 9 in `starter/harness.py`.
2. `pytest lab-15-2-eval-harness/tests -q` (free, offline).
3. With `ANTHROPIC_API_KEY` set: `python lab-15-2-eval-harness/run_live.py`, then `JUDGE=1 ...`.
4. Read the failing cases by hand and write one note per failure (lesson 10.2).
5. Keep `report_v1.json`: lab 15.3 starts from it.

The system under test is `../common/triage.py`; the golden set is `../common/golden_triage.jsonl`.
