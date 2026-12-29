"""Remedy registry keyed by error code."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Remedy:
    code: str
    summary: str
    action: str


class RemedyRegistry:
    def __init__(self, remedies: Iterable[Remedy] | None = None) -> None:
        self._items: dict[str, Remedy] = {}
        for remedy in remedies or ():
            self.register(remedy)

    def register(self, remedy: Remedy) -> None:
        self._items[remedy.code] = remedy

    def get(self, code: str) -> Remedy:
        if code in self._items:
            return self._items[code]
        return Remedy(
            code=code,
            summary=f"No registered remedy for {code}.",
            action="Inspect the grouped failures, fix the shared cause, then redo only the failed items.",
        )

    def codes(self) -> list[str]:
        return sorted(self._items)
