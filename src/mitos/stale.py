"""Stale detection by input hashes. Passing non-stale work is never overwritten."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Iterable


def hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hash_text(text: str) -> str:
    return hash_bytes(text.encode("utf-8"))


def hash_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hash_inputs(paths: Iterable[str | Path], extra: dict[str, Any] | None = None) -> str:
    digest = hashlib.sha256()
    for path in paths:
        item = Path(path)
        digest.update(str(item.name).encode("utf-8"))
        if item.is_file():
            digest.update(hash_file(item).encode("ascii"))
        else:
            digest.update(b"missing")
    if extra:
        digest.update(json.dumps(extra, sort_keys=True, default=str).encode("utf-8"))
    return digest.hexdigest()


def is_stale(recorded_hash: str | None, current_hash: str | None) -> bool:
    if not recorded_hash or not current_hash:
        return True
    return recorded_hash != current_hash


def should_overwrite(*, status: str, recorded_hash: str | None, current_hash: str | None) -> bool:
    """Return True only when work is missing, failed, or stale.

    Passing work whose input hash still matches is kept.
    """
    if status == "passed" and not is_stale(recorded_hash, current_hash):
        return False
    if status == "reused" and not is_stale(recorded_hash, current_hash):
        return False
    return True
