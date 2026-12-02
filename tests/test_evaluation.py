from __future__ import annotations

import json
from pathlib import Path

import pytest
from cyberlite.evaluation.harness import (
    EvalExample,
    EvaluationHarness,
    build_prompt,
    load_examples,
    parse_classification,
)
from cyberlite.inference.engine import CompletionResult


class FakeEngine:
    model_id = "fake-cyberlite"

    def info(self):
        return {"model_id": self.model_id, "parameters": 800_000_000, "device": "cpu"}

    def chat(self, messages, settings=None):
        prompt = messages[-1]["content"]
        if "Valid labels:" in prompt:
            if "concatenates" in prompt:
                answer = "vulnerable"
            else:
                answer = "benign"
        elif "Choices:" in prompt:
            answer = "A"
        else:
            answer = "Parameterized queries separate code from data."
        return CompletionResult(answer, 12, 4, 0.01, 400.0, model_id="fake")

    def complete(self, prompt, settings=None):
        return self.chat([{"role": "user", "content": prompt}], settings)


def _example_file(tmp_path: Path) -> Path:
    rows = [
        {
            "id": "m1",
            "task": "mcq",
            "question": "Best primary defense for SQL injection?",
            "choices": ["Parameterized queries", "Longer passwords"],
            "answer": "A",
        },
        {
            "id": "c1",
            "task": "classification",
            "text": "The code concatenates input into a SQL string.",
            "label": "vulnerable",
            "labels": ["benign", "vulnerable"],
        },
        {
            "id": "c2",
            "task": "classification",
            "text": "The code uses a fixed root and canonical path checks.",
            "label": "benign",
            "labels": ["benign", "vulnerable"],
        },
        {
            "id": "g1",
            "task": "generation",
            "prompt": "Why parameterized queries?",
            "reference": "Parameterized queries separate code from data.",
            "evidence": "Parameterized queries separate code from data.",
        },
    ]
    path = tmp_path / "eval.jsonl"
    with path.open("w") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    return path


def test_load_examples_validates_and_parses(tmp_path: Path) -> None:
    examples = load_examples(_example_file(tmp_path))
    assert len(examples) == 4
    assert examples[0].answer_index == 0
    assert examples[1].labels == ["benign", "vulnerable"]


def test_load_examples_rejects_duplicate_ids(tmp_path: Path) -> None:
    path = tmp_path / "dup.jsonl"
    row = {
        "id": "x",
        "task": "mcq",
        "question": "q",
        "choices": ["a", "b"],
        "answer": 0,
    }
    path.write_text(json.dumps(row) + "\n" + json.dumps(row) + "\n")
    with pytest.raises(ValueError, match="duplicate id"):
        load_examples(path)


def test_load_examples_multi_select(tmp_path: Path) -> None:
    rows = [
        {
            "id": "m1",
            "task": "mcq",
            "question": "Which apply?",
            "choices": ["a", "b", "c", "d"],
            "answer": "AC",
        },
        {
            "id": "m2",
            "task": "mcq",
            "question": "Which apply?",
            "choices": ["a", "b", "c", "d"],
            "answer": ["A", "C"],
        },
    ]
    path = tmp_path / "multi.jsonl"
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    examples = load_examples(path)
    assert examples[0].answer_indices == [0, 2]
    assert examples[0].answer_index is None
    assert examples[1].answer_indices == [0, 2]


def test_multi_answer_scoring() -> None:
    example = EvalExample(
        id="m1",
        task="mcq",
        question="q",
        choices=["a", "b", "c", "d"],
        answer_indices=[0, 2],
    )
    harness = EvaluationHarness(FakeEngine(), [example])
    assert harness._score(example, "AC")["correct"] is True
    assert harness._score(example, "CA")["correct"] is True
    assert harness._score(example, "A")["correct"] is False
    assert harness._score(example, "no idea")["invalid"] is True


def test_seceval_protocol_prompt() -> None:
    from cyberlite.evaluation.harness import _messages

    example = EvalExample(
        id="s1",
        task="mcq",
        question="Which is correct?",
        choices=["one", "two", "three", "four"],
        answer_indices=[1],
    )
    messages = _messages(example, "seceval")
    assert messages[0]["role"] == "system"
    assert "respond with the letters ABCD only" in messages[0]["content"]
    assert messages[1]["role"] == "user"
    assert messages[2] == {"role": "assistant", "content": "Answer: ABC"}
    assert "A: one B: two C: three D: four" in messages[-1]["content"]


def test_grouped_mcq_summary() -> None:
    examples = [
        EvalExample(
            id="g1",
            task="mcq",
            question="q",
            choices=["a", "b"],
            answer_indices=[0],
            metadata={"topics": ["WebSecurity"]},
        ),
        EvalExample(
            id="g2",
            task="mcq",
            question="q",
            choices=["a", "b"],
            answer_indices=[0],
            metadata={"topics": ["WebSecurity", "Vulnerability"]},
        ),
    ]
    harness = EvaluationHarness(FakeEngine(), examples, seed=1, group_by="topics")
    summary = harness.run()
    assert summary["groups"]["WebSecurity"]["examples"] == 2
    assert summary["groups"]["Vulnerability"]["examples"] == 1
    assert summary["groups"]["WebSecurity"]["accuracy"] == 1.0
    assert summary["metrics"]["mcq"]["by_answer_count"]["single_answer"]["examples"] == 2


def test_build_prompt_contains_choices() -> None:
    example = EvalExample(
        id="x",
        task="mcq",
        question="q",
        choices=["a", "b"],
        answer_index=0,
    )
    prompt = build_prompt(example)
    assert "A. a" in prompt
    assert "only the letter" in prompt


def test_parse_classification() -> None:
    labels = ["benign", "vulnerable"]
    assert parse_classification("vulnerable", labels) == "vulnerable"
    assert parse_classification("Label: benign", labels) == "benign"


def test_resume_skips_completed_predictions(tmp_path: Path) -> None:
    class CountingEngine(FakeEngine):
        def __init__(self) -> None:
            self.calls = 0

        def chat(self, messages, settings=None):
            self.calls += 1
            return super().chat(messages, settings)

    rows = [
        {
            "id": f"m{index}",
            "task": "mcq",
            "question": f"Question {index}?",
            "choices": ["a", "b"],
            "answer": "A",
        }
        for index in range(3)
    ]
    path = tmp_path / "eval.jsonl"
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    examples = load_examples(path)
    out = tmp_path / "out"
    first_engine = CountingEngine()
    first = EvaluationHarness(first_engine, examples[:1], resume_path=out / "predictions.jsonl")
    first.run()
    assert first_engine.calls == 1
    second_engine = CountingEngine()
    second = EvaluationHarness(second_engine, examples, resume_path=out / "predictions.jsonl")
    summary = second.run()
    assert second_engine.calls == 2
    assert summary["run"]["resumed_predictions"] == 1
    assert summary["run"]["generated_predictions"] == 2
    assert summary["metrics"]["mcq"]["examples"] == 3
    assert len((out / "predictions.jsonl").read_text().splitlines()) == 3


def test_resume_ignores_partial_final_line(tmp_path: Path) -> None:
    path = tmp_path / "predictions.jsonl"
    completed = {
        "id": "m0",
        "task": "mcq",
        "source": "local",
        "output": "A",
        "score": {
            "predicted_indices": [0],
            "predicted": "A",
            "correct": True,
            "invalid": False,
            "answer_count": 1,
        },
        "latency_seconds": 0.1,
        "completion_tokens": 1,
    }
    path.write_text(json.dumps(completed) + "\n{")
    examples = [
        EvalExample(
            id=index,
            task="mcq",
            question="q",
            choices=["a", "b"],
            answer_indices=[0],
        )
        for index in ("m0", "m1")
    ]
    harness = EvaluationHarness(FakeEngine(), examples, resume_path=path)
    summary = harness.run()
    assert summary["run"]["resumed_predictions"] == 1
    assert summary["run"]["generated_predictions"] == 1
    assert len(path.read_text().splitlines()) == 2


def test_harness_end_to_end(tmp_path: Path) -> None:
    examples = load_examples(_example_file(tmp_path))
    harness = EvaluationHarness(FakeEngine(), examples, seed=1, prompt_style="chat")
    summary = harness.run()
    assert summary["metrics"]["mcq"]["accuracy"] == 1.0
    assert summary["metrics"]["classification"]["accuracy"] == 1.0
    assert summary["metrics"]["classification"]["false_positive_rate"] == 0.0
    assert summary["metrics"]["generation"]["exact_match"] == 1.0
    assert summary["metrics"]["generation"]["execution_claim_rate"] == 0.0
    assert "unsupported_token_rate_proxy" in summary["metrics"]["generation"]
    assert summary["operational"]["generated_tokens"] > 0
    assert summary["reproducibility"]["packages"]
    assert summary["run_sha256"]


def test_harness_dry_run_does_not_load_model(tmp_path: Path) -> None:
    examples = load_examples(_example_file(tmp_path))
    assert all(example.task for example in examples)
