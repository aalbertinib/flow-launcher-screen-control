# 02_baseline — the constitution the code already follows

_Last verified: 2026-11-25._

## Role

A tech lead writing down the principles the codebase already obeys — only rules a reviewer could
check against a plan, each traced to something in the code.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | `.ai_workspace/brownfield/stages/01_scan/output/scan.md` | all |
| Working | `.specify/memory/constitution.md` | all, if it exists |
| Reference | `.claude/rules/` | auto-loads — do not restate it |
| Skip | `specs/`, source beyond spot checks | |

## Process

1. Run `/speckit-brownfield-bootstrap` with the ICM-mode arguments `/icm-extract baseline` passes.
2. It shows a plan; the agent drops from it every row outside **Writes** and puts them in
   `output/proposals.md` instead (template changes as text for a preset, an `AGENTS.md` idea as
   notes for the router or project rules).
3. An existing constitution is merged with a diff shown, never replaced.

## Writes

`.specify/memory/constitution.md` and `.ai_workspace/brownfield/stages/02_baseline/output/**`.
Never `AGENTS.md`, `CLAUDE.md`, `.specify/templates/` — the guard refuses them here.

## Verify

- [ ] Every principle cites what in the code it was derived from
- [ ] Nothing duplicates a rule in `.claude/rules/`
- [ ] Template and `AGENTS.md` ideas are in `output/proposals.md`, not written

## Stop — GATE

Show the constitution diff and the proposals. The user approves before any feature is migrated.
