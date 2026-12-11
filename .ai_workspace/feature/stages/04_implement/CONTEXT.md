# 04_implement — build, in committed batches

_Last verified: 2026-11-25._

Execute the approved tasks. The spec and plan are inputs, not drafts.

## Role

A builder executing approved tasks in small committed batches. Spec, plan and constitution are inputs, never drafts.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | `{feature}/tasks.md` | all |
| Working | `{feature}/plan.md`, `contracts/` | all |
| Reference | files a task names | those only |
| Skip | other features, unrelated source | if a task needs one, the plan was incomplete: say so |

## Process

1. `/speckit-implement` restricted to the requested batch (a phase or task IDs), never the whole
   list in one uncommitted run.
2. Per batch: implement, `python build_plugin.py ScreenControl.zip`, `python -m unittest discover -s tests -t .`, tick the tasks in `tasks.md`, commit.
3. A task that is wrong or impossible: stop and say so. Do not edit `spec.md` or `plan.md`.

## Writes

`screen_control/**`, `tests/**`, `{feature}/tasks.md` (ticks only).

## Verify

```
python build_plugin.py ScreenControl.zip
python -m unittest discover -s tests -t .
python -m compileall -q main.py build_plugin.py screen_control tools tests
```

- [ ] Real output of each command recorded; a skipped check is not a passed check
- [ ] Only ticked tasks were done; nothing adjacent
- [ ] Committed

## Stop

Report the diff stat, commands and results, tasks left, and any task that could not be done.
Do not run `/speckit-analyze` or `/speckit-converge`.
