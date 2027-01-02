# Lab 15.1: Build an agent from scratch in 60 minutes

Companion code for lesson 15.1 of *The Applied AI Book*.

**Target:** all 9 offline tests pass, then at least 9 of 10 live tasks correct, with every run
ending in a clear status and the total cost printed.

## Steps
1. `python -m venv .venv && .venv/bin/pip install -r ../requirements.txt` (from the `labs/` folder).
2. Open `starter/agent.py` and fill in TODO 1 to TODO 9.
3. Run the offline tests (free, no API key): `pytest lab-15-1-agent-from-scratch/tests -q`.
4. Set `ANTHROPIC_API_KEY` in your shell, then run `python lab-15-1-agent-from-scratch/run_live.py`.
5. Write down correct tasks, total cost and steps. Change one thing, re-run, write them down again.
6. Only then compare with `solution/agent.py` (`LAB_IMPL=solution` runs it).

## What the tests check
Direct answers, tool round trips, parallel tool calls in one message, tool errors returned to the
model, unknown tools, the max-steps stop, the budget stop, no-progress detection and truncation.
