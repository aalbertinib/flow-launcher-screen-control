# 01_scan — what is here

_Last verified: 2026-11-25._

A read of the codebase: its profile (stack, structure, conventions, commands) and an inventory of
the features worth a spec, each with the files that implement and test it. Nothing in the project
changes.

## Role

An engineer new to the codebase, mapping it before touching it. Reports what the files show and
marks what they do not.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | build files, top-level source and test folders | structure, not every file |
| Working | `README*`, `ARCHITECTURE*`, `CONTRIBUTING*`, `docs/adr*` | if they exist |
| Reference | `CLAUDE.md`, `.claude/rules/` | already loaded / auto-loads |
| Reference | `specs/` | only to see what is already specced |
| Skip | `.specify/scripts`, `.specify/templates`, vendored and generated code | not the project's own |

## Process

1. Run `/speckit-brownfield-scan` (read-only) for the project profile.
2. Hand the profile to the `spec-extractor` agent, mode `inventory`: features with boundaries
   (source, tests, API surface, data), `file:line` evidence and a confidence each.
3. Merge into one report; list features already under `specs/` as **already specced**.

## Writes

`.ai_workspace/brownfield/stages/01_scan/output/scan.md` only.

## Verify

- [ ] Every feature names its files; none is a whole source root
- [ ] Each feature has a proposed `specs/NNN-name` (next free number, kebab-case)
- [ ] Confidence below *high* says why
- [ ] No file outside `output/` changed

## Stop — GATE

Show the inventory. The user removes, merges, renames or reorders features in `scan.md` — that list
is what `03_migrate` works through.
