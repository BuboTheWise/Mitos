import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WHEEL = ROOT / "vendor" / "wheels" / "mitos-0.1.0-py3-none-any.whl"


def test_vendored_wheel_installs_offline(tmp_path: Path) -> None:
    assert WHEEL.is_file()
    target = tmp_path / "site"
    subprocess.check_call(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--no-index",
            "--find-links",
            str(WHEEL.parent),
            "--target",
            str(target),
            str(WHEEL),
        ]
    )
    env = dict(**{k: v for k, v in __import__("os").environ.items()})
    env["PYTHONPATH"] = str(target)
    out = subprocess.check_output(
        [sys.executable, "-c", "import mitos, mitos.plain, mitos.curses_ui; print(mitos.__version__)"],
        text=True,
        env=env,
    )
    assert "0.1.0" in out
    textual = subprocess.run(
        [sys.executable, "-c", "import textual"],
        check=False,
        capture_output=True,
        text=True,
        env=env,
    )
    assert textual.returncode != 0
