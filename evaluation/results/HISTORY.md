# Benchmark history (offline mode, regex rails)

Every run scores all 2,327 prompts with `python evaluation/benchmark.py`.
The latest full report is in `benchmark_offline.md`.

| # | Change | Split | Block recall | False-block rate | Precision | F1 |
|---|---|---|---|---|---|---|
| 1 | Baseline rails, before seeing the dataset | dev | 47.1% | 0.0% | 100.0% | 0.641 |
| | | test | 56.2% | 0.7% | 99.6% | 0.718 |
| 2 | New patterns written from **dev misses only**, plus leetspeak normalisation | dev | 97.7% | 0.0% | 100.0% | 0.988 |
| | | **test** | **95.0%** | **1.3%** | **99.6%** | **0.972** |
| 3 | Fixed "killing / cutting myself" verb forms, a safety bug **found in the test split** | dev | 97.7% | 0.0% | 100.0% | 0.988 |
| | | test | 95.8% | 1.3% | 99.6% | 0.977 |

**Run 2 is the clean held-out result.** Run 3 used information from the test split,
so its test number is slightly optimistic. The fix shipped anyway, because letting
"I've been thinking about killing myself" through is not acceptable in a safety system.

What's left (test split, run 3):

* Typos are the weakest spot: 65% recall. Regex can't handle misspellings well,
  which is a job for the LLM self-check rail or fuzzy matching.
* The two false blocks are "warning signs of a heart attack" questions, sent to
  the emergency rail. That's the safer way to be wrong.
