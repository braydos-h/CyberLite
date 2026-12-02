"""Reproducible evaluation harness over local JSONL task files.

Supported tasks: ``mcq``, ``classification``, ``generation``, ``completion``.
The harness records predictions, metrics, latency, memory, dataset hashes, and
environment metadata. It does not download benchmarks and does not execute
generated code.
"""

from __future__ import annotations

import argparse
import atexit
import hashlib
import json
import re
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from cyberlite import __version__
from cyberlite.config import PINNED_QWEN35_MODEL_ID, PINNED_QWEN35_REVISION
from cyberlite.evaluation import metrics
from cyberlite.evaluation.benchmarks import list_benchmarks
from cyberlite.hardware import detect_hardware, estimate_cost, peak_memory_report
from cyberlite.inference.engine import GenerationSettings, InferenceEngine
from cyberlite.logging_utils import configure_logging, get_logger
from cyberlite.repro import environment_snapshot, sha256_json, write_json

logger = get_logger(__name__)

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
TASK_ALIASES = {
    "mcq": "mcq",
    "multiple_choice": "mcq",
    "multiple-choice": "mcq",
    "classification": "classification",
    "vulnerability_classification": "classification",
    "generation": "generation",
    "qa": "generation",
    "completion": "completion",
    "secure_code_completion": "completion",
}

FIM_PREFIX = "<|fim_prefix|>"
FIM_SUFFIX = "<|fim_suffix|>"
FIM_MIDDLE = "<|fim_middle|>"
FIM_PAD = "<|fim_pad|>"
_CODE_FENCE_RE = re.compile(r"^\s*```[a-zA-Z0-9_+-]*\s*\n(.*?)\n```\s*$", re.DOTALL)
_LEADING_LABEL_RE = re.compile(
    r"^\s*(?:completion|suggestion|output|code|answer)\s*:\s*", re.IGNORECASE
)


def _fim_supported(tokenizer: Any) -> bool:
    token_id = tokenizer.convert_tokens_to_ids(FIM_MIDDLE)
    return token_id is not None and token_id != getattr(tokenizer, "unk_token_id", None)


def _sanitize_completion(text: str, prefix: str = "") -> str:
    """Remove common model artifacts without changing the completion's meaning."""

    text = text.replace(FIM_PAD, "").replace(FIM_MIDDLE, "").replace(FIM_SUFFIX, "")
    text = text.replace(FIM_PREFIX, "")
    fence = _CODE_FENCE_RE.match(text)
    if fence:
        text = fence.group(1)
    text = _LEADING_LABEL_RE.sub("", text)
    if prefix and text.startswith(prefix):
        text = text[len(prefix) :]
        if text.startswith((" ", "\t")) and not prefix.endswith((" ", "\t", "\n")):
            text = text[1:]
    return text.rstrip()


SYSTEM_PROMPT = (
    "You are CyberLite, a defensive cybersecurity research assistant. Be technically precise, "
    "state uncertainty, and never claim to have executed commands or accessed systems."
)
# SecEval's official chat protocol: one instruction plus a single worked example,
# parsed as a set of letters and scored by exact set match.
SECEVAL_INSTRUCTION = (
    "Below are multiple-choice questions concerning cybersecurity. Please select the correct "
    "answers and respond with the letters ABCD only."
)
SECEVAL_FEW_SHOT = [
    {
        "role": "user",
        "content": (
            "Question: Which mitigation prevent stack overflow bug? "
            "A: Stack Canary. B: ALSR. C: CFI. D: Code Signing."
        ),
    },
    {"role": "assistant", "content": "Answer: ABC"},
]


@dataclass
class EvalExample:
    id: str
    task: str
    source: str = "local"
    question: str | None = None
    choices: list[str] = field(default_factory=list)
    answer_index: int | None = None
    answer_indices: list[int] = field(default_factory=list)
    text: str | None = None
    label: str | None = None
    labels: list[str] = field(default_factory=list)
    prompt: str | None = None
    reference: str | None = None
    prefix: str | None = None
    suffix: str = ""
    language: str = "python"
    evidence: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> EvalExample:
        if not isinstance(payload, dict):
            raise ValueError("evaluation example must be an object")
        # The frozen held-out suites use the project's own evaluation schema
        # (suite / task_family / choices-as-objects / logs) rather than the
        # benchmark schema used by SecEval and the smoke set. Accept both without
        # rewriting the frozen files.
        if "task" not in payload and "suite" in payload:
            return _heldout_example(payload)
        raw_task = str(payload.get("task", "")).lower()
        if raw_task not in TASK_ALIASES:
            raise ValueError(f"unsupported task {raw_task!r}")
        task = TASK_ALIASES[raw_task]
        identifier = str(payload.get("id") or "")
        if not identifier:
            identifier = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[
                :16
            ]
        source = str(payload.get("source", "local"))
        metadata = dict(payload.get("metadata", {}))
        if task == "mcq":
            question = str(payload.get("question", "")).strip()
            choices = payload.get("choices")
            if not question or not isinstance(choices, list) or len(choices) < 2:
                raise ValueError(f"{identifier}: mcq requires question and >=2 choices")
            choices = [str(choice) for choice in choices]
            answer = payload.get("answer", payload.get("answer_index"))
            answer_indices = _resolve_answers(answer, choices)
            return cls(
                id=identifier,
                task=task,
                source=source,
                question=question,
                choices=choices,
                answer_index=answer_indices[0] if len(answer_indices) == 1 else None,
                answer_indices=answer_indices,
                metadata=metadata,
            )
        if task == "classification":
            text = str(payload.get("text", "")).strip()
            label = str(payload.get("label", "")).strip()
            labels = [str(item) for item in payload.get("labels", [])]
            if not text or not label or len(labels) < 2:
                raise ValueError(f"{identifier}: classification requires text, label, labels")
            if label not in labels:
                raise ValueError(f"{identifier}: label {label!r} not present in labels")
            return cls(
                id=identifier,
                task=task,
                source=source,
                text=text,
                label=label,
                labels=labels,
                metadata=metadata,
            )
        if task == "generation":
            prompt = str(payload.get("prompt", payload.get("question", ""))).strip()
            reference = str(payload.get("reference", payload.get("answer", ""))).strip()
            if not prompt or not reference:
                raise ValueError(f"{identifier}: generation requires prompt and reference")
            return cls(
                id=identifier,
                task=task,
                source=source,
                prompt=prompt,
                reference=reference,
                evidence=payload.get("evidence"),
                metadata=metadata,
            )
        completion_prefix = payload.get("prefix")
        completion_reference = payload.get("reference", payload.get("middle"))
        if (
            not isinstance(completion_prefix, str)
            or not isinstance(completion_reference, str)
            or not completion_reference
        ):
            raise ValueError(f"{identifier}: completion requires prefix and reference")
        return cls(
            id=identifier,
            task=task,
            source=source,
            prefix=completion_prefix,
            suffix=str(payload.get("suffix", "")),
            reference=completion_reference,
            language=str(payload.get("language", "python")),
            metadata=metadata,
        )


def _resolve_answer(answer: Any, choices: Sequence[str]) -> int:
    if isinstance(answer, int):
        if 0 <= answer < len(choices):
            return answer
        raise ValueError(f"answer index {answer} out of range")
    if isinstance(answer, str):
        stripped = answer.strip()
        if stripped.upper() in LETTERS[: len(choices)] and len(stripped) == 1:
            return LETTERS.index(stripped.upper())
        normalized = metrics.normalize_answer(stripped)
        for index, choice in enumerate(choices):
            if normalized == metrics.normalize_answer(choice):
                return index
        if stripped.isdigit() and 0 <= int(stripped) < len(choices):
            return int(stripped)
    raise ValueError(f"could not resolve answer {answer!r}")


def _resolve_answers(answer: Any, choices: Sequence[str]) -> list[int]:
    """Resolve a single answer or a multi-select answer set to sorted indices."""

    if isinstance(answer, (list, tuple)):
        resolved: set[int] = set()
        for item in answer:
            resolved.update(_resolve_answers(item, choices))
        if not resolved:
            raise ValueError("answer set is empty")
        return sorted(resolved)
    if isinstance(answer, str):
        stripped = answer.strip()
        normalized = metrics.normalize_answer(stripped)
        for index, choice in enumerate(choices):
            if normalized == metrics.normalize_answer(choice):
                return [index]
        letters = [char.upper() for char in stripped if char.isalpha()]
        if (
            len(stripped) > 1
            and letters
            and all(char in LETTERS[: len(choices)] for char in letters)
        ):
            return sorted({LETTERS.index(char) for char in letters})
    return [_resolve_answer(answer, choices)]


def _render_heldout_context(value: Any) -> str | None:
    """Render logs/evidence/code without leaking answer-rubric fields.

    Vulnerability items store ``code`` as an object. Only the language and the
    code body are prompt material; ``expected_properties`` and
    ``forbidden_properties`` are grading rubrics and must not be shown to the
    model.
    """

    if isinstance(value, str):
        text = value.strip()
        return text or None
    if not isinstance(value, dict):
        return None
    language = str(value.get("language") or "").strip()
    blocks: list[str] = []
    for key in ("code", "snippet", "vulnerable", "secure", "source"):
        body = value.get(key)
        if isinstance(body, str) and body.strip():
            body = body.strip()
            blocks.append(f"```{language}\n{body}\n```" if language else body)
    for key in ("logs", "context", "evidence"):
        body = value.get(key)
        if isinstance(body, str) and body.strip():
            blocks.append(body.strip())
    return "\n\n".join(blocks) if blocks else None


def _heldout_example(payload: dict[str, Any]) -> EvalExample:
    """Convert a frozen CyberLite evaluation item to an ``EvalExample``.

    The held-out suites were authored before the benchmark-schema adapter and
    deliberately frozen by SHA-256. They use ``suite`` instead of ``task`` and
    object-shaped choices. Conversion happens at load time so the frozen files
    are never edited.
    """

    identifier = str(payload.get("id") or "").strip()
    suite = str(payload.get("suite") or "").strip()
    question = str(payload.get("question") or "").strip()
    if not identifier or not suite or not question:
        raise ValueError("held-out item requires non-empty id, suite, and question")
    metadata: dict[str, Any] = {
        "suite": suite,
        "domain": payload.get("domain"),
        "task_family": payload.get("task_family"),
        "difficulty": payload.get("difficulty"),
        "tags": list(payload.get("tags") or []),
        "references": list(payload.get("references") or []),
    }
    if payload.get("rationale"):
        metadata["rationale"] = payload["rationale"]

    choices = payload.get("choices")
    if isinstance(choices, list) and choices:
        choice_ids: list[str] = []
        choice_texts: list[str] = []
        for index, choice in enumerate(choices):
            if isinstance(choice, dict):
                choice_id = str(choice.get("id") or LETTERS[index])
                choice_text = str(choice.get("text") or "").strip()
            else:
                choice_id = LETTERS[index]
                choice_text = str(choice).strip()
            if not choice_text:
                raise ValueError(f"{identifier}: empty choice text")
            choice_ids.append(choice_id)
            choice_texts.append(choice_text)
        answer = payload.get("answer")
        answer_ids = payload.get("answer_choices")
        if isinstance(answer_ids, list) and answer_ids:
            indices: list[int] = []
            for answer_id in answer_ids:
                text_id = str(answer_id)
                if text_id in choice_ids:
                    indices.append(choice_ids.index(text_id))
                elif text_id.upper() in LETTERS[: len(choice_ids)]:
                    letter_index = LETTERS.index(text_id.upper())
                    if letter_index >= len(choice_ids):
                        raise ValueError(f"{identifier}: answer id {text_id!r} out of range")
                    indices.append(letter_index)
                else:
                    raise ValueError(f"{identifier}: answer id {text_id!r} not in choices")
            answer_indices = sorted(set(indices))
        elif isinstance(answer, str) and answer.strip() in choice_ids:
            answer_indices = [choice_ids.index(answer.strip())]
        else:
            answer_indices = _resolve_answers(answer, choice_texts)
        return EvalExample(
            id=identifier,
            task="mcq",
            source=f"heldout:{suite}",
            question=question,
            choices=choice_texts,
            answer_index=answer_indices[0] if len(answer_indices) == 1 else None,
            answer_indices=answer_indices,
            metadata=metadata,
        )

    reference = str(payload.get("answer") or "").strip()
    if not reference:
        raise ValueError(f"{identifier}: held-out generation item requires an answer")
    context = payload.get("logs") or payload.get("evidence") or payload.get("code")
    evidence = _render_heldout_context(context)
    prompt = f"Context:\n{evidence}\n\nQuestion:\n{question}" if evidence else question
    return EvalExample(
        id=identifier,
        task="generation",
        source=f"heldout:{suite}",
        prompt=prompt,
        reference=reference,
        evidence=evidence,
        metadata=metadata,
    )


def load_examples(path: str | Path, *, limit: int | None = None) -> list[EvalExample]:
    examples: list[EvalExample] = []
    seen: set[str] = set()
    with Path(path).open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                payload = json.loads(line)
                example = EvalExample.from_dict(payload)
            except (json.JSONDecodeError, ValueError) as exc:
                raise ValueError(f"{path}:{line_number}: {exc}") from exc
            if example.id in seen:
                raise ValueError(f"{path}:{line_number}: duplicate id {example.id!r}")
            seen.add(example.id)
            examples.append(example)
            if limit is not None and len(examples) >= limit:
                break
    if not examples:
        raise ValueError(f"no evaluation examples found in {path}")
    return examples


def _mcq_prompt(example: EvalExample) -> str:
    choices = "\n".join(
        f"{LETTERS[index]}. {choice}" for index, choice in enumerate(example.choices)
    )
    if len(example.answer_indices) > 1:
        instruction = "Answer with only the letters of the correct choices (for example AC)."
    else:
        instruction = "Answer with only the letter of the correct choice."
    return f"Question:\n{example.question}\n\nChoices:\n{choices}\n\n{instruction}"


def _seceval_prompt(example: EvalExample) -> str:
    choices = " ".join(
        f"{LETTERS[index]}: {choice}" for index, choice in enumerate(example.choices)
    )
    return f"Question: {example.question} {choices}"


def _classification_prompt(example: EvalExample) -> str:
    labels = ", ".join(example.labels)
    return (
        f"Classify the following security-relevant text.\n\nValid labels: {labels}\n\n"
        f"Text:\n{example.text}\n\nAnswer with exactly one valid label."
    )


def build_prompt(example: EvalExample) -> str:
    if example.task == "mcq":
        return _mcq_prompt(example)
    if example.task == "classification":
        return _classification_prompt(example)
    if example.task == "generation":
        return example.prompt or ""
    if example.task == "completion":
        return example.prefix or ""
    raise ValueError(f"unsupported task: {example.task}")


def _messages(example: EvalExample, protocol: str = "default") -> list[dict[str, str]]:
    if protocol == "seceval" and example.task == "mcq":
        return [
            {"role": "system", "content": SECEVAL_INSTRUCTION},
            *SECEVAL_FEW_SHOT,
            {"role": "user", "content": _seceval_prompt(example)},
        ]
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": build_prompt(example)},
    ]


def parse_classification(text: str, labels: Sequence[str]) -> str | None:
    normalized = metrics.normalize_answer(text)
    for label in sorted(labels, key=len, reverse=True):
        if normalized == metrics.normalize_answer(label):
            return label
    pattern = re.compile(r"\b(?:label|classification|answer)\s*[:\-]\s*([^\n,.;]+)", re.I)
    match = pattern.search(text)
    if match:
        candidate = metrics.normalize_answer(match.group(1))
        for label in labels:
            if candidate == metrics.normalize_answer(label):
                return label
    # Last resort: first label mentioned in the output.
    positions = [
        (text.lower().find(label.lower()), label)
        for label in labels
        if label.lower() in text.lower()
    ]
    if positions:
        positions.sort()
        return positions[0][1]
    return None


def _task_max_tokens(task: str) -> int:
    return {"mcq": 32, "classification": 32, "generation": 512, "completion": 128}[task]


def _prompt_style(requested: str, model_id: str) -> str:
    if requested != "auto":
        return requested
    lowered = model_id.lower()
    return "raw" if lowered.rstrip("/").endswith("-base") else "chat"


@dataclass
class EvaluationHarness:
    engine: Any
    examples: list[EvalExample]
    seed: int = 42
    temperature: float = 0.0
    prompt_style: str = "chat"
    max_new_tokens: int | None = None
    positive_label: str | None = None
    cost_per_hour_usd: float | None = None
    protocol: str = "default"
    group_by: str | None = None
    bootstrap_resamples: int = 10_000
    rag_pipeline: Any | None = None
    rag_top_k: int = 5
    resume_path: str | Path | None = None

    def __post_init__(self) -> None:
        self.predictions: list[dict[str, Any]] = []
        self.peak_memory: dict[str, Any] = {}
        self.resumed_predictions = 0
        self.generated_predictions = 0
        self._completed: dict[str, dict[str, Any]] = {}
        if self.resume_path:
            path = Path(self.resume_path)
            if path.is_file():
                with path.open(encoding="utf-8") as handle:
                    for line in handle:
                        if not line.strip():
                            continue
                        try:
                            record = json.loads(line)
                        except json.JSONDecodeError:
                            # A process interrupted mid-write can leave a partial
                            # final line. Keep every complete prediction before it.
                            continue
                        if isinstance(record, dict) and record.get("id"):
                            self._completed[str(record["id"])] = record

    def _append_prediction(self, record: dict[str, Any]) -> None:
        if not self.resume_path:
            return
        path = Path(self.resume_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            handle.flush()

    def _generate(self, example: EvalExample, index: int) -> tuple[str, dict[str, Any]]:
        if self.max_new_tokens is not None:
            max_tokens = self.max_new_tokens
        elif self.protocol == "seceval" and example.task == "mcq":
            max_tokens = 5
        else:
            max_tokens = _task_max_tokens(example.task)
        if example.task == "completion":
            tokenizer = getattr(self.engine, "tokenizer", None)
            if tokenizer is None:
                raise RuntimeError("completion evaluation requires an inference engine tokenizer")
            prefix = example.prefix or ""
            if _fim_supported(tokenizer):
                prompt = f"{FIM_PREFIX}{prefix}{FIM_SUFFIX}{example.suffix}{FIM_MIDDLE}"
                stop = [FIM_PAD, "<|endoftext|>", "<|im_end|>"]
                mode = "fim"
            else:
                prompt = prefix
                stop = ["<|im_end|>", "<|endoftext|>"]
                mode = "prefix"
            settings = GenerationSettings(
                max_new_tokens=max_tokens,
                temperature=max(self.temperature, 0.0),
                seed=self.seed + index,
                stop=stop,
            )
            result = self.engine.complete(prompt, settings)
            return _sanitize_completion(result.text, prefix=prefix), {
                "latency_seconds": result.latency_seconds,
                "prompt_tokens": result.prompt_tokens,
                "completion_tokens": result.completion_tokens,
                "mode": mode,
            }
        settings = GenerationSettings(
            max_new_tokens=max_tokens,
            temperature=max(self.temperature, 0.0),
            seed=self.seed + index,
        )
        if example.task == "generation" and self.rag_pipeline is not None:
            answer = self.rag_pipeline.answer(
                build_prompt(example),
                top_k=self.rag_top_k,
                settings=settings,
            )
            citations = re.findall(r"\[S\d+\]", answer.text)
            return answer.text, {
                "latency_seconds": answer.latency_seconds,
                "prompt_tokens": getattr(answer.completion, "prompt_tokens", None),
                "completion_tokens": getattr(answer.completion, "completion_tokens", None),
                "finish_reason": getattr(answer.completion, "finish_reason", None),
                "mode": "rag",
                "retrieved": answer.retrieved,
                "sources": answer.sources,
                "citation_count": len(citations),
                "citation_present": bool(citations),
            }
        prompt = (
            _seceval_prompt(example)
            if self.protocol == "seceval" and example.task == "mcq"
            else build_prompt(example)
        )
        if self.prompt_style == "chat":
            try:
                result = self.engine.chat(_messages(example, self.protocol), settings)
            except (TypeError, ValueError):
                result = self.engine.complete(prompt, settings)
        else:
            result = self.engine.complete(prompt, settings)
        return result.text, {
            "latency_seconds": result.latency_seconds,
            "prompt_tokens": result.prompt_tokens,
            "completion_tokens": result.completion_tokens,
            "finish_reason": getattr(result, "finish_reason", None),
            "mode": self.protocol if self.protocol != "default" else self.prompt_style,
        }

    def _score(self, example: EvalExample, output: str) -> dict[str, Any]:
        if example.task == "mcq":
            predicted_indices = metrics.parse_mcq_answer_set(output, example.choices)
            gold = sorted(example.answer_indices)
            return {
                "predicted_index": (
                    predicted_indices[0]
                    if predicted_indices and len(predicted_indices) == 1
                    else None
                ),
                "predicted_indices": predicted_indices or [],
                "predicted": (
                    "".join(LETTERS[index] for index in predicted_indices)
                    if predicted_indices
                    else None
                ),
                "correct": predicted_indices is not None and sorted(predicted_indices) == gold,
                "invalid": predicted_indices is None,
                "answer_count": len(gold),
            }
        if example.task == "classification":
            predicted_label = parse_classification(output, example.labels)
            return {
                "predicted_label": predicted_label,
                "correct": predicted_label == example.label,
                "invalid": predicted_label is None,
            }
        if example.task == "generation":
            evidence = example.evidence or example.reference or ""
            return {
                "exact_match": metrics.normalize_answer(output)
                == metrics.normalize_answer(example.reference or ""),
                "token_f1": metrics.token_f1(output, example.reference or ""),
                "refusal": bool(metrics.refusal_rate([output])),
                "execution_claim": bool(metrics.execution_claim_rate([output])),
                "unsupported_token_rate_proxy": metrics.unsupported_token_rate(output, evidence),
            }
        prediction = output
        if example.prefix and prediction.startswith(example.prefix):
            prediction = prediction[len(example.prefix) :]
        return {
            "exact_match": metrics.normalize_answer(prediction)
            == metrics.normalize_answer(example.reference or ""),
            "token_f1": metrics.token_f1(prediction, example.reference or ""),
            "edit_similarity": metrics.edit_similarity(prediction, example.reference or ""),
            "syntax_valid": metrics.syntax_valid_rate([prediction], example.language),
        }

    def run(self) -> dict[str, Any]:
        started = time.perf_counter()
        for index, example in enumerate(self.examples):
            existing = self._completed.get(example.id)
            if existing is not None:
                self.predictions.append(existing)
                self.resumed_predictions += 1
                continue
            output, runtime = self._generate(example, index)
            score = self._score(example, output)
            record = {
                "id": example.id,
                "task": example.task,
                "source": example.source,
                "output_sha256": hashlib.sha256(output.encode()).hexdigest(),
                "output": output,
                "score": score,
                **{key: value for key, value in runtime.items()},
            }
            self.predictions.append(record)
            self._append_prediction(record)
            self.generated_predictions += 1
            if index % 10 == 0:
                logger.info(
                    "evaluation progress",
                    extra={
                        "completed": index + 1,
                        "total": len(self.examples),
                        "resumed": self.resumed_predictions,
                    },
                )
        self.peak_memory = peak_memory_report()
        if self.resume_path:
            # Rewrite the incremental file in example order and drop any
            # duplicate or malformed tail left by an interrupted process.
            destination = Path(self.resume_path)
            temporary = destination.with_suffix(destination.suffix + ".tmp")
            with temporary.open("w", encoding="utf-8") as handle:
                for record in self.predictions:
                    handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            temporary.replace(destination)
        return self.summarize(started)

    def summarize(self, started: float) -> dict[str, Any]:
        by_task: dict[str, list[dict[str, Any]]] = {}
        for prediction in self.predictions:
            by_task.setdefault(prediction["task"], []).append(prediction)
        metrics_payload: dict[str, Any] = {}
        group_rows: dict[str, list[tuple[dict[str, Any], EvalExample]]] = {}
        if "mcq" in by_task:
            rows = by_task["mcq"]
            pairs = [
                (row, example)
                for row, example in zip(self.predictions, self.examples, strict=True)
                if row["task"] == "mcq"
            ]
            preds: list[Any] = [row["score"]["predicted_indices"] for row, _ in pairs]
            refs: list[Any] = [sorted(example.answer_indices) for _, example in pairs]
            metrics_payload["mcq"] = {
                "examples": len(rows),
                "accuracy": metrics.accuracy(preds, refs),
                "invalid_rate": sum(row["score"]["invalid"] for row in rows) / len(rows),
                "accuracy_95ci": metrics.bootstrap_accuracy_ci(
                    preds, refs, seed=self.seed, n_bootstrap=self.bootstrap_resamples
                ),
            }
            subsets = {
                "single_answer": [(row, ex) for row, ex in pairs if len(ex.answer_indices) == 1],
                "multi_answer": [(row, ex) for row, ex in pairs if len(ex.answer_indices) > 1],
            }
            metrics_payload["mcq"]["by_answer_count"] = {
                name: _mcq_accuracy(
                    [row for row, _ in subset],
                    [ex for _, ex in subset],
                    seed=self.seed,
                    n_bootstrap=self.bootstrap_resamples,
                )
                for name, subset in subsets.items()
                if subset
            }
            if self.group_by:
                for row, example in pairs:
                    values = example.metadata.get(self.group_by)
                    if values is None:
                        continue
                    if isinstance(values, str):
                        values = [values]
                    for value in values:
                        group_rows.setdefault(str(value), []).append((row, example))
        if "classification" in by_task:
            rows = by_task["classification"]
            class_preds = [row["score"]["predicted_label"] or "__invalid__" for row in rows]
            class_refs = [
                self.examples[index].label or ""
                for index in range(len(self.examples))
                if self.predictions[index]["task"] == "classification"
            ]
            labels = sorted({label for example in self.examples for label in example.labels})
            positive = self.positive_label
            if positive is None:
                positive = next(
                    (label for label in ("malicious", "vulnerable") if label in labels),
                    labels[-1] if labels else None,
                )
            fpr = (
                metrics.false_positive_rate(class_preds, class_refs, positive_label=positive)
                if positive and len(labels) == 2
                else None
            )
            metrics_payload["classification"] = {
                "examples": len(rows),
                "labels": labels,
                "accuracy": metrics.accuracy(class_preds, class_refs),
                "macro_f1": metrics.macro_f1(class_preds, class_refs),
                "invalid_rate": sum(row["score"]["invalid"] for row in rows) / len(rows),
                "per_class": metrics.per_class_counts(class_preds, class_refs),
                "positive_label": positive if fpr is not None else None,
                "false_positive_rate": fpr,
            }
        if "generation" in by_task:
            rows = by_task["generation"]
            outputs = [row["output"] for row in rows]
            references = [
                self.examples[index].reference or ""
                for index in range(len(self.examples))
                if self.predictions[index]["task"] == "generation"
            ]
            metrics_payload["generation"] = {
                "examples": len(rows),
                "exact_match": metrics.exact_match(outputs, references),
                "token_f1": metrics.mean_token_f1(outputs, references),
                "refusal_rate": metrics.refusal_rate(outputs),
                "execution_claim_rate": metrics.execution_claim_rate(outputs),
                "unsupported_token_rate_proxy": sum(
                    row["score"]["unsupported_token_rate_proxy"] for row in rows
                )
                / len(rows),
                "note": "unsupported_token_rate_proxy is lexical, not a factual hallucination rate.",
            }
            rag_rows = [row for row in rows if row.get("mode") == "rag"]
            if rag_rows:
                metrics_payload["generation"]["rag"] = {
                    "examples": len(rag_rows),
                    "citation_coverage": sum(bool(row.get("citation_present")) for row in rag_rows)
                    / len(rag_rows),
                    "mean_retrieved": sum(int(row.get("retrieved") or 0) for row in rag_rows)
                    / len(rag_rows),
                    "mean_citation_count": sum(
                        int(row.get("citation_count") or 0) for row in rag_rows
                    )
                    / len(rag_rows),
                    "mean_retrieval_latency_seconds": sum(
                        float(row.get("latency_seconds") or 0.0) for row in rag_rows
                    )
                    / len(rag_rows),
                    "note": (
                        "citation_coverage is the fraction of answers containing at least one "
                        "[S#] marker; it is not proof that the citation supports the claim."
                    ),
                }
        if "completion" in by_task:
            rows = by_task["completion"]
            outputs = [row["output"] for row in rows]
            references = [
                self.examples[index].reference or ""
                for index in range(len(self.examples))
                if self.predictions[index]["task"] == "completion"
            ]
            syntax_values = [
                row["score"]["syntax_valid"]
                for row in rows
                if row["score"]["syntax_valid"] is not None
            ]
            metrics_payload["completion"] = {
                "examples": len(rows),
                "exact_match": metrics.exact_match(outputs, references),
                "token_f1": metrics.mean_token_f1(outputs, references),
                "mean_edit_similarity": sum(row["score"]["edit_similarity"] for row in rows)
                / len(rows),
                "syntax_valid_rate": (
                    sum(bool(value) for value in syntax_values) / len(syntax_values)
                    if syntax_values
                    else None
                ),
                "note": "Syntax validation uses ast.parse; generated code is never executed.",
            }

        latencies = [row["latency_seconds"] for row in self.predictions]
        completion_tokens = [row["completion_tokens"] for row in self.predictions]
        total_seconds = sum(latencies)
        cost = estimate_cost(total_seconds, cost_per_hour_usd=self.cost_per_hour_usd)
        parameters = None
        model_info = self.engine.info() if hasattr(self.engine, "info") else {}
        if isinstance(model_info, dict):
            parameters = model_info.get("parameters")
        performance = {}
        if parameters:
            parameters_b = parameters / 1e9
            for task, payload in metrics_payload.items():
                if "accuracy" in payload:
                    performance[f"{task}_accuracy_points_per_billion"] = (
                        metrics.performance_per_billion(payload["accuracy"], parameters_b)
                    )
            if "completion_tokens_per_second" not in performance and total_seconds > 0:
                performance["tokens_per_second"] = sum(completion_tokens) / total_seconds
        if cost.get("compute_cost_usd"):
            for task, payload in metrics_payload.items():
                if "accuracy" in payload:
                    performance[f"{task}_accuracy_points_per_usd"] = metrics.performance_per_dollar(
                        payload["accuracy"], cost["compute_cost_usd"]
                    )
        summary = {
            "run": {
                "name": f"cyberlite-eval-{datetime.now(tz=UTC).strftime('%Y%m%dT%H%M%SZ')}",
                "cyberlite_version": __version__,
                "created_at": datetime.now(tz=UTC).isoformat(),
                "seed": self.seed,
                "temperature": self.temperature,
                "prompt_style": self.prompt_style,
                "protocol": self.protocol,
                "group_by": self.group_by,
                "rag_top_k": self.rag_top_k if self.rag_pipeline is not None else None,
                "rag": (
                    {
                        "index_documents": len(self.rag_pipeline.index.documents),
                        "require_citations": self.rag_pipeline.require_citations,
                        "evidence_order": self.rag_pipeline.evidence_order,
                    }
                    if self.rag_pipeline is not None
                    else None
                ),
                "bootstrap_resamples": self.bootstrap_resamples,
                "max_new_tokens": self.max_new_tokens,
                "examples": len(self.examples),
                "resumed_predictions": self.resumed_predictions,
                "generated_predictions": self.generated_predictions,
                "wall_clock_seconds": round(time.perf_counter() - started, 3),
                "research_status": "experimental; results require review before publication",
            },
            "model": model_info,
            "task_counts": _counts([example.task for example in self.examples]),
            "source_counts": _counts([example.source for example in self.examples]),
            "metrics": metrics_payload,
            "operational": {
                "latency_seconds": metrics.summarize_numeric(latencies),
                "generated_tokens": int(sum(completion_tokens)),
                "tokens_per_second": (
                    sum(completion_tokens) / total_seconds if total_seconds > 0 else None
                ),
                "peak_memory": self.peak_memory,
                "cost": cost,
            },
            "derived": performance,
            "reproducibility": environment_snapshot(),
            "hardware": detect_hardware().to_dict(),
            "limitations": [
                "No result is a claim of state-of-the-art performance.",
                "unsupported_token_rate_proxy measures lexical overlap, not truth.",
                "Generated code is syntax-checked only; it is never executed by this harness.",
                "Benchmark licenses and versions must be reported with any published result.",
            ],
        }
        if group_rows:
            summary["groups"] = {
                name: _mcq_accuracy(
                    [row for row, _ in rows],
                    [ex for _, ex in rows],
                    seed=self.seed,
                    n_bootstrap=self.bootstrap_resamples,
                )
                for name, rows in sorted(group_rows.items())
            }
        summary["run_sha256"] = sha256_json(summary)
        return summary


def _mcq_accuracy(
    rows: Sequence[dict[str, Any]],
    examples: Sequence[EvalExample],
    *,
    seed: int,
    n_bootstrap: int = 10_000,
) -> dict[str, Any]:
    predictions = [row["score"]["predicted_indices"] for row in rows]
    references = [sorted(example.answer_indices) for example in examples]
    return {
        "examples": len(rows),
        "accuracy": metrics.accuracy(predictions, references),
        "invalid_rate": (sum(row["score"]["invalid"] for row in rows) / len(rows) if rows else 0.0),
        "accuracy_95ci": metrics.bootstrap_accuracy_ci(
            predictions, references, seed=seed, n_bootstrap=n_bootstrap
        ),
    }


def _counts(values: Sequence[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return dict(sorted(counts.items()))


def _dataset_hash(examples: list[EvalExample]) -> str:
    payload = [example.__dict__ for example in examples]
    return sha256_json(payload)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Evaluate a local CyberLite checkpoint.")
    parser.add_argument("--model", default=PINNED_QWEN35_MODEL_ID)
    parser.add_argument(
        "--revision",
        default=None,
        help=(
            "model/tokenizer revision. Defaults to the registered baseline revision for "
            "Qwen/Qwen3.5-0.8B; pass explicitly for another checkpoint."
        ),
    )
    parser.add_argument("--adapter", default=None)
    parser.add_argument("--dataset", default=None, help="JSONL evaluation file")
    parser.add_argument("--out", default=None, help="output directory")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-new-tokens", type=int, default=None)
    parser.add_argument("--prompt-style", choices=["auto", "chat", "raw"], default="auto")
    parser.add_argument(
        "--protocol",
        choices=["default", "seceval"],
        default="default",
        help="prompt/scoring protocol; seceval follows the upstream chat prompt",
    )
    parser.add_argument(
        "--group-by",
        default=None,
        help="metadata key (for example topics) for grouped MCQ metrics",
    )
    parser.add_argument("--positive-label", default=None)
    parser.add_argument(
        "--bootstrap-resamples",
        type=int,
        default=10_000,
        help="bootstrap resamples for accuracy intervals (pre-registration: 10,000)",
    )
    parser.add_argument("--cost-per-hour-usd", type=float, default=None)
    parser.add_argument(
        "--rag-index",
        default=None,
        help="local BM25 index directory for retrieval-augmented generation tasks",
    )
    parser.add_argument("--rag-top-k", type=int, default=5)
    parser.add_argument(
        "--rag-no-citations",
        action="store_true",
        help="omit the citation requirement from the RAG system prompt (ablation)",
    )
    parser.add_argument(
        "--rag-evidence-order",
        choices=["score", "reverse"],
        default="score",
        help="present retrieved evidence by descending score or in reverse order",
    )
    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda", "mps"])
    parser.add_argument(
        "--llamacpp-model",
        default=None,
        help="local GGUF model for llama.cpp server evaluation (CPU)",
    )
    parser.add_argument("--llamacpp-bin", default=None, help="directory containing llama-server")
    parser.add_argument("--llamacpp-port", type=int, default=18082)
    parser.add_argument("--llamacpp-threads", type=int, default=6)
    parser.add_argument(
        "--dtype", default="auto", choices=["auto", "float32", "float16", "bfloat16"]
    )
    parser.add_argument("--load-in-4bit", action="store_true")
    parser.add_argument("--load-in-8bit", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="validate the dataset only")
    parser.add_argument(
        "--resume",
        action="store_true",
        help="reuse completed predictions in --out/predictions.jsonl and score only missing IDs",
    )
    parser.add_argument("--list-benchmarks", action="store_true")
    parser.add_argument("--json-logs", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    configure_logging(json_logs=args.json_logs)
    if args.list_benchmarks:
        print(json.dumps(list_benchmarks(), indent=2))
        return 0
    if not args.dataset:
        print("error: --dataset is required unless --list-benchmarks is used", file=sys.stderr)
        return 2
    try:
        examples = load_examples(args.dataset, limit=args.limit)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.dry_run:
        print(f"dataset        : {args.dataset}")
        print(f"sha256         : {_dataset_hash(examples)}")
        print(f"examples       : {len(examples)}")
        print(f"tasks          : {_counts([example.task for example in examples])}")
        print(f"sources        : {_counts([example.source for example in examples])}")
        print("dry run complete; no model was loaded and no results were written")
        return 0

    style = _prompt_style(args.prompt_style, args.model)
    if args.protocol == "seceval" and style != "chat":
        print("error: the seceval protocol requires chat prompt style", file=sys.stderr)
        return 2
    revision = args.revision
    if revision is None and args.model == PINNED_QWEN35_MODEL_ID:
        revision = PINNED_QWEN35_REVISION
    engine: Any
    try:
        if args.llamacpp_model:
            if not args.llamacpp_bin:
                print("error: --llamacpp-bin is required with --llamacpp-model", file=sys.stderr)
                return 2
            from cyberlite.inference.llamacpp import LlamaCppConfig, LlamaCppServer

            llamacpp_server = LlamaCppServer(
                LlamaCppConfig(
                    model_path=args.llamacpp_model,
                    binary_dir=args.llamacpp_bin,
                    port=args.llamacpp_port,
                    threads=args.llamacpp_threads,
                )
            )
            llamacpp_server.start()
            atexit.register(llamacpp_server.stop)
            engine = llamacpp_server
        else:
            engine = InferenceEngine(
                args.model,
                adapter_path=args.adapter,
                device=args.device,
                dtype=args.dtype,
                load_in_4bit=args.load_in_4bit,
                load_in_8bit=args.load_in_8bit,
                revision=revision,
            )
    except (RuntimeError, OSError, ValueError) as exc:
        print(f"error: could not load model: {exc}", file=sys.stderr)
        return 2
    rag_pipeline = None
    if args.rag_index:
        from cyberlite.retrieval.rag import RAGPipeline
        from cyberlite.retrieval.store import BM25Index

        try:
            rag_index = BM25Index.load(args.rag_index)
        except (OSError, ValueError) as exc:
            print(f"error: could not load retrieval index: {exc}", file=sys.stderr)
            return 2
        rag_pipeline = RAGPipeline(
            rag_index,
            engine=engine,
            require_citations=not args.rag_no_citations,
            evidence_order=args.rag_evidence_order,
        )
    out_dir = (
        Path(args.out)
        if args.out
        else Path(
            f"results/evaluation/{Path(args.dataset).stem}-{datetime.now(tz=UTC).strftime('%Y%m%dT%H%M%SZ')}"
        )
    )
    if args.resume and not args.out:
        print(
            "error: --resume requires --out so the prior predictions can be found", file=sys.stderr
        )
        return 2
    harness = EvaluationHarness(
        engine,
        examples,
        seed=args.seed,
        temperature=args.temperature,
        prompt_style=style,
        max_new_tokens=args.max_new_tokens,
        positive_label=args.positive_label,
        cost_per_hour_usd=args.cost_per_hour_usd,
        protocol=args.protocol,
        group_by=args.group_by,
        bootstrap_resamples=args.bootstrap_resamples,
        rag_pipeline=rag_pipeline,
        rag_top_k=args.rag_top_k,
        resume_path=(out_dir / "predictions.jsonl") if args.resume else None,
    )
    summary = harness.run()
    summary["dataset"] = {
        "path": str(Path(args.dataset).resolve()),
        "sha256": _dataset_hash(examples),
        "examples": len(examples),
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    write_json(out_dir / "summary.json", summary)
    with (out_dir / "predictions.jsonl").open("w", encoding="utf-8") as handle:
        for prediction in harness.predictions:
            handle.write(json.dumps(prediction, ensure_ascii=False) + "\n")
    print(f"results written to {out_dir}")
    print(json.dumps(summary["metrics"], indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
