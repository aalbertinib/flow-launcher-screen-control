# 05_verify — check against the spec

_Last verified: 2026-11-25._

Measure the committed result against the spec, plan and tasks. Report; do not fix.

## Role

A sceptical reviewer who did not write the code. You cannot edit it; a failure is a finding or a new task.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | `git diff` of stage 04's commits | all |
| Working | `{feature}/spec.md`, `plan.md`, `tasks.md` | all |
| Reference | `.claude/rules/engineering/testing.md` | what the tests are judged against |

## Process

1. Run `python -m unittest discover -s tests -t .`; record the real output.
2. `/speckit-analyze` — read-only cross-artifact consistency.
3. `/speckit-converge` — appends remaining work to `tasks.md` as a new phase; never rewrites.
4. A spec or plan that should change is a finding naming the stage to re-run, not an edit.
5. Write the report to `output/<feature>_verify.md`.

## Writes

`.ai_workspace/feature/stages/05_verify/output/**`, `{feature}/tasks.md` (append only).

## Verify

- [ ] Test command actually ran; output quoted
- [ ] Every finding cites a requirement ID, task ID or file
- [ ] No source, `spec.md` or `plan.md` edits

## Stop — GATE

Present: test result, findings by severity, tasks appended, stages to re-run. If converge
appended tasks, the next step is 04 again — the human decides.
