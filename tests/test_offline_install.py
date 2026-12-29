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
    probe = (
        "import sys\n"
        f"sys.path.insert(0, {str(target)!r})\n"
        "import mitos, mitos.plain, mitos.curses_ui\n"
        "print(mitos.__version__)\n"
        "print('textual' in sys.modules)\n"
    )
    out = subprocess.check_output([sys.executable, "-c", probe], text=True)
    lines = [line.strip() for line in out.splitlines() if line.strip()]
    assert lines[0] == "0.1.0"
    assert lines[1] == "False"
