#!/usr/bin/env python3
"""Build a source tarball and optional Textual wheelhouse for air-gapped installs."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    dist = ROOT / "dist"
    vendor = ROOT / "vendor" / "wheels"
    dist.mkdir(exist_ok=True)
    vendor.mkdir(parents=True, exist_ok=True)
    subprocess.check_call([sys.executable, "-m", "pip", "install", "build"], cwd=ROOT)
    subprocess.check_call([sys.executable, "-m", "build", "--sdist", "--wheel"], cwd=ROOT)
    subprocess.check_call(
        [
            sys.executable,
            "-m",
            "pip",
            "download",
            "textual>=0.86,<9",
            "-d",
            str(vendor),
        ]
    )
    print(f"source dist in {dist}")
    print(f"optional textual wheels in {vendor}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
