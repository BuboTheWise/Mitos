"""StepAdapter protocol: each tool maps its own pipeline onto StepModel."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from mitos.steps import StepModel


@runtime_checkable
class StepAdapter(Protocol):
    tool: str

    def load_steps(self, snapshot: dict[str, Any] | None = None) -> StepModel:
        """Build the numbered step model from tool state."""

    def current_step_id(self) -> str:
        """Return the active step id after opening on the first step that needs work."""
