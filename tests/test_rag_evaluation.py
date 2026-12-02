from __future__ import annotations

import json
from pathlib import Path

from cyberlite.evaluation.harness import EvalExample, EvaluationHarness
from cyberlite.inference.engine import CompletionResult
from cyberlite.retrieval.knowledge import build_knowledge_index, documents_from_knowledge_directory
from cyberlite.retrieval.rag import RAGPipeline
from cyberlite.retrieval.store import BM25Index, Document

KNOWLEDGE_DIR = Path(__file__).resolve().parents[1] / "data" / "synthesis" / "knowledge"


class FakeEngine:
    model_id = "fake-rag"

    def chat(self, messages, settings=None):
        return CompletionResult(
            "Use parameterized queries [S1].", 20, 6, 0.2, 30.0, model_id="fake-rag"
        )

    def complete(self, prompt, settings=None):
        return self.chat([{"role": "user", "content": prompt}], settings)


def _index() -> BM25Index:
    index = BM25Index()
    index.extend(
        [
            Document(
                id="a", text="SQL injection is prevented by parameterized queries.", source="s"
            ),
            Document(id="b", text="TLS certificates should be monitored for expiry.", source="s"),
        ]
    )
    index.build()
    return index


def test_knowledge_index_excludes_mcq_and_builds(tmp_path: Path) -> None:
    documents = documents_from_knowledge_directory(KNOWLEDGE_DIR)
    assert len(documents) >= 400
    assert all("mcqs" not in document.text.lower() for document in documents)
    assert all(document.license == "Synthetic" for document in documents)
    payload = build_knowledge_index(KNOWLEDGE_DIR, tmp_path / "index")
    assert payload["documents"] == len(documents)
    assert (tmp_path / "index" / "index.json").is_file()
    manifest = json.loads((tmp_path / "index" / "knowledge_manifest.json").read_text())
    assert manifest["documents"] == len(documents)
    loaded = BM25Index.load(tmp_path / "index")
    assert loaded.search("parameterized SQL injection", top_k=1)


def test_rag_citation_and_order_ablations() -> None:
    index = _index()
    default = RAGPipeline(index)
    messages, _ = default.build_messages("SQL injection", top_k=2)
    assert "Cite evidence" in messages[0]["content"]
    no_citation = RAGPipeline(index, require_citations=False)
    messages, _ = no_citation.build_messages("SQL injection", top_k=2)
    assert "Cite evidence" not in messages[0]["content"]
    forward = [doc.document.id for doc in default.retrieve("SQL injection", top_k=2)]
    reverse = RAGPipeline(index, evidence_order="reverse").retrieve("SQL injection", top_k=2)
    assert [doc.document.id for doc in reverse] == list(reversed(forward))


def test_harness_reports_rag_citation_coverage() -> None:
    example = EvalExample(
        id="g1",
        task="generation",
        prompt="How do I prevent SQL injection?",
        reference="Use parameterized queries.",
    )
    pipeline = RAGPipeline(_index(), engine=FakeEngine())
    harness = EvaluationHarness(FakeEngine(), [example], rag_pipeline=pipeline, rag_top_k=2)
    summary = harness.run()
    generation = summary["metrics"]["generation"]
    assert generation["rag"]["examples"] == 1
    assert generation["rag"]["citation_coverage"] == 1.0
    assert harness.predictions[0]["mode"] == "rag"
    assert harness.predictions[0]["retrieved"] >= 1
    assert harness.predictions[0]["sources"]


def test_harness_without_rag_reports_no_rag_block() -> None:
    example = EvalExample(
        id="g1",
        task="generation",
        prompt="q",
        reference="a",
    )
    harness = EvaluationHarness(FakeEngine(), [example])
    summary = harness.run()
    assert "rag" not in summary["metrics"]["generation"]
    assert harness.predictions[0]["mode"] != "rag"
