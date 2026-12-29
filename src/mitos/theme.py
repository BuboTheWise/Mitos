"""High-contrast theme. Status is always a word, never colour alone."""

from __future__ import annotations

from typing import Any

HIGH_CONTRAST: dict[str, str] = {
    "background": "#000000",
    "foreground": "#ffffff",
    "active": "#ffff00",
    "done": "#00ff00",
    "failed": "#ff5555",
    "stale": "#ffaa00",
    "pending": "#cccccc",
    "banner": "#ffffff",
    "border": "#ffffff",
}

STATUS_WORDS = {
    "pending": "PENDING",
    "active": "ACTIVE",
    "done": "DONE",
    "stale": "STALE",
    "failed": "FAILED",
    "blocked": "BLOCKED",
    "review": "REVIEW",
    "passed": "PASSED",
    "running": "RUNNING",
    "queued": "QUEUED",
    "reused": "REUSED",
}


def status_label(status: str | None) -> str:
    key = str(status or "pending").lower()
    return STATUS_WORDS.get(key, key.upper())


def apply_theme(app: Any) -> None:
    """Apply the high-contrast Textual theme when the app supports it."""
    css = """
    Screen { background: #000000; color: #ffffff; }
    #mitos-steps { color: #ffffff; text-style: bold; }
    #mitos-next { background: #ffffff; color: #000000; text-style: bold; }
    #mitos-update { background: #ffff00; color: #000000; text-style: bold; }
    #mitos-footer { color: #ffffff; }
    """
    existing = getattr(app, "CSS", "") or ""
    app.CSS = existing + css
    if hasattr(app, "theme"):
        try:
            app.theme = "textual-ansi"
        except Exception:
            pass
