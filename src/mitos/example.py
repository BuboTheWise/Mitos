"""Reference Mitos app with a mock engine."""

from __future__ import annotations

import argparse
import json
from typing import Any

from mitos.action import KeyHint, NextAction
from mitos.adapter import StepAdapter
from mitos.app import MitosApp
from mitos.engine import TableEngine, next_payload
from mitos.logs import WangpLogParser
from mitos.remedies import Remedy, RemedyRegistry
from mitos.render import run_app
from mitos.steps import Step, StepModel


class ExampleAdapter:
    tool = "example"

    def __init__(self, state: dict[str, Any]) -> None:
        self.state = state

    def load_steps(self, snapshot: dict[str, Any] | None = None) -> StepModel:
        data = snapshot or self.state
        rows = data.get("steps") or [
            {"id": "plan", "number": 1, "label": "Plan", "status": "done", "needs_work": False},
            {"id": "draft", "number": 2, "label": "Draft", "status": "pending", "needs_work": True},
            {"id": "review", "number": 3, "label": "Review", "status": "pending", "needs_work": True},
            {"id": "render", "number": 4, "label": "Render", "status": "pending", "needs_work": True},
        ]
        model = StepModel.from_iterable(rows)
        model.open_on_first_needing_work()
        return model

    def current_step_id(self) -> str:
        return self.load_steps().active_id or "draft"


def example_table(snapshot: dict[str, Any], steps: StepModel) -> NextAction:
    active = steps.active()
    step_id = active.id if active else "draft"
    pending = [item for item in snapshot.get("items") or [] if item.get("status") != "passed"]
    if step_id == "review":
        return NextAction(
            kind="review",
            step_id="review",
            title="Review drafts",
            what="Approve or redo each draft before the expensive render",
            why="A bad draft would waste GPU time on the next step",
            how_many=len(pending) or 1,
            eta_s=60,
            command="mitos-example next --json",
            needs_confirm=False,
            keys=[KeyHint("enter", "Open review"), KeyHint("s", "Run current step only")],
        )
    if not pending and step_id == "render":
        return NextAction(
            kind="done",
            step_id="render",
            title="Done",
            what="Nothing left to run",
            why="All items passed",
            how_many=0,
            command="mitos-example next --json",
            keys=[KeyHint("q", "Detach")],
        )
    return NextAction(
        kind="run_step",
        step_id=step_id,
        title=f"Run {step_id}",
        what=f"Run only the {step_id} step",
        why="s never chains into the next step",
        how_many=len(pending) or 1,
        eta_s=120,
        command=f"mitos-example run --step {step_id}",
        needs_confirm=True,
        keys=[
            KeyHint("enter", "Run next action"),
            KeyHint("s", "Run current step only"),
            KeyHint("l", "Toggle raw log"),
            KeyHint("q", "Detach"),
        ],
    )


class ExampleApp(MitosApp):
    tool = "example"

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        super().__init__(config)
        self.state = {
            "steps": [
                {"id": "plan", "number": 1, "label": "Plan", "status": "done", "needs_work": False},
                {"id": "draft", "number": 2, "label": "Draft", "status": "pending", "needs_work": True},
                {"id": "review", "number": 3, "label": "Review", "status": "pending", "needs_work": True},
                {"id": "render", "number": 4, "label": "Render", "status": "pending", "needs_work": True},
            ],
            "items": [
                {"id": "shot-01", "status": "pending"},
                {"id": "shot-02", "status": "failed", "error_code": "BLACK_FRAMES"},
            ],
        }
        self._adapter = ExampleAdapter(self.state)
        self._engine = TableEngine(
            snapshot_fn=lambda: self.state,
            steps_fn=self._adapter.load_steps,
            table=example_table,
            run_fn=self._run_step,
            tool=self.tool,
        )

    def step_adapter(self) -> StepAdapter:
        return self._adapter

    def next_engine(self) -> TableEngine:
        return self._engine

    def remedy_registry(self) -> RemedyRegistry:
        return RemedyRegistry(
            [
                Remedy(
                    "BLACK_FRAMES",
                    "The clip is black.",
                    "Check the still, then redo only the failed items.",
                )
            ]
        )

    def log_parsers(self) -> list[WangpLogParser]:
        return [WangpLogParser()]

    def _run_step(self) -> dict[str, Any]:
        step = self._adapter.current_step_id()
        return {"ok": True, "step": step, "chained": False, "message": f"Ran {step} only."}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mitos-example")
    parser.add_argument("command", nargs="?", default="tui", choices=["tui", "next", "run"])
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--plain", action="store_true")
    parser.add_argument("--ui", choices=["curses", "textual", "plain"], default=None)
    parser.add_argument("--step", default=None)
    args = parser.parse_args(argv)
    app = ExampleApp()
    if args.command == "next":
        payload = next_payload(app.next_engine(), app.tool)
        print(json.dumps(payload, indent=2))
        return 0 if payload.get("ok") else 1
    if args.command == "run":
        print(json.dumps(app.next_engine().run_current_step(), indent=2))
        return 0
    return run_app(app, plain=args.plain, ui=args.ui)


if __name__ == "__main__":
    raise SystemExit(main())
