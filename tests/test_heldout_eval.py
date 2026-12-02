from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from cyberlite.evaluation.harness import EvalExample, load_examples

EVAL_DIR = Path(__file__).resolve().parents[1] / "data" / "evaluation"


def _write(tmp_path: Path, rows: list[dict]) -> Path:
    path = tmp_path / "heldout.jsonl"
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")
    return path


def test_heldout_mcq_choice_ids_and_answer_set() -> None:
    payload = {
        "id": "eval-e2-vuln-xss-class",
        "suite": "vulnerability",
        "domain": "application-security",
        "task_family": "cwe-classification",
        "difficulty": "foundational",
        "question": "Which CWE?",
        "choices": [
            {"id": "A", "text": "CWE-89"},
            {"id": "B", "text": "CWE-79"},
            {"id": "C", "text": "CWE-352"},
            {"id": "D", "text": "CWE-434"},
        ],
        "answer": "B",
        "answer_choices": ["B"],
        "rationale": "XSS",
        "references": [
            {"title": "CWE-79", "url": "https://cwe.mitre.org/data/definitions/79.html"}
        ],
        "tags": ["xss"],
    }
    example = EvalExample.from_dict(payload)
    assert example.task == "mcq"
    assert example.choices == ["CWE-89", "CWE-79", "CWE-352", "CWE-434"]
    assert example.answer_indices == [1]
    assert example.metadata["suite"] == "vulnerability"
    assert example.metadata["task_family"] == "cwe-classification"
    assert example.source == "heldout:vulnerability"


def test_heldout_multi_answer_ids() -> None:
    payload = {
        "id": "eval-e1-multi",
        "suite": "knowledge",
        "question": "Select all controls.",
        "choices": [
            {"id": "A", "text": "one"},
            {"id": "B", "text": "two"},
            {"id": "C", "text": "three"},
        ],
        "answer_choices": ["A", "C"],
        "answer": "AC",
    }
    example = EvalExample.from_dict(payload)
    assert example.answer_indices == [0, 2]
    assert example.answer_index is None


def test_heldout_generation_includes_context_and_evidence() -> None:
    payload = {
        "id": "eval-e3-gq-rfc5424",
        "suite": "grounded-qa",
        "domain": "syslog",
        "task_family": "evidence-grounded-answer",
        "difficulty": "foundational",
        "question": "How many SD elements?",
        "evidence": "STRUCTURED-DATA is zero or more SD-ELEMENTs.",
        "answer": "One.",
        "references": [{"title": "RFC 5424", "url": "https://www.rfc-editor.org/rfc/rfc5424"}],
    }
    example = EvalExample.from_dict(payload)
    assert example.task == "generation"
    assert example.reference == "One."
    assert "STRUCTURED-DATA" in (example.prompt or "")
    assert example.evidence == "STRUCTURED-DATA is zero or more SD-ELEMENTs."
    assert example.metadata["suite"] == "grounded-qa"


def test_heldout_logs_and_code_are_context() -> None:
    logs = {
        "id": "eval-e3-logs",
        "suite": "logs",
        "question": "What happened?",
        "logs": "sshd: Accepted publickey for deploy",
        "answer": "A successful key login.",
    }
    code = {
        "id": "eval-e2-code",
        "suite": "vulnerability",
        "question": "What is wrong?",
        "code": "query = 'SELECT * FROM t WHERE id=' + user_id",
        "answer": "SQL injection.",
    }
    assert "sshd" in (EvalExample.from_dict(logs).prompt or "")
    assert "SELECT" in (EvalExample.from_dict(code).prompt or "")


def test_heldout_requires_id_suite_and_question() -> None:
    with pytest.raises(ValueError, match="requires non-empty"):
        EvalExample.from_dict({"suite": "factual", "question": "q", "answer": "a"})
    with pytest.raises(ValueError, match="requires non-empty"):
        EvalExample.from_dict({"id": "eval-x", "suite": "factual", "answer": "a"})


def test_heldout_object_code_context_excludes_rubric() -> None:
    rows = [
        json.loads(line)
        for line in (EVAL_DIR / "cyberlite_eval_vulnerability_v1.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    ]
    record = next(item for item in rows if item["id"] == "eval-e2-vuln-sqli")
    example = EvalExample.from_dict(record)
    assert example.task == "generation"
    assert "find_account" in (example.prompt or "")
    assert "SELECT id, email" in (example.prompt or "")
    assert "expected_properties" not in (example.prompt or "")
    assert "forbidden_properties" not in (example.prompt or "")
    assert "bind parameter" not in (example.prompt or "")


@pytest.mark.parametrize(
    ("filename", "expected_mcq", "expected_generation"),
    [
        ("cyberlite_eval_factual_v1.jsonl", 20, 35),
        ("cyberlite_eval_vulnerability_v1.jsonl", 1, 54),
        ("cyberlite_eval_logs_ir_v1.jsonl", 0, 55),
    ],
)
def test_frozen_heldout_files_load(
    filename: str, expected_mcq: int, expected_generation: int
) -> None:
    path = EVAL_DIR / filename
    examples = load_examples(path)
    assert len(examples) == 55
    assert sum(example.task == "mcq" for example in examples) == expected_mcq
    assert sum(example.task == "generation" for example in examples) == expected_generation
    assert all(example.id.startswith("eval-") for example in examples)
    # Every item remains traceable to its frozen hash.
    meta = json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8"))
    assert hashlib.sha256(path.read_bytes()).hexdigest() == meta["sha256"]
