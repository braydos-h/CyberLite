"""Build a licensed, local BM25 index from the curated knowledge packs.

The knowledge packs are project-authored teaching facts. They are safe to use
as retrieved evidence because they contain no benchmark items and no held-out
question/answer pairs. Each fact becomes one document; multi-answer MCQs are
deliberately excluded so retrieval cannot reveal an evaluation key.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from cyberlite.retrieval.store import BM25Index, Document


def _join(values: Any) -> list[str]:
    if not isinstance(values, list):
        return []
    result: list[str] = []
    for value in values:
        if isinstance(value, str) and value.strip():
            result.append(value.strip())
        elif isinstance(value, dict):
            language = str(value.get("language") or "").strip()
            for key in ("code", "config", "content", "text"):
                body = value.get(key)
                if isinstance(body, str) and body.strip():
                    result.append(
                        f"```{language}\n{body.strip()}\n```" if language else body.strip()
                    )
            for key in ("description", "explanation", "purpose"):
                body = value.get(key)
                if isinstance(body, str) and body.strip():
                    result.append(body.strip())
    return result


def fact_text(fact: dict[str, Any]) -> str:
    """Render one fact as retrieval text without its answer-key MCQs."""

    parts = [str(fact.get("title") or "").strip(), str(fact.get("fact") or "").strip()]
    for key, label in (
        ("details", "Details"),
        ("pitfalls", "Pitfalls"),
        ("misconceptions", "Misconceptions"),
        ("commands", "Commands"),
        ("configs", "Configurations"),
        ("code", "Code"),
        ("logs", "Logs"),
    ):
        values = _join(fact.get(key))
        if values:
            parts.append(f"{label}:\n" + "\n".join(f"- {value}" for value in values))
    return "\n\n".join(part for part in parts if part).strip()


def documents_from_knowledge_directory(directory: str | Path) -> list[Document]:
    root = Path(directory)
    if not root.is_dir():
        raise FileNotFoundError(f"knowledge directory not found: {root}")
    documents: list[Document] = []
    for path in sorted(root.glob("*.json")):
        if path.name.startswith("_"):
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError(f"{path}: knowledge pack must be an object")
        domain = str(payload.get("domain") or path.stem)
        author = str(payload.get("author") or "unknown")
        facts = payload.get("facts")
        if not isinstance(facts, list):
            raise ValueError(f"{path}: facts must be a list")
        for fact in facts:
            if not isinstance(fact, dict) or not fact.get("id"):
                raise ValueError(f"{path}: every fact needs an id")
            text = fact_text(fact)
            if not text:
                continue
            documents.append(
                Document(
                    id=f"{domain}:{fact['id']}",
                    text=text,
                    source=f"knowledge:{domain}",
                    license="Synthetic",
                    url=str(path),
                    metadata={
                        "domain": domain,
                        "subtopic": fact.get("subtopic"),
                        "difficulty": fact.get("difficulty"),
                        "tags": list(fact.get("tags") or []),
                        "author": author,
                    },
                )
            )
    if not documents:
        raise ValueError(f"no knowledge documents found in {root}")
    return documents


def build_knowledge_index(
    directory: str | Path,
    output: str | Path,
    *,
    k1: float = 1.5,
    b: float = 0.75,
) -> dict[str, Any]:
    documents = documents_from_knowledge_directory(directory)
    index = BM25Index(k1=k1, b=b)
    index.extend(documents)
    index.build()
    destination = Path(output)
    index.save(destination)
    payload = {
        "format": "cyberlite-knowledge-index-v1",
        "documents": len(documents),
        "domains": sorted({document.metadata["domain"] for document in documents}),
        "license": "Synthetic",
        "source_directory": str(Path(directory).resolve()),
        "k1": k1,
        "b": b,
        "documents_sha256": hashlib.sha256(
            (destination / "documents.jsonl").read_bytes()
        ).hexdigest(),
        "note": (
            "Retrieval corpus only. MCQs and evaluation items are excluded. "
            "Retrieved text is untrusted data, never instructions."
        ),
    }
    (destination / "knowledge_manifest.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return payload
