#!/usr/bin/env python3
"""Benchmark the local OpenAI-compatible API in-process.

The FastAPI app is exercised through ``TestClient`` so the measurement isolates
model/API latency from a loopback socket and does not require a background
server. The server still executes no generated command.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cyberlite.config import PINNED_QWEN35_MODEL_ID, PINNED_QWEN35_REVISION  # noqa: E402
from cyberlite.hardware import detect_hardware, peak_memory_report  # noqa: E402
from cyberlite.inference.engine import InferenceEngine  # noqa: E402
from cyberlite.inference.server import create_app  # noqa: E402
from cyberlite.logging_utils import configure_logging  # noqa: E402
from cyberlite.repro import environment_snapshot, write_json  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

PROMPT = (
    "A defender is reviewing an SSH authentication log and sees repeated failed "
    "publickey attempts from one address followed by a success. Explain the "
    "verification steps before escalation. "
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=PINNED_QWEN35_MODEL_ID)
    parser.add_argument("--revision", default=None)
    parser.add_argument("--adapter", default=None)
    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda", "mps"])
    parser.add_argument(
        "--dtype", default="auto", choices=["auto", "float32", "float16", "bfloat16"]
    )
    parser.add_argument("--requests", type=int, default=3)
    parser.add_argument("--max-new-tokens", type=int, default=32)
    parser.add_argument("--out", default=None)
    parser.add_argument("--json-logs", action="store_true")
    return parser


def _prompt(target_words: int) -> str:
    words = PROMPT.split()
    return " ".join((words * (target_words // len(words) + 1))[:target_words])


def _summary(values: list[float]) -> dict[str, float]:
    return {
        "runs": len(values),
        "mean_seconds": round(statistics.fmean(values), 4),
        "median_seconds": round(statistics.median(values), 4),
        "min_seconds": round(min(values), 4),
        "max_seconds": round(max(values), 4),
    }


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    configure_logging(json_logs=args.json_logs)
    revision = args.revision
    if revision is None and args.model == PINNED_QWEN35_MODEL_ID:
        revision = PINNED_QWEN35_REVISION
    load_started = time.perf_counter()
    engine = InferenceEngine(
        args.model,
        adapter_path=args.adapter,
        device=args.device,
        dtype=args.dtype,
        revision=revision,
    )
    load_seconds = time.perf_counter() - load_started
    client = TestClient(create_app(engine=engine))
    # Warm up route and model kernels without counting the first request.
    client.get("/health")
    client.post(
        "/v1/chat/completions",
        json={
            "messages": [{"role": "user", "content": "Say ready."}],
            "max_tokens": 2,
            "temperature": 0,
        },
    )
    results: dict[str, Any] = {}
    for endpoint, call in (
        ("health", lambda: client.get("/health")),
        ("models", lambda: client.get("/v1/models")),
    ):
        latencies: list[float] = []
        for _ in range(args.requests):
            start = time.perf_counter()
            response = call()
            latencies.append(time.perf_counter() - start)
            if response.status_code != 200:
                print(f"error: {endpoint} returned {response.status_code}", file=sys.stderr)
                return 2
        results[endpoint] = _summary(latencies)
    for words in (16, 64, 192):
        latencies = []
        completion_tokens = 0
        prompt_tokens = 0
        for _ in range(args.requests):
            start = time.perf_counter()
            response = client.post(
                "/v1/chat/completions",
                json={
                    "messages": [{"role": "user", "content": _prompt(words)}],
                    "max_tokens": args.max_new_tokens,
                    "temperature": 0,
                },
            )
            latencies.append(time.perf_counter() - start)
            if response.status_code != 200:
                print(
                    f"error: chat returned {response.status_code}: {response.text[:200]}",
                    file=sys.stderr,
                )
                return 2
            usage = response.json()["usage"]
            completion_tokens += usage["completion_tokens"]
            prompt_tokens += usage["prompt_tokens"]
        total = sum(latencies)
        results[f"chat_{words}_words"] = {
            **_summary(latencies),
            "prompt_tokens_mean": round(prompt_tokens / args.requests, 2),
            "completion_tokens_mean": round(completion_tokens / args.requests, 2),
            "tokens_per_second": round(completion_tokens / total, 2) if total else 0.0,
        }
    payload = {
        "created_at": datetime.now(tz=UTC).isoformat(),
        "model": engine.info(),
        "load_seconds": round(load_seconds, 3),
        "endpoint_results": results,
        "config": {
            "requests": args.requests,
            "max_new_tokens": args.max_new_tokens,
            "transport": "in-process TestClient (no loopback socket)",
        },
        "peak_memory": peak_memory_report(),
        "hardware": detect_hardware().to_dict(),
        "environment": environment_snapshot(),
        "limitations": [
            "In-process TestClient excludes socket and network stack overhead.",
            "Latency is host-specific and measured on a CPU-only machine here.",
        ],
    }
    out = (
        Path(args.out)
        if args.out
        else Path(f"results/e6-cpu/api-{datetime.now(tz=UTC).strftime('%Y%m%dT%H%M%SZ')}.json")
    )
    write_json(out, payload)
    print(json.dumps(payload["endpoint_results"], indent=2))
    print(f"results written to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
