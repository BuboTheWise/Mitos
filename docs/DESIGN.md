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

## Yolo run

User-facing name: **Yolo run**. This is an unattended run action. It is specified here and is not implemented in v0.1.0.

1. Key `Y` (capital) opens a confirm screen. The screen lists the planned steps and items, gives an ETA, and warns that review is skipped. `y` starts the run. Any other key cancels.
2. Planning walks the adapter steps in order, starting at the first step that needs work. Each step uses that step's existing start action with best-effort enabled. Passing, non-stale work is never rerolled. A step that is only a review gate is skipped and recorded as skipped.
3. An optional time budget (`--budget 8h`, also settable on the confirm screen) is compared with the ETA before start. If the ETA exceeds the budget, the confirm screen says so. When the budget is spent, the run stops cleanly after the current unit (shot or take), never mid-unit.
4. The run is one detached job using the existing job and reattach mechanism. It survives quit, SSH drop, and laptop reboot. After a power loss it resumes from the last checkpointed unit and does not overwrite finished work.
5. The end report is written atomically to `<out>/yolo-report.json` and shown in the TUI and in `next --json`. Per step it records passed, failed, and skipped counts, failures grouped by cause with the remedy, total time, and the final artifact path.
6. CLI parity: `<tool> yolo <input> [--budget] [--json]`, so a Hermes agent can trigger the same run.
7. Baseline is the BC-250. The action is stdlib only. The curses and plain renderers must support it.
8. Conformance cases, described here and not implemented yet:
   - `Y` opens the confirm screen and does not start work.
   - `y` starts; `n`, Escape, and any other key cancel.
   - The plan starts at the first step that needs work and never rerolls a passing non-stale item.
   - A review-only step is skipped and appears as skipped in the report.
   - Best-effort is enabled for each started step.
   - `--budget` below the ETA is reported before start.
   - Budget exhaustion stops after the current unit.
   - Quit or reattach leaves one detached job.
   - Resume after interrupt continues from the last checkpoint and keeps finished work.
   - `yolo-report.json` is written atomically and matches the TUI and `next --json` report.
   - `<tool> yolo --json` returns the same plan and report schema.
   - curses and `--plain` both show the confirm screen, budget warning, and end report.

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
| Y | Yolo run |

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

## Hardware status

Specified, not implemented in v0.1.0. Tools render on CUDA, ROCm, Intel XPU, Vulkan or CPU, so the shared TUI shows which engine is in use and reads GPU stats without vendor tools.

1. **Shared GPU reader.** `mitos.gpu` is the only GPU reader. Tools delete their own `ui_gpu.py` copies and import `read_gpu_vitals` and `format_gpu_vitals` from `mitos.gpu`. `read_gpu_vitals(root="/")` takes a root so tests can use fixture trees.
2. **AMD and BC-250.** Read `gpu_busy_percent`, `mem_info_vram_*` and `mem_info_gtt_*` under `/sys/class/drm/card*/device/`, and `temp1_input` from the card's `hwmon`. When `mem_info_vram_total` is below 2 GiB, the card uses shared memory: report `mem_info_gtt_used` and `mem_info_gtt_total` with `shared: true`.
3. **Intel.** For vendor `0x8086` on the `xe` or `i915` driver, report `vendor: intel`. With no dedicated memory counters, report system memory in use (`MemTotal - MemAvailable` from `/proc/meminfo`) with `shared: true`. Leave `util_pct` out when sysfs has none.
4. **Format.** Shared memory reads `MEM 6000/14000 MB [OK]` instead of `VRAM`. Missing fields are left out. The 90% `HIGH` mark is unchanged.
5. **Engine line.** `MitosApp.engine_status()` returns `None` (default) or `{engine, compute, profile, ready, limits, hint}`. `limits` is a list of short strings. `mitos.gpu.format_engine_status` renders `Engine sdcpp on vulkan (bc250-16g) | limits: 480p, no lip-sync`, or `Engine NOT READY: <hint>`. It sits on the line above the GPU line in every renderer. `None` hides it. The method reads config and files only and never starts an engine.
6. **Next action.** `next --json` carries the same object as optional `engine_status`, so an agent sees the limits too.
7. **Shared remedies.** `RemedyRegistry` starts with these codes. A tool may override any of them.

| Code | Summary | Action |
|---|---|---|
| `ENGINE_MISSING` | The render engine is not installed. | Run the tool's bootstrap, then retry. |
| `MODEL_MISSING` | A model file is missing. | Run bootstrap again to fetch missing models. |
| `GPU_UNAVAILABLE` | The GPU compute backend did not start. | Run doctor and check the GPU driver. |
| `OUT_OF_MEMORY` | The render ran out of memory. | Unload other models, lower quality, then retry. |
| `ENGINE_TIMEOUT` | The render took too long. | Lower quality or raise the timeout, then retry. |
| `ENGINE_FAILED` | The engine exited with an error. | Press l for the raw log. |

8. **Error mapping.** `mitos.remedies.classify_engine_error(text) -> str` maps engine output to one of those codes, case-insensitively, first match wins: `out of memory`, `outofmemory`, `failed to allocate`, `cannot allocate` give `OUT_OF_MEMORY`; `timed out`, `timeout` give `ENGINE_TIMEOUT`; `no vulkan`, `no cuda`, `device lost`, `hip error`, `cuda error` give `GPU_UNAVAILABLE`; `model not found`, `checkpoint` with `missing` give `MODEL_MISSING`; anything else gives `ENGINE_FAILED`.
9. **Progress parsers.** `mitos.logs` adds three parsers beside `WangpLogParser`, all returning `step` and `steps`: `SdcppLogParser` for `|===>   | 2/3 - 10.0s/it`, `TqdmLogParser` for `50%|#####     | 10/20 [` (ComfyUI and ACE-Step), and `AceCppLogParser` for `[DiT] Step 3/8 t=0.500`. ANSI escapes are stripped first. Tools return the parser for the active engine from `log_parsers()`.

## Python floor

Pithos ships CPython 3.14 on CachyOS. Mitos requires Python `>=3.10` so the same package also runs on the Opsis and Melos floors, and installs on the Pithos system interpreter.
