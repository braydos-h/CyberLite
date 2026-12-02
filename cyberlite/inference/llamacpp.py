"""llama.cpp server adapter for local teacher generation and CPU inference.

The adapter starts a local ``llama-server`` process bound to loopback, waits for
health, and exposes the same ``complete``/``chat`` surface as ``InferenceEngine``.
It never executes generated text.
"""

from __future__ import annotations

import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

from cyberlite.inference.engine import CompletionResult, GenerationSettings
from cyberlite.logging_utils import get_logger

logger = get_logger(__name__)


@dataclass
class LlamaCppConfig:
    model_path: str
    binary_dir: str
    host: str = "127.0.0.1"
    port: int = 18080
    context: int = 4096
    threads: int = 6
    startup_timeout: float = 180.0


class LlamaCppServer:
    def __init__(self, config: LlamaCppConfig) -> None:
        self.config = config
        self.process: subprocess.Popen[str] | None = None
        self.model_id = Path(config.model_path).name
        self.tokenizer = None

    @property
    def base_url(self) -> str:
        return f"http://{self.config.host}:{self.config.port}"

    def start(self) -> None:
        binary = Path(self.config.binary_dir) / "llama-server"
        if not binary.is_file():
            raise FileNotFoundError(f"llama-server not found: {binary}")
        if not Path(self.config.model_path).is_file():
            raise FileNotFoundError(f"GGUF model not found: {self.config.model_path}")
        command = [
            str(binary),
            "-m",
            self.config.model_path,
            "--host",
            self.config.host,
            "--port",
            str(self.config.port),
            "-c",
            str(self.config.context),
            "-t",
            str(self.config.threads),
            "-rea",
            "off",
            "--no-webui",
        ]
        logger.info("starting llama.cpp server", extra={"command": command})
        self.process = subprocess.Popen(
            command,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        deadline = time.time() + self.config.startup_timeout
        while time.time() < deadline:
            if self.process.poll() is not None:
                raise RuntimeError("llama.cpp server exited during startup")
            try:
                response = httpx.get(f"{self.base_url}/health", timeout=2.0)
                if response.status_code == 200:
                    logger.info("llama.cpp server ready", extra={"url": self.base_url})
                    return
            except httpx.HTTPError:
                pass
            time.sleep(1.0)
        raise TimeoutError("llama.cpp server did not become healthy")

    def stop(self) -> None:
        if self.process is not None and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.process.kill()
        self.process = None

    def __enter__(self) -> LlamaCppServer:
        self.start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self.stop()

    def complete(self, prompt: str, settings: GenerationSettings | None = None) -> CompletionResult:
        settings = settings or GenerationSettings()
        settings.validate()
        payload = {
            "prompt": prompt,
            "n_predict": settings.max_new_tokens,
            "temperature": settings.temperature,
            "top_p": settings.top_p,
            "top_k": settings.top_k,
            "seed": settings.seed if settings.seed is not None else -1,
            "stop": settings.stop,
            "stream": False,
            "cache_prompt": False,
        }
        started = time.perf_counter()
        response = httpx.post(f"{self.base_url}/completion", json=payload, timeout=900.0)
        response.raise_for_status()
        body = response.json()
        latency = time.perf_counter() - started
        text = str(body.get("content") or "").strip()
        timings = body.get("timings") or {}
        completion_tokens = int(body.get("tokens_predicted") or 0)
        prompt_tokens = int(body.get("tokens_evaluated") or 0)
        return CompletionResult(
            text=text,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            latency_seconds=latency,
            tokens_per_second=float(timings.get("predicted_per_second") or 0.0),
            model_id=self.model_id,
            finish_reason=str(body.get("stop_type") or "stop"),
        )

    def chat(
        self, messages: list[dict[str, str]], settings: GenerationSettings | None = None
    ) -> CompletionResult:
        settings = settings or GenerationSettings()
        settings.validate()
        payload = {
            "messages": messages,
            "max_tokens": settings.max_new_tokens,
            "temperature": settings.temperature,
            "top_p": settings.top_p,
            "seed": settings.seed,
            "stream": False,
        }
        started = time.perf_counter()
        response = httpx.post(f"{self.base_url}/v1/chat/completions", json=payload, timeout=900.0)
        response.raise_for_status()
        body = response.json()
        latency = time.perf_counter() - started
        choice = (body.get("choices") or [{}])[0]
        message = choice.get("message") or {}
        usage = body.get("usage") or {}
        completion_tokens = int(usage.get("completion_tokens") or 0)
        return CompletionResult(
            text=str(message.get("content") or "").strip(),
            prompt_tokens=int(usage.get("prompt_tokens") or 0),
            completion_tokens=completion_tokens,
            latency_seconds=latency,
            tokens_per_second=(completion_tokens / latency if latency > 0 else 0.0),
            model_id=self.model_id,
            finish_reason=str(choice.get("finish_reason") or "stop"),
        )

    def info(self) -> dict[str, Any]:
        return {
            "model_id": self.model_id,
            "backend": "llama.cpp",
            "server": self.base_url,
            "context": self.config.context,
            "threads": self.config.threads,
        }
