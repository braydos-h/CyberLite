from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from cyberlite.inference.quantization import export_gguf


def test_export_gguf_finds_prebuilt_binary(monkeypatch, tmp_path: Path) -> None:
    source = tmp_path / "llama-src"
    binaries = tmp_path / "llama-bin"
    source.mkdir()
    binaries.mkdir()
    (source / "convert_hf_to_gguf.py").write_text("# converter\n")
    (binaries / "llama-quantize").write_text("#!/bin/sh\n")
    output = tmp_path / "out"

    def fake_run(command, check):
        if "llama-quantize" in str(command[0]):
            Path(command[2]).write_bytes(b"GGUF")
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)
    result = export_gguf(
        str(tmp_path / "merged"),
        output,
        llama_cpp_dir=str(source),
        llama_cpp_bin=str(binaries),
        quant_type="Q4_K_M",
    )
    assert result["quant_type"] == "Q4_K_M"
    assert result["bytes"] == 4
    assert (output / "model-q4_k_m.gguf").is_file()


def test_export_gguf_requires_converter(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="converter not found"):
        export_gguf(
            "model",
            tmp_path / "out",
            llama_cpp_dir=str(tmp_path / "missing"),
        )
