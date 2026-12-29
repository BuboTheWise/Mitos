"""Group failures by error code and attach a remedy."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable

from mitos.remedies import Remedy, RemedyRegistry


@dataclass
class FailureGroup:
    code: str
    item_ids: list[str] = field(default_factory=list)
    remedy: Remedy | None = None

    def to_dict(self) -> dict[str, Any]:
        remedy = self.remedy
        return {
            "code": self.code,
            "count": len(self.item_ids),
            "item_ids": list(self.item_ids),
            "remedy": None
            if remedy is None
            else {"code": remedy.code, "summary": remedy.summary, "action": remedy.action},
        }


def extract_code(item: dict[str, Any]) -> str:
    for key in ("error_code", "code", "failure_code"):
        value = item.get(key)
        if value:
            return str(value)
    error = str(item.get("error") or "").strip()
    if not error:
        return "UNKNOWN"
    token = error.split()[0].strip(":,")
    if token.isupper() or "_" in token:
        return token
    return error[:80]


def group_failures(
    items: Iterable[dict[str, Any]],
    registry: RemedyRegistry | None = None,
) -> list[FailureGroup]:
    registry = registry or RemedyRegistry()
    buckets: dict[str, list[str]] = {}
    for item in items:
        status = str(item.get("status") or "")
        if status != "failed" and not item.get("error") and not item.get("error_code"):
            continue
        if status and status not in {"failed", "error"} and not item.get("error_code"):
            if status != "failed":
                continue
        code = extract_code(item)
        buckets.setdefault(code, []).append(str(item.get("id") or "?"))
    groups = []
    for code, ids in buckets.items():
        groups.append(FailureGroup(code=code, item_ids=ids, remedy=registry.get(code)))
    groups.sort(key=lambda group: (-len(group.item_ids), group.code))
    return groups
