"""Select curses (default), Textual (opt-in), or plain (no TTY / --plain)."""

from __future__ import annotations

import os
import sys
from typing import Any

from mitos.app import MitosApp


def textual_available() -> bool:
    try:
        import textual  # noqa: F401
    except ImportError:
        return False
    return True


def select_renderer(
    *,
    plain: bool = False,
    ui: str | None = None,
    config: dict[str, Any] | None = None,
    stdin_tty: bool | None = None,
    stdout_tty: bool | None = None,
) -> str:
    if plain:
        return "plain"
    in_tty = sys.stdin.isatty() if stdin_tty is None else stdin_tty
    out_tty = sys.stdout.isatty() if stdout_tty is None else stdout_tty
    if not in_tty or not out_tty:
        return "plain"
    requested = (ui or (config or {}).get("ui") or os.environ.get("MITOS_UI") or "curses").lower()
    if requested == "plain":
        return "plain"
    if requested == "textual":
        if textual_available():
            return "textual"
        return "curses"
    return "curses"


def run_app(
    app: MitosApp,
    *,
    plain: bool = False,
    ui: str | None = None,
) -> int:
    kind = select_renderer(plain=plain, ui=ui, config=app.config)
    if kind == "plain":
        from mitos.plain import run_plain

        return run_plain(app)
    if kind == "textual":
        from mitos.textual_ui import run_textual

        return run_textual(app)
    from mitos.curses_ui import run_curses

    return run_curses(app)
