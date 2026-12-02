from __future__ import annotations

from pathlib import Path

import pytest
from cyberlite.inference.llamacpp import LlamaCppConfig, LlamaCppServer


def test_llamacpp_requires_binary(tmp_path: Path) -> None:
    server = LlamaCppServer(
        LlamaCppConfig(model_path=str(tmp_path / "model.gguf"), binary_dir=str(tmp_path))
    )
    with pytest.raises(FileNotFoundError, match="llama-server not found"):
        server.start()


def test_llamacpp_requires_model(tmp_path: Path) -> None:
    binary = tmp_path / "llama-server"
    binary.write_text("#!/bin/sh\n")
    server = LlamaCppServer(
        LlamaCppConfig(model_path=str(tmp_path / "model.gguf"), binary_dir=str(tmp_path))
    )
    with pytest.raises(FileNotFoundError, match="GGUF model not found"):
        server.start()


def test_llamacpp_info_is_explicit() -> None:
    server = LlamaCppServer(LlamaCppConfig(model_path="x.gguf", binary_dir="bin"))
    info = server.info()
    assert info["backend"] == "llama.cpp"
    assert info["server"].startswith("http://127.0.0.1")
