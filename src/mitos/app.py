"""MitosApp: toolkit-agnostic base class every tool inherits."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from mitos.action import KeyHint
from mitos.adapter import StepAdapter
from mitos.engine import NextActionEngine
from mitos.logs import LogParser, WangpLogParser
from mitos.remedies import RemedyRegistry
from mitos.spec import HELP_MUST_STATE, KEY_BINDINGS


class MitosApp:
    """Base class. Tools supply steps, decision table, remedies, and parsers."""

    tool = "mitos"
    refresh_s = 1.0

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self.config = dict(config or {})

    def repo_root(self) -> Path:
        return Path(self.config.get("repo") or Path.cwd())

    def log_path(self) -> Path | None:
        value = self.config.get("log_path")
        return Path(value) if value else None

    def step_adapter(self) -> StepAdapter:
        raise NotImplementedError("tool must supply a StepAdapter")

    def next_engine(self) -> NextActionEngine:
        raise NotImplementedError("tool must supply a NextActionEngine")

    def remedy_registry(self) -> RemedyRegistry:
        return RemedyRegistry()

    def log_parsers(self) -> list[LogParser]:
        return [WangpLogParser()]

    def extra_keys(self) -> list[KeyHint]:
        return []

    def valid_keys(self) -> list[KeyHint]:
        keys = [KeyHint(item["key"], item["label"]) for item in KEY_BINDINGS]
        keys.extend(self.extra_keys())
        return keys

    def help_text(self) -> str:
        lines = [
            f"{self.tool} help",
            HELP_MUST_STATE,
            "Enter runs the next action.",
            "l toggles the raw log. q detaches and leaves the job running.",
        ]
        for hint in self.valid_keys():
            lines.append(f"  {hint.key:<8} {hint.label}")
        return "\n".join(lines)

    def persist_review(self, item_id: str, decision: str) -> None:
        """Tools override to persist approve/redo decisions."""
        return None
