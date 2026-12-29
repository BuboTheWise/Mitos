"""Default stdlib curses renderer for BC-250. Works at 80x24, degrades at 60 cols."""

from __future__ import annotations

import curses
from typing import Any

from mitos.app import MitosApp
from mitos.session import Session


def _safe_add(stdscr: Any, row: int, text: str, attr: int = 0) -> None:
    height, width = stdscr.getmaxyx()
    if row < 0 or row >= height:
        return
    clipped = text[: max(0, width - 1)]
    try:
        stdscr.addnstr(row, 0, clipped.ljust(max(0, width - 1)), width - 1, attr)
    except curses.error:
        pass


def run_curses(app: MitosApp) -> int:
    session = Session(app)

    def _loop(stdscr: Any) -> int:
        curses.curs_set(0)
        stdscr.nodelay(False)
        stdscr.timeout(int(session.refresh_s * 1000))
        if curses.has_colors():
            curses.start_color()
            curses.use_default_colors()
            curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)
            curses.init_pair(2, curses.COLOR_YELLOW, curses.COLOR_BLACK)
        while True:
            session.tail_log()
            height, width = stdscr.getmaxyx()
            stdscr.erase()
            lines = session.render_lines(width=width, height=height)
            for index, line in enumerate(lines):
                attr = curses.A_BOLD
                if index == 2:
                    attr = curses.color_pair(1) | curses.A_BOLD if curses.has_colors() else curses.A_REVERSE
                elif index == 1:
                    attr = curses.color_pair(2) | curses.A_BOLD if curses.has_colors() else curses.A_BOLD
                _safe_add(stdscr, index, line, attr)
            stdscr.refresh()
            key = stdscr.getch()
            if key == -1:
                continue
            if key in (ord("q"), 27):
                return 0
            if session.confirm_pending:
                if key in (ord("y"), ord("Y")):
                    session.confirm(True)
                elif key in (ord("n"), ord("N"), 27):
                    session.confirm(False)
                continue
            if key in (curses.KEY_ENTER, 10, 13):
                session.message = session.request_run()
            elif key == ord("s"):
                session.message = session.request_run()
            elif key == ord("l"):
                session.toggle_log()
            elif key == ord("?"):
                session.message = app.help_text().splitlines()[1]
            elif ord("1") <= key <= ord("9"):
                try:
                    app.next_engine().steps().select(chr(key))
                except Exception:
                    session.message = "No such step."
        return 0

    return int(curses.wrapper(_loop) or 0)
