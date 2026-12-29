"""Detached jobs that survive SSH drops and reboots, then reattach.

Generalised from the Opsis and Melos job-status controllers: a new session,
a pid plus start-time record, a log file, and reattach by reading that record.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mitos.checkpoint import atomic_write_json

JOB_NAME = ".tui-job.json"
LOG_NAME = ".tui-job.log"


def pid_alive(pid: int, start_time: str | None = None) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    stat = Path(f"/proc/{pid}/stat")
    if not stat.exists():
        return True
    try:
        text = stat.read_text(encoding="utf-8")
        state = text.split(")")[-1].split()[0]
        if state == "Z":
            return False
        if start_time is not None:
            current = text.split(")")[-1].split()[19]
            if str(current) != str(start_time):
                return False
    except (OSError, IndexError):
        return True
    return True


def proc_start_time(pid: int) -> str | None:
    try:
        text = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
        return text.split(")")[-1].split()[19]
    except (OSError, IndexError):
        return None


def read_job(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return doc if isinstance(doc, dict) else None


def last_log_line(path: Path) -> str | None:
    if not path.is_file():
        return None
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return None
    for line in reversed(lines):
        if line.strip():
            return line.strip()[:240]
    return None


class JobRunner:
    def __init__(self, out_dir: str | Path) -> None:
        self.out_dir = Path(out_dir)
        self.job_path = self.out_dir / JOB_NAME
        self.log_path = self.out_dir / LOG_NAME
        self.proc: subprocess.Popen[Any] | None = None

    def start(self, argv: list[str], extra: dict[str, Any] | None = None) -> dict[str, Any]:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.log_path.write_text("", encoding="utf-8")
        log_handle = self.log_path.open("ab")
        kwargs: dict[str, Any] = {
            "shell": False,
            "stdin": subprocess.DEVNULL,
            "stdout": log_handle,
            "stderr": subprocess.STDOUT,
            "env": {**os.environ, "PYTHONUNBUFFERED": "1"},
        }
        if os.name == "posix":
            kwargs["start_new_session"] = True
        self.proc = subprocess.Popen(argv, **kwargs)
        log_handle.close()
        job = {
            "pid": self.proc.pid,
            "command": list(argv),
            "started_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "log_path": str(self.log_path),
            "start_time": proc_start_time(self.proc.pid),
            "alive": True,
        }
        if extra:
            job.update(extra)
        atomic_write_json(self.job_path, job)
        return job

    def reattach(self) -> dict[str, Any] | None:
        job = read_job(self.job_path)
        if not job:
            return None
        pid = int(job.get("pid") or 0)
        if not pid_alive(pid, job.get("start_time")):
            stale = dict(job)
            stale["alive"] = False
            stale["stale"] = True
            try:
                atomic_write_json(self.job_path, stale)
            except OSError:
                pass
            return None
        return job

    def detach(self) -> None:
        self.proc = None

    def stop(self) -> None:
        job = read_job(self.job_path) or {}
        pid = int(job.get("pid") or (self.proc.pid if self.proc else 0) or 0)
        if pid and pid_alive(pid, job.get("start_time")):
            try:
                os.killpg(pid, signal.SIGTERM)
            except (OSError, ProcessLookupError, PermissionError):
                try:
                    os.kill(pid, signal.SIGTERM)
                except OSError:
                    pass
        self.proc = None


def job_status(out_dir: str | Path, reattach_command: str | None = None) -> dict[str, Any]:
    root = Path(out_dir)
    job = read_job(root / JOB_NAME) or {}
    pid = int(job.get("pid") or 0)
    alive = pid_alive(pid, job.get("start_time")) if pid else False
    log_path = Path(str(job.get("log_path") or (root / LOG_NAME)))
    command = reattach_command or f"reattach --out-dir {root}"
    return {
        "ok": True,
        "out_dir": str(root),
        "worker_pid": pid or None,
        "worker_alive": alive,
        "detached": bool(alive),
        "last_log_line": last_log_line(log_path),
        "reattach_command": command,
        "stop_command": f"kill {pid}" if pid and alive else None,
        "started_at": job.get("started_at"),
    }
