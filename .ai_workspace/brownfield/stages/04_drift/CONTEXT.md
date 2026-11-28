# 04_drift — specs the code moved past

_Last verified: 2026-11-25._

## Role

A sceptical auditor. A spec is stale when the files it was extracted from changed; you find which,
say how, and propose the update. You do not edit specs.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | `icm extract drift --json` | all |
| Working | each stale feature's `spec.md`, and `git diff <commit>..HEAD -- <evidence>` | stale ones only |
| Reference | `.specify/memory/constitution.md` | for `/speckit-brownfield-validate` |
| Skip | fresh features | |

## Process

1. `icm extract drift --json`: per extracted feature, evidence files changed, missing, or
   uncommitted since its `extract.json` commit. That list is fact, not judgement.
2. `/speckit-brownfield-validate` (read-only): constitution and config drift.
3. `spec-extractor` agent, mode `drift`, on the stale features only: which requirements the diff
   breaks, adds or leaves alone, with `file:line`.

## Writes

`.ai_workspace/brownfield/stages/04_drift/output/drift.md` only.

## Verify

- [ ] Every stale feature from step 1 is in the report
- [ ] Each proposed change cites the diff line behind it
- [ ] A change that is a new feature, not drift, is marked for `feature/`

## Stop — GATE

Show the report. Fixes run in `03_migrate` (`/icm-extract update <feature>`), one per run.
