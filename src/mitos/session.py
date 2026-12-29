"""Toolkit-agnostic UI session shared by curses, Textual, and plain renderers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from mitos.action import NextAction
from mitos.app import MitosApp
from mitos.budget import MIN_REFRESH_S
from mitos.failures import group_failures
from mitos.gpu import format_gpu_vitals, read_gpu_vitals
from mitos.logs import LogSummarizer
from mitos.updates import check_for_update


class Session:
    def __init__(self, app: MitosApp) -> None:
        self.app = app
        self.summarizer = LogSummarizer(app.log_parsers())
        self.show_raw = False
        self.message = ""
        self.confirm_pending: NextAction | None = None
        self._log_offset = 0
        self.refresh_s = max(MIN_REFRESH_S, float(getattr(app, "refresh_s", MIN_REFRESH_S)))

    def snapshot(self) -> dict[str, Any]:
        engine = self.app.next_engine()
        steps = engine.steps()
        action = engine.decide()
        groups = group_failures(engine.snapshot().get("items") or [], self.app.remedy_registry())
        update = check_for_update(self.app.repo_root())
        return {
            "tool": self.app.tool,
            "steps": steps,
            "action": action,
            "groups": groups,
            "update": update,
            "gpu": format_gpu_vitals(read_gpu_vitals()),
            "log": self.summarizer.render(),
            "message": self.message,
            "footer": self.footer_text(action),
        }

    def footer_text(self, action: NextAction, width: int = 80) -> str:
        hints = action.keys or self.app.valid_keys()
        parts = [f"{hint.key} {hint.label}" for hint in hints]
        text = "  ".join(parts)
        if width < 60:
            return text[: max(0, width - 1)]
        return text

    def tail_log(self) -> None:
        path = self.app.log_path()
        if path is None or not Path(path).is_file():
            return
        log_path = Path(path)
        try:
            with log_path.open("rb") as handle:
                handle.seek(self._log_offset)
                chunk = handle.read()
                self._log_offset = handle.tell()
        except OSError:
            return
        if not chunk:
            return
        for line in chunk.decode("utf-8", errors="replace").splitlines():
            self.summarizer.feed(line)

    def toggle_log(self) -> None:
        self.show_raw = self.summarizer.toggle_raw()

    def request_run(self) -> str:
        action = self.app.next_engine().decide()
        if action.needs_confirm or action.destructive or (action.how_many or 0) >= 8:
            self.confirm_pending = action
            return (
                f"CONFIRM: {action.what} ({action.how_many or 0} items). "
                "Press y to run this step only, n to cancel."
            )
        return self.run_current_step()

    def confirm(self, yes: bool) -> str:
        pending = self.confirm_pending
        self.confirm_pending = None
        if not yes or pending is None:
            self.message = "Cancelled."
            return self.message
        return self.run_current_step()

    def run_current_step(self) -> str:
        result = self.app.next_engine().run_current_step()
        self.message = str(result.get("message") or "Ran current step only.")
        return self.message

    def render_lines(self, width: int = 80, height: int = 24) -> list[str]:
        data = self.snapshot()
        steps = data["steps"]
        action: NextAction = data["action"]
        lines = [
            f"{self.app.tool}  Ariadne thread",
            steps.render_line() if width >= 60 else f"ACTIVE Step {steps.active().number if steps.active() else '?'} {steps.active().label if steps.active() else ''}",
            action.banner_text() if width >= 60 else f"Next: {action.what}  Enter=run",
        ]
        if data["update"].available:
            lines.append(data["update"].banner()[:width])
        lines.append(data["gpu"])
        for group in data["groups"]:
            remedy = group.remedy.action if group.remedy else ""
            lines.append(f"FAIL {group.code} x{len(group.item_ids)}  {remedy}"[:width])
        lines.append(self.summarizer.render())
        if self.message:
            lines.append(self.message[:width])
        lines.append(self.footer_text(action, width=width))
        clipped = [line[:width] for line in lines]
        if height and len(clipped) > height:
            clipped = clipped[: height - 1] + [clipped[-1][:width]]
        return clipped
