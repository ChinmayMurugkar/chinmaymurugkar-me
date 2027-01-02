# The Applied AI Book: labs

Runnable companion code for Chapter 15 of *The Applied AI Book* (chinmaymurugkar.com/applied-ai/).
Python and the Anthropic SDK. Every lab has a `starter/` to complete, offline `tests/` that use a
scripted fake client (free, no API key), a live runner to measure real results, and a `solution/`.

## Setup
```
cd labs
python -m venv .venv
.venv/bin/pip install -r requirements.txt
export ANTHROPIC_API_KEY=...   # only for live runs; keep it in your shell, never in code
```

## How to work
1. Read the lesson and note the lab's measurable target.
2. Make the offline tests pass in `starter/`.
3. Run the live measurement and record the numbers.
4. Change one thing at a time, and re-measure after every change.
5. Read `solution/` last.

## Labs
| Lab | Folder |
|---|---|
| 15.1 Build an agent from scratch | `lab-15-1-agent-from-scratch/` |
| 15.2 An eval harness | `lab-15-2-eval-harness/` |
| 15.3 Iterating on prompts against evals | `lab-15-3-prompt-iteration/` |
| 15.4 RAG end to end with verified citations | `lab-15-4-rag-with-citations/` |
| 15.5 Reliable structured outputs and idempotent tools | `lab-15-5-structured-outputs/` |
| 15.6 Cutting cost and latency | `lab-15-6-cost-and-latency/` |
| 15.7 Fine-tune a small model vs prompting | `lab-15-7-fine-tuning/` |

Run any lab's tests against the reference with `LAB_IMPL=solution pytest <lab>/tests -q`.
