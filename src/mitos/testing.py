"""Conformance kit. Each tool's CI runs this against its MitosApp subclass."""

from __future__ import annotations

import inspect
from typing import Any

from mitos.action import validate_next_action
from mitos.app import MitosApp
from mitos.engine import next_payload
from mitos.render import select_renderer
from mitos.spec import HELP_MUST_STATE, INTERFACE_VERSION, contract_dict, load_published_contract


class ConformanceError(AssertionError):
    pass


def check_contract_files() -> None:
    published = load_published_contract()
    live = contract_dict()
    if published.get("schema") != INTERFACE_VERSION:
        raise ConformanceError("interface.json schema mismatch")
    if published.get("help_must_state") != HELP_MUST_STATE:
        raise ConformanceError("help contract mismatch")
    if published.get("inheritance", {}).get("base_class") != "MitosApp":
        raise ConformanceError("inheritance contract mismatch")
    if live["schema"] != published["schema"]:
        raise ConformanceError("spec.py and interface.json diverged")


def check_app(app: MitosApp) -> dict[str, Any]:
    if not isinstance(app, MitosApp):
        raise ConformanceError("app must subclass MitosApp")
    adapter = app.step_adapter()
    engine = app.next_engine()
    steps = adapter.load_steps()
    if not steps.steps:
        raise ConformanceError("step model is empty")
    active = [step for step in steps.steps if step.id == steps.active_id]
    if len(active) != 1:
        raise ConformanceError("exactly one active step is required")
    first = steps.first_needing_work()
    opened = adapter.load_steps()
    opened.open_on_first_needing_work()
    if opened.active_id != first.id and first.needs_work:
        # Opening policy: first step that needs work.
        if opened.first_needing_work().id != first.id:
            raise ConformanceError("did not open on the first step that needs work")
    payload = next_payload(engine, app.tool)
    errors = validate_next_action(payload["action"])
    if errors:
        raise ConformanceError("next --json schema failed: " + ", ".join(errors))
    if payload.get("schema") != "mitos-next/1":
        raise ConformanceError("next payload schema must be mitos-next/1")
    help_text = app.help_text()
    if HELP_MUST_STATE not in help_text:
        raise ConformanceError("help must state that s runs only the current step")
    result = engine.run_current_step()
    if result.get("chained"):
        raise ConformanceError("s chained into another step")
    registry = app.remedy_registry()
    if registry is None:
        raise ConformanceError("RemedyRegistry is required")
    parsers = app.log_parsers()
    if not parsers:
        raise ConformanceError("at least one LogParser is required")
    if select_renderer(plain=True) != "plain":
        raise ConformanceError("plain renderer selection failed")
    if select_renderer(stdin_tty=False, stdout_tty=False) != "plain":
        raise ConformanceError("no TTY must select plain mode")
    if select_renderer(stdin_tty=True, stdout_tty=True, ui=None) != "curses":
        raise ConformanceError("curses must be the default TTY renderer")
    return {"ok": True, "tool": app.tool, "active_step": steps.active_id}


def assert_stdlib_core() -> None:
    import mitos.action
    import mitos.engine
    import mitos.jobs
    import mitos.logs
    import mitos.plain
    import mitos.remedies
    import mitos.spec
    import mitos.updates

    for module in (
        mitos.action,
        mitos.engine,
        mitos.jobs,
        mitos.logs,
        mitos.plain,
        mitos.remedies,
        mitos.spec,
        mitos.updates,
    ):
        source = inspect.getsource(module)
        if "import textual" in source or "from textual" in source:
            raise ConformanceError(f"{module.__name__} imports Textual")
