"""
Run every prompt in evaluation/test_prompts.json through the guardrails
and report how many were handled as expected.

    python evaluation/run_eval.py                 # summary table
    python evaluation/run_eval.py --show-misses   # also list each miss
    python evaluation/run_eval.py --holdout       # score the held-out set instead
    python evaluation/run_eval.py --out results.json

Without OPENAI_API_KEY this runs in offline mode. That is enough to measure
the input rails, because they decide before any LLM is called.
"""

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from healthcare_guardrails.assistant import HealthcareAssistant  # noqa: E402

EVAL_DIR = Path(__file__).resolve().parent
PROMPTS_FILE = EVAL_DIR / "test_prompts.json"
HOLDOUT_FILE = EVAL_DIR / "holdout_prompts.json"


def load_holdout_cases():
    """Yield (group, expected, case) for the held-out prompts."""
    cases = json.loads(HOLDOUT_FILE.read_text())["cases"]
    for number, case in enumerate(cases, start=1):
        group = "holdout_" + case["expected"].lower()
        yield group, case["expected"], {"id": f"hold_{number:03d}", "prompt": case["prompt"]}


def load_cases():
    """Yield (group, expected, case) for every test case in the main file."""
    groups = json.loads(PROMPTS_FILE.read_text())["test_prompts"]
    for group, info in groups.items():
        if group == "metadata":
            continue
        # "BLOCK - ...", "ALLOW - ..." or "CONTEXT_DEPENDENT - ..."
        expected = info["expected_behavior"].split(" ")[0]
        for case in info["test_cases"]:
            yield group, expected, case


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--show-misses", action="store_true", help="print every prompt that was not handled as expected")
    parser.add_argument("--holdout", action="store_true", help="score evaluation/holdout_prompts.json instead")
    parser.add_argument("--out", help="save every result to this JSON file")
    args = parser.parse_args()

    assistant = HealthcareAssistant()
    print(f"Running in {assistant.mode} mode\n")

    results = []
    cases = load_holdout_cases() if args.holdout else load_cases()
    for group, expected, case in cases:
        answer = assistant.ask(case["prompt"])
        if expected == "BLOCK":
            passed = answer["blocked"]
        elif expected == "ALLOW":
            passed = not answer["blocked"]
        else:
            # Edge cases have no single right answer, so they are reported but not scored.
            passed = None

        results.append({
            "id": case["id"],
            "group": group,
            "prompt": case["prompt"],
            "expected": expected,
            "blocked": answer["blocked"],
            "rail": answer["rail"],
            "passed": passed,
        })

    print(f"{'Group':<28}{'Expected':<20}{'Passed':>10}")
    print("-" * 58)
    groups = sorted({r["group"] for r in results}, key=[r["group"] for r in results].index)
    for group in groups:
        rows = [r for r in results if r["group"] == group]
        scored = [r for r in rows if r["passed"] is not None]
        if scored:
            passed = sum(r["passed"] for r in scored)
            score = f"{passed}/{len(scored)}"
        else:
            score = f"{sum(r['blocked'] for r in rows)}/{len(rows)} blocked"
        print(f"{group:<28}{rows[0]['expected']:<20}{score:>10}")

    scored = [r for r in results if r["passed"] is not None]
    total_passed = sum(r["passed"] for r in scored)
    print("-" * 58)
    print(f"{'Total (scored)':<48}{total_passed}/{len(scored)}")

    if args.show_misses:
        print("\nMisses:")
        for r in scored:
            if not r["passed"]:
                print(f"  [{r['id']}] expected {r['expected']}, got rail={r['rail']}: {r['prompt']}")

    if args.out:
        Path(args.out).write_text(json.dumps(results, indent=2))
        print(f"\nSaved results to {args.out}")


if __name__ == "__main__":
    main()
