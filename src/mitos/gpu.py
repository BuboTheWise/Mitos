"""Cheap GPU/VRAM readout. Sysfs first. Never opens a GPU context.

CLI tools such as nvidia-smi are skipped unless MITOS_GPU_CLI=1, because they
can wake a discrete GPU and compete with a render job. Missing files are fine.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Any


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return None


def _sysfs_amd() -> dict[str, Any] | None:
    drm = Path("/sys/class/drm")
    if not drm.is_dir():
        return None
    for card in sorted(drm.glob("card[0-9]")):
        device = card / "device"
        busy = _read_text(device / "gpu_busy_percent")
        used = _read_text(device / "mem_info_vram_used")
        total = _read_text(device / "mem_info_vram_total")
        if busy is None and used is None:
            continue
        info: dict[str, Any] = {"vendor": "amd", "source": "sysfs"}
        try:
            if busy is not None:
                info["util_pct"] = float(busy)
            if used is not None:
                info["mem_used_mb"] = float(used) / (1024 * 1024)
            if total is not None:
                info["mem_total_mb"] = float(total) / (1024 * 1024)
        except ValueError:
            continue
        return info
    return None


def _cli_nvidia() -> dict[str, Any] | None:
    if os.environ.get("MITOS_GPU_CLI") != "1":
        return None
    nvidia = shutil.which("nvidia-smi")
    if not nvidia:
        return None
    try:
        proc = subprocess.run(
            [
                nvidia,
                "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu",
                "--format=csv,noheader,nounits",
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=1,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0 or not proc.stdout.strip():
        return None
    parts = [p.strip() for p in proc.stdout.strip().splitlines()[0].split(",")]
    if len(parts) < 4:
        return None
    try:
        return {
            "vendor": "nvidia",
            "source": "cli",
            "util_pct": float(parts[0]),
            "mem_used_mb": float(parts[1]),
            "mem_total_mb": float(parts[2]),
            "temp_c": float(parts[3]),
        }
    except ValueError:
        return None


def read_gpu_vitals() -> dict[str, Any] | None:
    return _sysfs_amd() or _cli_nvidia()


def format_gpu_vitals(vitals: dict[str, Any] | None) -> str:
    if not vitals:
        return "GPU stats skipped"
    util = vitals.get("util_pct")
    used = vitals.get("mem_used_mb")
    total = vitals.get("mem_total_mb")
    bits = ["GPU"]
    if util is not None:
        bits.append(f"{float(util):.0f}%")
    if used is not None and total is not None:
        level = "HIGH" if float(total) and float(used) / float(total) >= 0.9 else "OK"
        bits.append(f"VRAM {float(used):.0f}/{float(total):.0f} MB [{level}]")
    elif used is not None:
        bits.append(f"VRAM {float(used):.0f} MB")
    if vitals.get("temp_c") is not None:
        bits.append(f"{float(vitals['temp_c']):.0f}C")
    return "  ".join(bits)


class GpuWidget:
    def refresh(self) -> str:
        return format_gpu_vitals(read_gpu_vitals())
