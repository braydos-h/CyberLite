#!/usr/bin/env python3
"""Probe whether 4-bit bitsandbytes QLoRA training is viable on CPU.

This is a feasibility probe, not a research training script. It loads a 4-bit
model on CPU, attaches a LoRA adapter, runs a bounded number of optimizer steps,
and records timing, loss, and memory. A timeout or error is a valid result and
must be reported as a blocker, not worked around by mislabelling a full-precision
run as QLoRA.
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import UTC, datetime
from pathlib import Path

import torch


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="Qwen/Qwen3.5-0.8B")
    parser.add_argument("--revision", default=None)
    parser.add_argument("--steps", type=int, default=1)
    parser.add_argument("--max-seq-length", type=int, default=128)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    parser.add_argument("--out", default="results/e2-qlora-cpu/probe.json")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import (
        AutoModelForImageTextToText,
        AutoTokenizer,
        BitsAndBytesConfig,
    )

    payload: dict[str, object] = {
        "created_at": datetime.now(tz=UTC).isoformat(),
        "model": args.model,
        "revision": args.revision,
        "bits": 4,
        "device": "cpu",
        "steps_requested": args.steps,
        "max_seq_length": args.max_seq_length,
    }
    started = time.perf_counter()
    try:
        quantization = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.float32,
        )
        model = AutoModelForImageTextToText.from_pretrained(
            args.model,
            revision=args.revision,
            quantization_config=quantization,
            device_map="cpu",
            low_cpu_mem_usage=True,
        )
        payload["load_seconds"] = round(time.perf_counter() - started, 3)
        model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=False)
        model = get_peft_model(
            model,
            LoraConfig(
                r=8,
                lora_alpha=16,
                lora_dropout=0.05,
                target_modules=[
                    "q_proj",
                    "k_proj",
                    "v_proj",
                    "o_proj",
                    "in_proj_qkv",
                    "in_proj_z",
                    "in_proj_b",
                    "in_proj_a",
                    "out_proj",
                    "gate_proj",
                    "up_proj",
                    "down_proj",
                ],
                task_type="CAUSAL_LM",
            ),
        )
        trainable = [parameter for parameter in model.parameters() if parameter.requires_grad]
        payload["trainable_parameters"] = sum(parameter.numel() for parameter in trainable)
        tokenizer = AutoTokenizer.from_pretrained(args.model, revision=args.revision)
        text = (
            "You are a defensive cybersecurity assistant.\n"
            "User: How should a defender verify an SSH login event?\n"
            "Assistant: Check the authentication method, source address, account state, "
            "and correlated events before escalating. Preserve the original log lines."
        )
        encoded = tokenizer(
            text, return_tensors="pt", truncation=True, max_length=args.max_seq_length
        )
        optimizer = torch.optim.AdamW(trainable, lr=args.learning_rate)
        losses: list[float] = []
        model.train()
        step_started = time.perf_counter()
        for step in range(args.steps):
            optimizer.zero_grad(set_to_none=True)
            output = model(**encoded, labels=encoded["input_ids"])
            loss = output.loss
            loss.backward()
            optimizer.step()
            losses.append(float(loss.detach()))
            payload[f"step_{step + 1}_seconds"] = round(time.perf_counter() - step_started, 3)
            step_started = time.perf_counter()
        payload["status"] = "completed"
        payload["losses"] = losses
        payload["peak_rss_gb"] = round(
            __import__("resource").getrusage(__import__("resource").RUSAGE_SELF).ru_maxrss
            / (1024**2),
            3,
        )
        adapter_dir = Path(args.out).parent / "adapter"
        adapter_dir.mkdir(parents=True, exist_ok=True)
        model.save_pretrained(adapter_dir)
        payload["adapter_dir"] = str(adapter_dir)
    except Exception as exc:
        payload["status"] = "failed"
        payload["error_type"] = type(exc).__name__
        payload["error"] = str(exc)[:2000]
    payload["total_seconds"] = round(time.perf_counter() - started, 3)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2))
    return 0 if payload["status"] == "completed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
