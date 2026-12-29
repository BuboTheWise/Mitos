"""Numbered step model: exactly one active step, open on the first that needs work."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable

from mitos.spec import STEP_STATUSES

NEEDS_WORK = {"pending", "stale", "failed", "blocked", "review", "active"}


@dataclass
class Step:
    id: str
    number: int
    label: str
    status: str = "pending"
    needs_work: bool = True

    def marker(self, active: bool) -> str:
        word = self.status.upper()
        prefix = ">" if active else " "
        suffix = "<" if active else " "
        return f"{prefix}Step {self.number} {self.label} [{word}]{suffix}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "number": self.number,
            "label": self.label,
            "status": self.status,
            "needs_work": self.needs_work,
        }


@dataclass
class StepModel:
    steps: list[Step] = field(default_factory=list)
    active_id: str | None = None

    def __post_init__(self) -> None:
        self._normalize()

    def _normalize(self) -> None:
        numbered: list[Step] = []
        for index, step in enumerate(self.steps, start=1):
            status = step.status if step.status in STEP_STATUSES else "pending"
            numbered.append(
                Step(
                    id=step.id,
                    number=step.number or index,
                    label=step.label,
                    status=status,
                    needs_work=step.needs_work if status != "done" else False,
                )
            )
        self.steps = numbered
        if not self.steps:
            self.active_id = None
            return
        if self.active_id not in {step.id for step in self.steps}:
            self.active_id = self.first_needing_work().id
        self._set_single_active()

    def _set_single_active(self) -> None:
        for step in self.steps:
            if step.id == self.active_id:
                if step.status in {"pending", "done"}:
                    step.status = "active" if step.needs_work or step.status != "done" else step.status
                if step.status == "pending":
                    step.status = "active"
            elif step.status == "active":
                step.status = "pending" if step.needs_work else "done"

    def first_needing_work(self) -> Step:
        for step in self.steps:
            if step.needs_work or step.status in NEEDS_WORK - {"active"}:
                return step
        return self.steps[-1]

    def open_on_first_needing_work(self) -> Step:
        step = self.first_needing_work()
        self.active_id = step.id
        self._set_single_active()
        return step

    def select(self, step_id: str) -> Step:
        for step in self.steps:
            if step.id == step_id or str(step.number) == str(step_id):
                self.active_id = step.id
                self._set_single_active()
                return step
        raise KeyError(step_id)

    def active(self) -> Step | None:
        for step in self.steps:
            if step.id == self.active_id:
                return step
        return None

    def render_line(self) -> str:
        parts = [step.marker(step.id == self.active_id) for step in self.steps]
        return " -> ".join(parts)

    def to_dict(self) -> dict[str, Any]:
        return {
            "active_id": self.active_id,
            "steps": [step.to_dict() for step in self.steps],
        }

    @classmethod
    def from_iterable(cls, rows: Iterable[dict[str, Any]], active_id: str | None = None) -> "StepModel":
        steps = [
            Step(
                id=str(row["id"]),
                number=int(row.get("number") or 0),
                label=str(row.get("label") or row["id"]),
                status=str(row.get("status") or "pending"),
                needs_work=bool(row.get("needs_work", row.get("status") != "done")),
            )
            for row in rows
        ]
        model = cls(steps=steps, active_id=active_id)
        if active_id is None:
            model.open_on_first_needing_work()
        return model
