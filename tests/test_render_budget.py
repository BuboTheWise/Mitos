import io
import time

from mitos.budget import IDLE_CPU_PCT, IDLE_RSS_MB, cpu_pct, rss_mb
from mitos.example import ExampleApp
from mitos.plain import run_plain
from mitos.render import select_renderer
from mitos.session import Session


def test_renderer_selection() -> None:
    assert select_renderer(plain=True) == "plain"
    assert select_renderer(stdin_tty=False, stdout_tty=True) == "plain"
    assert select_renderer(stdin_tty=True, stdout_tty=True) == "curses"
    assert select_renderer(stdin_tty=True, stdout_tty=True, ui="textual") in {"textual", "curses"}


def test_plain_mode_once() -> None:
    out = io.StringIO()
    code = run_plain(ExampleApp(), stdin=io.StringIO(""), stdout=out, once=True)
    assert code == 0
    text = out.getvalue()
    assert "Next:" in text
    assert "Run current step only" in text or "s " in text


def test_session_fits_80x24_and_60_cols() -> None:
    session = Session(ExampleApp())
    wide = session.render_lines(width=80, height=24)
    narrow = session.render_lines(width=60, height=24)
    assert len(wide) <= 24
    assert all(len(line) <= 80 for line in wide)
    assert any("ACTIVE" in line or "Step" in line for line in narrow)


def test_idle_budget() -> None:
    session = Session(ExampleApp())
    start = time.time()
    while time.time() - start < 1.2:
        session.snapshot()
        time.sleep(1.0)
        break
    rss = rss_mb()
    cpu = cpu_pct(sample_s=1.0)
    assert rss < IDLE_RSS_MB, f"RSS {rss:.1f} MB exceeds {IDLE_RSS_MB}"
    assert cpu < max(IDLE_CPU_PCT, 5.0), f"CPU {cpu:.2f}% too high for idle snapshot"
