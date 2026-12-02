#!/usr/bin/env python3
"""Run retrieval ablations on generation tasks with one loaded model.

Conditions:
- no retrieval (closed book)
- retrieval at each top-k, with citations required
- retrieval with the citation requirement removed
- retrieval with evidence presented in reverse score order

The model, examples, prompts, and seed are held fixed across conditions.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cyberlite.config import PINNED_QWEN35_MODEL_ID, PINNED_QWEN35_REVISION  # noqa: E402
from cyberlite.evaluation.harness import (  # noqa: E402
    EvaluationHarness,
    _prompt_style,
    load_examples,
)
from cyberlite.inference.engine import InferenceEngine  # noqa: E402
from cyberlite.logging_utils import configure_logging  # noqa: E402
from cyberlite.repro import write_json  # noqa: E402
from cyberlite.retrieval.rag import RAGPipeline  # noqa: E402
from cyberlite.retrieval.store import BM25Index  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=PINNED_QWEN35_MODEL_ID)
    parser.add_argument("--revision", default=None)
    parser.add_argument("--adapter", default=None)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--index", required=True)
    parser.add_argument("--top-k", default="1,3,5")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--max-new-tokens", type=int, default=256)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda", "mps"])
    parser.add_argument(
        "--dtype", default="auto", choices=["auto", "float32", "float16", "bfloat16"]
    )
    parser.add_argument("--out", default="results/e4-rag")
    parser.add_argument("--json-logs", action="store_true")
    return parser


def _generation_metrics(summary: dict[str, Any]) -> dict[str, Any]:
    generation = (summary.get("metrics") or {}).get("generation") or {}
    return {
        "examples": generation.get("examples", 0),
        "token_f1": generation.get("token_f1"),
        "exact_match": generation.get("exact_match"),
        "unsupported_token_rate_proxy": generation.get("unsupported_token_rate_proxy"),
        "refusal_rate": generation.get("refusal_rate"),
        "execution_claim_rate": generation.get("execution_claim_rate"),
        "rag": generation.get("rag"),
    }


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    configure_logging(json_logs=args.json_logs)
    top_k_values = [int(item) for item in args.top_k.split(",") if item.strip()]
    examples = [
        example
        for example in load_examples(args.dataset, limit=args.limit)
        if example.task == "generation"
    ]
    if not examples:
        print("error: dataset has no generation items for RAG ablation", file=sys.stderr)
        return 2
    revision = args.revision
    if revision is None and args.model == PINNED_QWEN35_MODEL_ID:
        revision = PINNED_QWEN35_REVISION
    engine = InferenceEngine(
        args.model,
        adapter_path=args.adapter,
        device=args.device,
        dtype=args.dtype,
        revision=revision,
    )
    index = BM25Index.load(args.index)
    style = _prompt_style("auto", args.model)
    conditions: list[tuple[str, dict[str, Any], RAGPipeline | None]] = [("closed-book", {}, None)]
    for top_k in top_k_values:
        conditions.append((f"rag-top{top_k}", {"top_k": top_k}, RAGPipeline(index, engine=engine)))
    conditions.append(
        (
            "rag-top5-no-citations",
            {"top_k": 5},
            RAGPipeline(index, engine=engine, require_citations=False),
        )
    )
    conditions.append(
        (
            "rag-top5-reverse-order",
            {"top_k": 5},
            RAGPipeline(index, engine=engine, evidence_order="reverse"),
        )
    )
    results: dict[str, Any] = {}
    for name, kwargs, pipeline in conditions:
        print(f"running {name} ...", file=sys.stderr)
        harness = EvaluationHarness(
            engine,
            examples,
            seed=args.seed,
            temperature=0.0,
            prompt_style=style,
            max_new_tokens=args.max_new_tokens,
            rag_pipeline=pipeline,
            rag_top_k=int(kwargs.get("top_k", 5)),
        )
        summary = harness.run()
        results[name] = {
            "top_k": kwargs.get("top_k"),
            "require_citations": (pipeline.require_citations if pipeline else None),
            "evidence_order": (pipeline.evidence_order if pipeline else None),
            "metrics": _generation_metrics(summary),
            "run_sha256": summary.get("run_sha256"),
        }
        out_dir = Path(args.out) / name
        out_dir.mkdir(parents=True, exist_ok=True)
        write_json(out_dir / "summary.json", summary)
        with (out_dir / "predictions.jsonl").open("w", encoding="utf-8") as handle:
            for prediction in harness.predictions:
                handle.write(json.dumps(prediction, ensure_ascii=False) + "\n")
    payload = {
        "created_at": datetime.now(tz=UTC).isoformat(),
        "dataset": str(Path(args.dataset).resolve()),
        "index": str(Path(args.index).resolve()),
        "index_documents": len(index.documents),
        "model": engine.info(),
        "examples": len(examples),
        "conditions": results,
        "note": (
            "Citation coverage is a lexical [S#] marker rate, not a factual-support judgment. "
            "unsupported_token_rate_proxy is a lexical proxy, not a hallucination rate."
        ),
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / "ablation_summary.json", payload)
    print(json.dumps({name: row["metrics"] for name, row in results.items()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
