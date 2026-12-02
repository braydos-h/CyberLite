#!/usr/bin/env python3
"""Build a local, permitted-artifact reproducibility archive.

The archive contains source, tests, configs, manifests, documentation, the
paper sources, and committed results. It never includes model weights, raw
datasets, caches, credentials, or evaluation-only predictions.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tarfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

INCLUDE_PATHS = [
    "README.md",
    "GOALS.md",
    "CHANGELOG.md",
    "MODEL_CARD.md",
    "DATASET_CARD.md",
    "CITATION.cff",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "GOVERNANCE.md",
    "FUNDING.md",
    "AGENTS.md",
    "LICENSE",
    "NOTICE",
    "Makefile",
    "pyproject.toml",
    "requirements.txt",
    "requirements-dev.txt",
    "requirements-optional.txt",
    "cyberlite",
    "scripts",
    "tests",
    "configs",
    "docs",
    "data/manifests",
    "data/evaluation",
    "data/seed",
    "data/synthesis",
    "data/sources.yaml",
    "benchmarks",
    "results",
    "paper",
    "web/index.html",
    "web/assets",
    "web/README.md",
    "web/_headers",
    "web/robots.txt",
    "web/sitemap.xml",
]

EXCLUDE_PARTS = {
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    ".git",
    "runs",
    "models",
    "dist",
    "data/processed",
    "data/cache",
    "data/raw",
    "data/evaluation/seceval_v1.jsonl",
    "benchmarks/seceval/questions.json",
    ".venv",
    "web/.taste-skill",
    "web/.wrangler",
    "paper/main.pdf",
    "paper/main.log",
    "paper/main.aux",
    "paper/main.bbl",
    "paper/main.blg",
    "paper/main.fdb_latexmk",
    "paper/main.fls",
    "paper/main.out",
    "paper/main.xyd",
    "paper/main.synctex.gz",
    "paper/main.toc",
}


def _excluded(path: Path) -> bool:
    relative = path.relative_to(ROOT).as_posix()
    if any(part in EXCLUDE_PARTS for part in path.parts):
        return True
    return relative in EXCLUDE_PARTS


def _files() -> list[Path]:
    files: list[Path] = []
    for name in INCLUDE_PATHS:
        path = ROOT / name
        if path.is_file():
            if not _excluded(path):
                files.append(path)
        elif path.is_dir():
            for child in sorted(path.rglob("*")):
                if child.is_file() and not _excluded(child):
                    files.append(child)
    return sorted(set(files))


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def _git_commit() -> str | None:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def build_archive(out_dir: Path, version: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    files = _files()
    manifest = {
        "schema_version": 1,
        "version": version,
        "created_at": datetime.now(tz=UTC).isoformat(),
        "git_commit": _git_commit(),
        "files": [
            {
                "path": path.relative_to(ROOT).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": _sha256(path),
            }
            for path in files
        ],
        "excluded": [
            "model weights, adapters, GGUF files",
            "raw and processed datasets",
            "evaluation-only SecEval predictions",
            "caches, virtualenvs, credentials, host browser state",
        ],
    }
    manifest_path = out_dir / f"cyberlite-{version}-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    archive_path = out_dir / f"cyberlite-{version}.tar.gz"
    with tarfile.open(archive_path, "w:gz") as archive:
        for path in files:
            archive.add(path, arcname=f"cyberlite-{version}/{path.relative_to(ROOT)}")
        archive.add(manifest_path, arcname=f"cyberlite-{version}/ARCHIVE_MANIFEST.json")
    return archive_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="dist")
    parser.add_argument("--version", default="0.1.0")
    args = parser.parse_args(argv)
    archive = build_archive(Path(args.out), args.version)
    print(f"archive : {archive}")
    print(f"bytes   : {archive.stat().st_size}")
    print(f"manifest: {archive.with_name(archive.name.replace('.tar.gz', '-manifest.json'))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
