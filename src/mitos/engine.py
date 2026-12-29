"""Next-action engine protocol. Each app supplies a decision-table function."""

from __future__ import annotations

from typing import Any, Callable, Protocol, runtime_checkable

from mitos.action import NextAction, validate_next_action
from mitos.steps import StepModel

DecisionTable = Callable[[dict[str, Any], StepModel], NextAction]


@runtime_checkable
class NextActionEngine(Protocol):
    def snapshot(self) -> dict[str, Any]:
        """Return the tool's current state."""

    def steps(self) -> StepModel:
        """Return the numbered step model."""

    def decide(self, snapshot: dict[str, Any] | None = None) -> NextAction:
        """Return the single next action for a human or a ~9B agent."""

    def run_current_step(self) -> dict[str, Any]:
        """Run only the current step. Never chain into the next step."""


class TableEngine:
    """Engine that delegates decisions to an app-supplied decision table."""

    def __init__(
        self,
        snapshot_fn: Callable[[], dict[str, Any]],
        steps_fn: Callable[[], StepModel],
        table: DecisionTable,
        run_fn: Callable[[], dict[str, Any]],
        tool: str,
    ) -> None:
        self._snapshot_fn = snapshot_fn
        self._steps_fn = steps_fn
        self._table = table
        self._run_fn = run_fn
        self.tool = tool

    def snapshot(self) -> dict[str, Any]:
        return self._snapshot_fn()

    def steps(self) -> StepModel:
        return self._steps_fn()

    def decide(self, snapshot: dict[str, Any] | None = None) -> NextAction:
        state = snapshot if snapshot is not None else self.snapshot()
        return self._table(state, self.steps())

    def run_current_step(self) -> dict[str, Any]:
        return self._run_fn()


def next_payload(engine: NextActionEngine, tool: str) -> dict[str, Any]:
    steps = engine.steps()
    action = engine.decide()
    payload = action.to_dict()
    payload.update(
        {
            "schema": "mitos-next/1",
            "ok": True,
            "tool": tool,
            "active_step": steps.active_id,
            "steps": steps.to_dict()["steps"],
            "action": action.to_dict(),
        }
    )
    errors = validate_next_action(action.to_dict())
    if errors:
        payload["ok"] = False
        payload["errors"] = errors
    return payload
