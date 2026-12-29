"""Resource budget helpers for the BC-250 baseline."""

from __future__ import annotations

import os
import time
from pathlib import Path

IDLE_RSS_MB = 50.0
IDLE_CPU_PCT = 1.0
MIN_REFRESH_S = 1.0


def rss_mb(pid: int | None = None) -> float:
    target = pid or os.getpid()
    status = Path(f"/proc/{target}/status")
    try:
        for line in status.read_text(encoding="utf-8").splitlines():
            if line.startswith("VmRSS:"):
                kb = float(line.split()[1])
                return kb / 1024.0
    except (OSError, IndexError, ValueError):
        return 0.0
    return 0.0


def cpu_pct(sample_s: float = 1.0, pid: int | None = None) -> float:
    target = pid or os.getpid()
    stat_path = Path(f"/proc/{target}/stat")

    def _ticks() -> int:
        text = stat_path.read_text(encoding="utf-8")
        parts = text.split(")")[-1].split()
        return int(parts[11]) + int(parts[12])

    try:
        clk = os.sysconf("SC_CLK_TCK")
        start = _ticks()
        time.sleep(sample_s)
        end = _ticks()
    except (OSError, IndexError, ValueError):
        return 0.0
    used = max(0, end - start) / float(clk or 100)
    return (used / sample_s) * 100.0
