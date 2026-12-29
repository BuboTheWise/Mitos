"""Confirm, review, and failure-group screen text. Renderers display these."""

from __future__ import annotations

from typing import Any, Callable

from mitos.action import NextAction
from mitos.failures import FailureGroup


def confirm_text(action: NextAction) -> str:
    kind = "destructive" if action.destructive else "long"
    return (
        f"Confirm {kind} work: {action.what}. "
        f"{action.how_many or 0} item(s). {action.why} "
        "Press y to run the current step only, n to cancel."
    )


def failure_group_text(groups: list[FailureGroup], width: int = 80) -> list[str]:
    lines = []
    for group in groups:
        remedy = group.remedy.action if group.remedy else "Inspect and redo failed items."
        ids = ",".join(group.item_ids[:8])
        extra = "" if len(group.item_ids) <= 8 else f" +{len(group.item_ids) - 8}"
        lines.append(f"FAIL {group.code} x{len(group.item_ids)} [{ids}{extra}] {remedy}"[:width])
    return lines


class ReviewState:
    def __init__(self, persist: Callable[[str, str], None] | None = None) -> None:
        self.decisions: dict[str, str] = {}
        self._persist = persist

    def decide(self, item_id: str, decision: str) -> None:
        if decision not in {"approve", "redo"}:
            raise ValueError("decision must be approve or redo")
        self.decisions[item_id] = decision
        if self._persist:
            self._persist(item_id, decision)

    def pending(self, item_ids: list[str]) -> list[str]:
        return [item_id for item_id in item_ids if item_id not in self.decisions]

    def to_dict(self) -> dict[str, Any]:
        return dict(self.decisions)
