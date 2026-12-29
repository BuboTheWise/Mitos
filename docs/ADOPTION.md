# Adopting Mitos

Opsis and Melos stay independent repositories. Each tool inherits Mitos. App code does not move into Mitos.

## Shared rules

1. Pin `mitos` at git tag `v0.1.0`.
2. On a Pithos box, install the stdlib core from the vendored wheel or source tarball. Do not require Textual on BC-250.
3. Subclass `MitosApp`. Supply only steps, decision table, remedies, and parsers.
4. Keep every existing expert key.
5. Add `<tool> next --json` using the same engine as the TUI banner.
6. Default renderer: curses. `--ui textual` only when the extra is installed. `--plain` or no TTY selects plain mode.
7. CI runs `mitos.testing.check_app`.
8. Generic TUI behaviour changes go to Mitos first, then the pin is bumped.

## Melos

Melos steps: Validate, Produce, Verify.

1. Add the pin:

```fish
# pyproject.toml
# dependencies include: mitos @ git+https://github.com/BuboTheWise/Mitos.git@v0.1.0
```

Offline:

```fish
python3 -m pip install --no-index --find-links vendor/wheels mitos
```

2. Add `src/melos/mitos_adapter.py` with `MelosAdapter`, `melos_table`, and `MelosApp(MitosApp)`.
3. Change `class MelosApp` so the dashboard inherits `MitosApp` for the contract, while the existing Textual dashboard remains available as `--ui textual`.
4. Default `melos tui` uses the Mitos curses renderer on BC-250. Keep keys `s r 1 2 3 space enter i l c n b x q f ?`.
5. Add `melos next --json`.
6. Point GPU readout at `mitos.gpu` (sysfs, skipped if missing).
7. Add `tests/test_mitos_conformance.py` that calls `check_app(MelosApp(...))`.
8. Keep `melos tui --snapshot` working without a TTY.

## Opsis

Wait until the phase 1 TUI fixes land (open on the first step needing work, confirm modal, stale hashes). Then rebase.

Opsis steps: Plan, Keyframes, Produce, Assemble.

1. Pin Mitos the same way as Melos.
2. Add `src/opsis/mitos_adapter.py` with `OpsisAdapter`, `opsis_table`, and `OpsisApp(MitosApp)`.
3. Open on the first step that needs work. If phase 1 already did this, keep that behaviour and route it through `StepModel.open_on_first_needing_work`.
4. Keep keys `s r 1-4 space enter i v b c p P l f x q ?`.
5. Add `opsis next --json`.
6. Confirm before Produce when the launch is long. `s` still runs only the current step.
7. Stale stills and clips use `mitos.stale` hashes. Passing fresh work stays.
8. Conformance test in CI.

## What stays in each tool

- Storyboard, job schema, QA, assemble, produce, personas, sonic profiles.
- Tool-specific table columns and inspectors.
- Tool-specific CLI verbs other than `next --json` and renderer flags.

## What Mitos owns

The contract, `MitosApp`, step model, next-action engine, remedy registry, log summarizer, job reattach helper, update check, curses/plain/optional Textual renderers, and the conformance kit.
