"""Filesystem helpers for building and packaging generated projects."""
from __future__ import annotations

import io
import re
import shutil
import zipfile
from pathlib import Path


def slugify(text: str, max_len: int = 40) -> str:
    """Convert arbitrary text into a filesystem-safe slug."""
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    return (text or "project")[:max_len]


def ensure_dir(path: Path) -> Path:
    """Create a directory (and parents) if it does not exist."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_text(path: Path, content: str) -> None:
    """Write UTF-8 text to a file, creating parent directories."""
    ensure_dir(path.parent)
    path.write_text(content, encoding="utf-8")


def zip_directory(source_dir: Path) -> bytes:
    """Zip an entire directory into an in-memory bytes buffer."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in source_dir.rglob("*"):
            if file_path.is_file():
                zf.write(file_path, file_path.relative_to(source_dir.parent))
    buffer.seek(0)
    return buffer.read()


def remove_dir(path: Path) -> None:
    """Recursively delete a directory if it exists."""
    if path.exists():
        shutil.rmtree(path, ignore_errors=True)
