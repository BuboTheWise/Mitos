"""Mitos CLI: example TUI, next --json, and contract dump."""

from __future__ import annotations

import argparse
import json

from mitos.example import ExampleApp, main as example_main
from mitos.engine import next_payload
from mitos.spec import contract_dict


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mitos")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("contract", help="Print the machine-readable interface contract")
    next_p = sub.add_parser("next", help="Print the example next action")
    next_p.add_argument("--json", action="store_true")
    tui = sub.add_parser("tui", help="Open the example renderer")
    tui.add_argument("--plain", action="store_true")
    tui.add_argument("--ui", choices=["curses", "textual", "plain"], default=None)
    args = parser.parse_args(argv)
    if args.command == "contract":
        print(json.dumps(contract_dict(), indent=2))
        return 0
    if args.command == "next":
        payload = next_payload(ExampleApp().next_engine(), "example")
        print(json.dumps(payload, indent=2) if args.json else payload["action"]["what"])
        return 0
    if args.command == "tui":
        return example_main(["tui"] + (["--plain"] if args.plain else []) + (["--ui", args.ui] if args.ui else []))
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
