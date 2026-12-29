"""Human log summaries with pluggable parsers, including WanGP denoise progress."""

from __future__ import annotations

import re
from typing import Any, Protocol, runtime_checkable

WANGP_STEP_RE = re.compile(
    r"\[(?P<step>\d+)\s*/\s*(?P<steps>\d+)\]"
    r"(?:\s*Sliding Window\s*(?P<window>\d+)\s*/\s*(?P<windows>\d+))?"
    r"(?:\s*-\s*(?P<stage>[^|\r\n]+))?"
    r"(?:\|\s*Phase\s*(?P<phase>\d+)\s*/\s*(?P<phases>\d+)\s*(?P<phase_name>[^\r\n]+))?",
    re.IGNORECASE,
)
WINDOW_RE = re.compile(r"Sliding Window\s*(\d+)\s*/\s*(\d+)", re.IGNORECASE)
PHASE_RE = re.compile(r"Phase\s*(\d+)\s*/\s*(\d+)\s*([^\r\n|]+)", re.IGNORECASE)
LOAD_RE = re.compile(r"(loading|preload|vram|model load|loaded model)", re.IGNORECASE)


@runtime_checkable
class LogParser(Protocol):
    name: str

    def parse(self, line: str) -> dict[str, Any] | None:
        """Return structured progress, or None if the line is not recognised."""


class WangpLogParser:
    name = "wangp"

    def parse(self, line: str) -> dict[str, Any] | None:
        return parse_wangp_progress(line)


def parse_wangp_progress(line: str) -> dict[str, Any] | None:
    text = " ".join(str(line or "").replace("\r", " ").split())
    if not text:
        return None
    info: dict[str, Any] = {"raw": text, "parser": "wangp"}
    match = WANGP_STEP_RE.search(text)
    if match:
        info["step"] = int(match.group("step"))
        info["steps"] = int(match.group("steps"))
        if match.group("window"):
            info["window"] = int(match.group("window"))
            info["windows"] = int(match.group("windows"))
        if match.group("stage"):
            info["stage"] = match.group("stage").strip(" -")
        if match.group("phase"):
            info["phase"] = int(match.group("phase"))
            info["phases"] = int(match.group("phases"))
            info["phase_name"] = (match.group("phase_name") or "").strip()
    window = WINDOW_RE.search(text)
    if window and "window" not in info:
        info["window"] = int(window.group(1))
        info["windows"] = int(window.group(2))
    phase = PHASE_RE.search(text)
    if phase and "phase" not in info:
        info["phase"] = int(phase.group(1))
        info["phases"] = int(phase.group(2))
        info["phase_name"] = phase.group(3).strip()
    if LOAD_RE.search(text):
        info["loading"] = True
        info.setdefault("stage", "model load")
    if len(info) <= 2:
        return None
    return info


def format_inner_progress(info: dict[str, Any] | None) -> str:
    if not info:
        return "idle"
    parts: list[str] = []
    if info.get("loading") and not info.get("step"):
        parts.append("model load / VRAM preload")
    if info.get("window") and info.get("windows"):
        parts.append(f"window {info['window']}/{info['windows']}")
    if info.get("step") and info.get("steps"):
        parts.append(f"denoise {info['step']}/{info['steps']}")
    if info.get("phase_name"):
        parts.append(str(info["phase_name"]))
    elif info.get("stage"):
        parts.append(str(info["stage"]))
    return " · ".join(parts) if parts else str(info.get("raw") or "working")


class LogSummarizer:
    def __init__(self, parsers: list[LogParser] | None = None) -> None:
        self.parsers = list(parsers or [WangpLogParser()])
        self.last: dict[str, Any] | None = None
        self.raw_lines: list[str] = []
        self.show_raw = False

    def feed(self, line: str) -> dict[str, Any] | None:
        text = str(line or "").rstrip()
        if text:
            self.raw_lines.append(text)
        parsed = None
        for parser in self.parsers:
            parsed = parser.parse(text)
            if parsed:
                self.last = parsed
                break
        return parsed

    def toggle_raw(self) -> bool:
        self.show_raw = not self.show_raw
        return self.show_raw

    def summary(self, failures: int = 0, eta: str = "--") -> dict[str, str]:
        headline = format_inner_progress(self.last)
        progress = ""
        if self.last and self.last.get("step") and self.last.get("steps"):
            progress = f"{self.last['step']}/{self.last['steps']}"
        return {
            "headline": headline,
            "progress": progress or "idle",
            "eta": eta,
            "failures": str(failures),
        }

    def render(self, failures: int = 0, eta: str = "--") -> str:
        if self.show_raw:
            return "\n".join(self.raw_lines[-40:]) or "(empty log)"
        data = self.summary(failures=failures, eta=eta)
        return (
            f"Log summary: {data['headline']}  progress {data['progress']}  "
            f"ETA {data['eta']}  failures {data['failures']}  (press l for raw log)"
        )
