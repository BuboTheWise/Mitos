# Mitos design contract

This is the unified standard every BuboTheWise TUI inherits. Mitos is the contract and the shared renderers. Opsis and Melos keep their own app code and subclass `MitosApp`.

Baseline: a headless AMD BC-250 with 16 GB unified memory, a ~9B model often loaded, media jobs running, often air-gapped, often used over SSH from a small slow terminal. Bigger machines inherit the same contract.

Machine-readable copy: [`src/mitos/interface.json`](../src/mitos/interface.json) (`mitos-interface/1`).

## Inheritance

- Tools subclass `MitosApp`.
- Each tool supplies a `StepAdapter`, a `NextActionEngine` (decision table), a `RemedyRegistry`, and `LogParser`s.
- Generic behaviour comes from Mitos. Nothing else of Opsis or Melos moves into Mitos.
- `mitos.testing.check_app` is the conformance kit each tool's CI runs.

## Renderers

| Renderer | When | Dependencies |
|---|---|---|
| curses | default on a TTY, including BC-250 | stdlib |
| plain | `--plain`, or no TTY | stdlib |
| Textual | `--ui textual` or config, and `mitos[textual]` installed | optional extra |

All three implement this contract and pass the same conformance kit.

Core modules (spec, engine, remedies, logs, jobs, update check, `next --json`, curses, plain) use zero third-party dependencies.

## Resource budget

- Idle TUI under ~50 MB RSS and under ~1% CPU.
- Refresh no faster than 1 Hz by default.
- Tail logs incrementally by file offset.
- Never open a GPU context or touch VRAM.
- GPU stats come from cheap sysfs reads, skipped if unavailable. CLI GPU tools stay off unless `MITOS_GPU_CLI=1`.
- Never compete with the render job.

## Terminals

- Work at 80x24.
- Degrade at 60 columns: shorter step line, shorter next-action line.
- No truecolor required. No mouse required. Mouse remains optional on the Textual extra.
- High contrast. Status is a word (`ACTIVE`, `FAILED`, `STALE`), never colour alone.

## Guided path

1. Numbered steps. Exactly one active step, marked with `>` `STEP` words and brackets.
2. Open on the first step that needs work.
3. Next-action banner in plain English: what, how many, rough ETA, why. Enter runs it.
4. Confirm before long or destructive work. `y` runs the current step only. `n` cancels.
5. `s` runs only the current step and never chains steps. Help states this.
6. Stale detection by input hashes. Passing non-stale work is never overwritten.
7. Failures grouped by cause, each with a remedy.
8. Review gate (approve or redo per item) before expensive downstream steps.
9. Contextual footer shows only the valid keys, labelled in words.
10. Human log summary by default. `l` toggles the raw log.
11. Update-available banner on launch with the exact command. Never auto-update.
12. Mouse-clickable tabs and buttons on the optional Textual renderer.
13. `--plain` linear mode for phone SSH and screen readers.
14. Detached jobs survive SSH drops and reboots, then reattach.
15. Atomic checkpointing (temp file, fsync, replace).
16. The same engine is exposed as `<tool> next --json` so a ~9B Hermes agent follows the identical path.

## Next-action schema

`mitos-next/1` requires: `schema`, `kind`, `step_id`, `title`, `what`, `how_many`, `eta_s`, `why`, `command`, `needs_confirm`, `destructive`, `keys`, plus `tool`, `active_step`, and `steps`.

## Keys

| Key | Label |
|---|---|
| Enter | Run next action |
| s | Run current step only |
| r | Redo marked items |
| l | Toggle raw log |
| q | Detach, keep job running |
| x | Stop job |
| ? | Help |

Tools keep their expert keys. The footer shows only keys that are valid now.

## Before / After

A real Opsis session:

- The TUI opened on Produce, so `s` launched 45 shots from stale stills.
- `s` and `r` were unclear, and `s` kept stale work.
- `P` silently required exactly 3 marked shots.
- One root-cause bug appeared as 15 separate failures, and the QA column was truncated.
- The raw backend log flooded the side pane.
- The human lost track of the steps.

After Mitos:

- The TUI opens on Keyframes if stills are missing or stale.
- The banner says what Enter will do, how many items, ETA, and why.
- `s` runs Keyframes only. Help says so. A confirm modal appears before a long launch.
- Stale stills are detected by input hash. Passing fresh stills stay.
- Failures collapse to one cause with a remedy.
- The side pane shows a human log summary. `l` reveals the raw log.
- `opsis next --json` returns the same next action the banner shows.

## Python floor

Pithos ships CPython 3.14 on CachyOS. Mitos requires Python `>=3.10` so the same package also runs on the Opsis and Melos floors, and installs on the Pithos system interpreter.
