# 03_migrate — one feature, written as built

_Last verified: 2026-11-25._

Extract (or update) **the active feature**: `spec.md`, `plan.md`, `tasks.md` and `extract.json` in
`specs/NNN-name/`. One feature per run.

## Role

A reviewer reconstructing the spec a feature would have had. Writes what the code and tests show;
everything else is a question.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | the feature's row in `01_scan/output/scan.md` | that row |
| Working | the feature's source and test files | those files |
| Working | `{feature}/spec.md`, `plan.md`, `tasks.md`, `extract.json` | update mode only |
| Working | the feature's row in `04_drift/output/drift.md` | update mode only |
| Reference | `.specify/memory/constitution.md` | all |
| Skip | other features' folders | |

## Process

1. **Pointer first:** write `.specify/feature.json` → `{"feature_directory": "specs/NNN-name"}`.
2. `spec-extractor` agent, mode `migrate` (or `update`): a draft of each artifact with
   `file:line` evidence, gaps as `[NEEDS CLARIFICATION: …]`, and the evidence file list.
3. Show the draft (update: the diff). **Write nothing until the user says yes.**
4. Run `/speckit-brownfield-migrate` with the ICM-mode arguments — it writes into the active
   feature, `status: migrated`, tasks ticked where the code exists.
5. `icm extract record specs/NNN-name --evidence <files…>` writes `extract.json` (commit + files).

## Writes

`.specify/feature.json`, `{feature}/spec.md`, `plan.md`, `tasks.md`, `extract.json`, and
`.ai_workspace/brownfield/stages/03_migrate/output/**`. Never source, never another feature.

## Verify

- [ ] Every requirement and success criterion cites `file:line`
- [ ] Nothing the code does not show is stated as fact
- [ ] Unticked tasks are real gaps (no test, no error path), each named
- [ ] `extract.json` lists every file the spec relies on

## Stop — GATE

Show the paths, the open `[NEEDS CLARIFICATION]` count and the gaps. Next: the next feature, or
`/icm-spec continue` on this one (clarify answers the questions).
