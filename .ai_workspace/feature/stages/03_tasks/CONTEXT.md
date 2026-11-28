# 03_tasks — ordered task list

_Last verified: 2026-11-25._

Derive the task list from the approved plan. Mechanical — a cheaper model is fine.

## Role

A planner deriving an ordered, testable task list from the plan and nothing else.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | `{feature}/plan.md`, `data-model.md`, `contracts/` | all |
| Working | `{feature}/spec.md` | user stories and priorities |
| Skip | source | the plan already decided what it touches |

## Process

1. `/speckit-tasks`.
2. Each task names its file paths, inside `screen_control` or `tests` — the only roots
   stage 04 can write.
3. Size tasks so a batch of a few fits one reviewable commit.

## Writes

`{feature}/tasks.md` only.

## Verify

- [ ] Every plan item has at least one task; no task without a plan item
- [ ] Every path is under `screen_control` or `tests`
- [ ] Test tasks precede the code they pin

## Stop

Report task count, phases, and any task whose path stage 04 could not write.
