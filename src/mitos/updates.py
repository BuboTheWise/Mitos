"""Offline-safe update check: local HEAD versus origin/main. Never auto-updates."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class UpdateStatus:
    available: bool
    local: str | None
    remote: str | None
    command: str
    offline: bool
    message: str

    def banner(self) -> str:
        if not self.available:
            return ""
        return f"UPDATE AVAILABLE  {self.message}  Run: {self.command}"


def _git(repo: Path, *args: str) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=3,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip() or None


def check_for_update(repo: str | Path | None = None, remote_ref: str = "origin/main") -> UpdateStatus:
    root = Path(repo or Path.cwd())
    local = _git(root, "rev-parse", "HEAD")
    remote = _git(root, "rev-parse", remote_ref)
    command = f"git -C {root} fetch origin main; and git -C {root} merge --ff-only origin/main"
    if local is None:
        return UpdateStatus(
            available=False,
            local=None,
            remote=None,
            command=command,
            offline=True,
            message="Not a git checkout, or git is unavailable.",
        )
    if remote is None:
        return UpdateStatus(
            available=False,
            local=local,
            remote=None,
            command=command,
            offline=True,
            message="origin/main is not available locally; staying offline.",
        )
    if local == remote:
        return UpdateStatus(
            available=False,
            local=local,
            remote=remote,
            command=command,
            offline=False,
            message="Up to date with origin/main.",
        )
    return UpdateStatus(
        available=True,
        local=local,
        remote=remote,
        command=command,
        offline=False,
        message=f"Local {local[:8]} differs from origin/main {remote[:8]}.",
    )
