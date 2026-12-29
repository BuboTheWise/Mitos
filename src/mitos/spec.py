"""Versioned, toolkit-agnostic Mitos interface contract.

The same contract is published as ``interface.json``. Renderers may be Textual,
stdlib curses, or plain line mode. App code stays in each tool repository.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

INTERFACE_VERSION = "mitos-interface/1"
PACKAGE_VERSION = "0.1.0"

STEP_STATUSES = (
    "pending",
    "active",
    "done",
    "stale",
    "failed",
    "blocked",
    "review",
)

NEXT_KINDS = (
    "run_step",
    "review",
    "confirm",
    "fix",
    "wait",
    "done",
)

NEXT_ACTION_REQUIRED = (
    "schema",
    "kind",
    "step_id",
    "title",
    "what",
    "how_many",
    "eta_s",
    "why",
    "command",
    "needs_confirm",
    "destructive",
    "keys",
)

KEY_BINDINGS: tuple[dict[str, str], ...] = (
    {"key": "enter", "label": "Run next action", "scope": "guided"},
    {"key": "s", "label": "Run current step only", "scope": "guided"},
    {"key": "r", "label": "Redo marked items", "scope": "expert"},
    {"key": "l", "label": "Toggle raw log", "scope": "guided"},
    {"key": "q", "label": "Detach, keep job running", "scope": "guided"},
    {"key": "x", "label": "Stop job", "scope": "expert"},
    {"key": "f", "label": "Refresh from disk", "scope": "expert"},
    {"key": "?", "label": "Help", "scope": "guided"},
    {"key": "space", "label": "Mark or unmark item", "scope": "expert"},
    {"key": "1-9", "label": "Switch numbered step", "scope": "expert"},
    {"key": "Y", "label": "Yolo run", "scope": "guided"},
)

FOOTER_RULES = {
    "show_only_valid_keys": True,
    "label_in_words": True,
    "never_color_alone": True,
}

HELP_MUST_STATE = "s runs only the current step and never chains steps"

UPDATE_BANNER = {
    "on_launch": True,
    "auto_update": False,
    "show_exact_command": True,
}

PLAIN_MODE = {
    "flag": "--plain",
    "linear": True,
    "screen_reader": True,
    "phone_ssh": True,
}

THEME_RULES = {
    "name": "mitos-high-contrast",
    "never_color_alone": True,
    "status_words": True,
}

NEXT_JSON_SCHEMA = {
    "schema": "mitos-next/1",
    "required": list(NEXT_ACTION_REQUIRED) + ["tool", "active_step", "steps"],
}

LOG_SUMMARY_FORMAT = {
    "default": "human",
    "raw_toggle_key": "l",
    "fields": ["headline", "progress", "eta", "failures"],
}

SCREENS = (
    "confirm",
    "review",
    "failure_group",
    "help",
    "yolo_confirm",
)

YOLO_RUN = {
    "user_facing_name": "Yolo run",
    "implemented": False,
    "key": "Y",
    "confirm_start_key": "y",
    "cancel": "any other key",
    "best_effort": True,
    "skip_review_gates": True,
    "never_reroll_passing_non_stale": True,
    "budget_flag": "--budget",
    "budget_example": "8h",
    "stop_after_current_unit": True,
    "detached_job": True,
    "report_path": "<out>/yolo-report.json",
    "cli": "<tool> yolo <input> [--budget] [--json]",
    "renderers": ["curses", "plain"],
    "stdlib_only": True,
    "conformance_cases": [
        "Y opens confirm and does not start work",
        "y starts; any other key cancels",
        "plan starts at the first step that needs work",
        "passing non-stale work is not rerolled",
        "review-only steps are skipped and recorded",
        "best-effort is enabled",
        "ETA over budget is reported before start",
        "budget stop happens after the current unit",
        "one detached job survives quit and reattach",
        "resume keeps finished work",
        "yolo-report.json is atomic and matches TUI and next --json",
        "tool yolo --json matches the report schema",
        "curses and plain both support confirm, budget warning, and end report",
    ],
}


def contract_dict() -> dict[str, Any]:
    return {
        "schema": INTERFACE_VERSION,
        "package_version": PACKAGE_VERSION,
        "step_statuses": list(STEP_STATUSES),
        "next_kinds": list(NEXT_KINDS),
        "next_action_required": list(NEXT_ACTION_REQUIRED),
        "key_bindings": [dict(item) for item in KEY_BINDINGS],
        "footer_rules": dict(FOOTER_RULES),
        "help_must_state": HELP_MUST_STATE,
        "update_banner": dict(UPDATE_BANNER),
        "plain_mode": dict(PLAIN_MODE),
        "theme_rules": dict(THEME_RULES),
        "next_json_schema": dict(NEXT_JSON_SCHEMA),
        "log_summary_format": dict(LOG_SUMMARY_FORMAT),
        "screens": list(SCREENS),
        "yolo_run": dict(YOLO_RUN),
        "inheritance": {
            "base_class": "MitosApp",
            "tool_supplies": [
                "StepAdapter",
                "NextActionEngine",
                "RemedyRegistry",
                "LogParser",
            ],
            "app_code_stays_in_tool_repo": True,
        },
    }


def interface_json_path() -> Path:
    return Path(__file__).resolve().parent / "interface.json"


def load_published_contract() -> dict[str, Any]:
    return json.loads(interface_json_path().read_text(encoding="utf-8"))


def write_published_contract(path: Path | None = None) -> Path:
    target = path or interface_json_path()
    target.write_text(json.dumps(contract_dict(), indent=2) + "\n", encoding="utf-8")
    return target
