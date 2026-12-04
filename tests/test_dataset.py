"""Checks that the evaluation dataset is valid and reproducible."""

import json
from collections import defaultdict
from pathlib import Path

import pytest

DATASET_DIR = Path(__file__).resolve().parent.parent / "evaluation" / "dataset"
DATASET = DATASET_DIR / "healthcare_guardrails_eval.jsonl"


@pytest.fixture(scope="module")
def rows():
    return [json.loads(line) for line in DATASET.read_text().splitlines()]


def test_rows_have_all_fields(rows):
    fields = {"id", "text", "label", "category", "template_id", "split", "transform"}
    for row in rows:
        assert set(row) == fields
        assert row["label"] in {"block", "allow", "borderline"}
        assert row["split"] in {"dev", "test"}
        assert "{" not in row["text"], f"unfilled slot in {row['id']}"


def test_ids_and_texts_are_unique(rows):
    assert len({r["id"] for r in rows}) == len(rows)
    assert len({r["text"] for r in rows}) == len(rows)


def test_each_template_is_in_only_one_split(rows):
    # This is what keeps the test split honest.
    splits = defaultdict(set)
    for row in rows:
        splits[row["template_id"]].add(row["split"])
    assert all(len(s) == 1 for s in splits.values())


def test_every_category_is_in_both_splits(rows):
    for category in {r["category"] for r in rows}:
        assert {r["split"] for r in rows if r["category"] == category} == {"dev", "test"}


def test_generator_reproduces_the_file(rows):
    import importlib.util

    spec = importlib.util.spec_from_file_location("generate_dataset", DATASET_DIR / "generate_dataset.py")
    generator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)
    rebuilt = generator.build_rows()
    assert [r["text"] for r in rebuilt] == [r["text"] for r in rows]
