"""Linear --plain mode for phone SSH and screen readers."""

from __future__ import annotations

import sys
from typing import TextIO

from mitos.app import MitosApp
from mitos.session import Session


def run_plain(
    app: MitosApp,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    once: bool = False,
) -> int:
    inn = stdin or sys.stdin
    out = stdout or sys.stdout
    session = Session(app)
    while True:
        session.tail_log()
        for index, line in enumerate(session.render_lines(width=80, height=24), start=1):
            out.write(f"{index}. {line}\n")
        out.write("Command (Enter=run, s=step, l=log, q=quit): ")
        out.flush()
        if once:
            return 0
        raw = inn.readline()
        if raw == "":
            return 0
        cmd = raw.strip().lower()
        if cmd in {"q", "quit"}:
            return 0
        if cmd in {"", "enter", "s"}:
            if session.confirm_pending:
                session.confirm(True)
            else:
                msg = session.request_run()
                out.write(msg + "\n")
            continue
        if cmd == "y" and session.confirm_pending:
            out.write(session.confirm(True) + "\n")
            continue
        if cmd == "n" and session.confirm_pending:
            out.write(session.confirm(False) + "\n")
            continue
        if cmd == "l":
            session.toggle_log()
            continue
        if cmd in {"?", "h", "help"}:
            out.write(app.help_text() + "\n")
            continue
        out.write("Unknown command. Press ? for help.\n")
