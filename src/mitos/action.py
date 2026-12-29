"""Next-action schema shared by the TUI, plain mode, and ``next --json``."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from mitos.spec import NEXT_ACTION_REQUIRED, NEXT_KINDS

SCHEMA = "mitos-next-action/1"


@dataclass
class KeyHint:
    key: str
    label: str

    def to_dict(self) -> dict[str, str]:
        return {"key": self.key, "label": self.label}


@dataclass
class NextAction:
    kind: str
    step_id: str
    title: str
    what: str
    why: str
    how_many: int | None = None
    eta_s: float | None = None
    command: str = ""
    needs_confirm: bool = False
    destructive: bool = False
    keys: list[KeyHint] = field(default_factory=list)
    schema: str = SCHEMA

    def banner_text(self) -> str:
        count = "n/a" if self.how_many is None else str(self.how_many)
        eta = "unknown" if self.eta_s is None else _format_eta(self.eta_s)
        return (
            f"Next: {self.what}  |  {count} item(s)  |  ETA {eta}  |  {self.why}  "
            f"|  Press Enter to run"
        )

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["keys"] = [hint.to_dict() if isinstance(hint, KeyHint) else hint for hint in self.keys]
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "NextAction":
        keys = []
        for item in data.get("keys") or []:
            if isinstance(item, KeyHint):
                keys.append(item)
            elif isinstance(item, dict):
                keys.append(KeyHint(key=str(item.get("key") or ""), label=str(item.get("label") or "")))
        return cls(
            kind=str(data.get("kind") or "run_step"),
            step_id=str(data.get("step_id") or ""),
            title=str(data.get("title") or ""),
            what=str(data.get("what") or data.get("title") or ""),
            why=str(data.get("why") or ""),
            how_many=data.get("how_many"),
            eta_s=data.get("eta_s"),
            command=str(data.get("command") or ""),
            needs_confirm=bool(data.get("needs_confirm")),
            destructive=bool(data.get("destructive")),
            keys=keys,
            schema=str(data.get("schema") or SCHEMA),
        )


def validate_next_action(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for key in NEXT_ACTION_REQUIRED:
        if key not in data:
            errors.append(f"missing {key}")
    kind = data.get("kind")
    if kind not in NEXT_KINDS:
        errors.append(f"invalid kind {kind!r}")
    if not isinstance(data.get("keys"), list):
        errors.append("keys must be a list")
    return errors


def _format_eta(seconds: float) -> str:
    total = max(0, int(seconds))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours:d}h {minutes:02d}m"
    if minutes:
        return f"{minutes:d}m {secs:02d}s"
    return f"{secs:d}s"
