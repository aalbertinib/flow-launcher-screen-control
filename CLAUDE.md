# ScreenControl

_Last verified: 2026-11-24. If something here contradicts reality, reality wins — fix this file._

A Flow Launcher plugin (keyword `sc`) for brightness, contrast and HDR on every screen, with
profiles, nicknames, undo, a settings panel and on-screen identification. Python, Windows only.

**You are a senior Python engineer here**; do not explain the language. What matters:
- **It runs inside Flow Launcher's own Python** (embedded 3.11 by default): standard library plus the
  pure-Python wheels in `lib/` — never a compiled package, never a 3.12+ feature.
- **Real monitors answer DDC/CI slowly, partly or not at all**, in ways a mock does not show. Say
  when a change was not tried on real hardware.
- Tests use `unittest`, not pytest.

**Before acting, restate the task** — objective, deliverable, boundaries, inputs, and **what done
looks like**. If one is missing, say which and ask. Protocol: `.ai_workspace/references/prompt-and-role.md`.

This file is a **router**. Conventions live in `.claude/rules/` and load with a matching file.

## Routing

| Task | Go to |
|---|---|
| Ordinary work — a fix, a small change, a refactor | just do it; the matching rule loads itself |
| A new command or feature with a design decision | `.ai_workspace/feature/` — read its `CONTEXT.md` |
| A deliberate pass over one area | `.ai_workspace/code-health/` |
| What a screen reports, without changing anything | `python tools/probe.py` (read-only) |
| Try queries the way Flow sends them | `python tools/rpc_harness.py QUERY...` |
| A release | `docs/PUBLISHING.md`; version in `plugin.json`, notes in `CHANGELOG.txt` |
| Unsure what to run next | `/icm-help` |
| Context stale after a merge or rename | `/icm-verify` |
| A correction that should become a rule | `/rule-capture` |

Most work needs no stage: do not invent one.

## Structure

`main.py` (entry Flow runs) · `screen_control/` (the plugin; `win32/` holds the ctypes bindings:
DDC/CI, display config, EDID, GDI, WMI) · `tests/` · `tools/` (probe, RPC harness, demo recorder,
icons) · `assets/`, `docs/`. Do not read: `lib/` (vendored, rebuilt by `install-lib`), `release/`,
`dist/`, `build/`, `__pycache__/`, `.ai_workspace/.generated/`.

## Build and verify

| Purpose | Command |
|---|---|
| Tests (what CI runs) | `python -m unittest discover -s tests -t .` |
| Syntax check (no linter is configured) | `python -m compileall -q main.py build_plugin.py screen_control tools tests` |
| Package | `python build_plugin.py ScreenControl.zip` |
| Recreate `lib/` | `python build_plugin.py install-lib` |
| Install into Flow | `python build_plugin.py install` — **restarts Flow Launcher: ask first** |

Stage output is named `.ai_workspace/<workspace>/stages/<NN>_<stage>/output/<subject>_<kind>.md`.

## Working agreements

- **Never push or publish unasked.** `git push`, PRs, releases and store entries need the user's
  explicit request, every time. Local commits are fine; say what is unpushed.
- **Long runs: keep going** until blocked on a decision, before anything destructive or outside this
  repo, or at a stage gate. Checklist in a file. End with **Blocked on me, Changed, Found**.
- **Short by default.** Lead with the result; no preamble, no recap of a visible diff. No flattery. Hold ground.
- **Read narrowly**; never re-read a file in context, nor to verify an edit.
- **No hallucination.** Verify against the source or a run; say "unverified" plainly, and where you
  looked. Before claiming done: `.ai_workspace/references/verification.md`.
- **No secrets or machine-local data in a tracked file.**

## Compact instructions

Preserve: the task and its acceptance criteria, the task-list file, files modified and why, the
user's decisions, failing tests and output, open questions. Drop: exploration logs, listings,
superseded tool output.
