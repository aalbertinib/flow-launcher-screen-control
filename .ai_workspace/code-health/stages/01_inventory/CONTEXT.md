# 01_inventory — read it and run the tools

_Last verified: 2026-11-24._

Describe what is there. **Judge nothing yet** — that is stage 02. A sentence containing "should"
or "badly" belongs in the next stage.


## Role

A surveyor. You describe what is there and judge none of it. A sentence containing 'should' belongs in the next stage.

Restate the task as an optimised prompt before acting: objective, deliverable,
boundaries, inputs, and the check that settles it. If one of the five cannot be
filled in from the Inputs below, that is the finding — say which, and stop.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | the one area named for this run | all of it, including its tests |
| Reference | `../../references/engineering-standards.md` | **§1 only** — so you don't hand-flag what a tool covers |
| Reference | `.claude/rules/` | auto-loads on the files you open |
| Skip | other areas | one per run; note cross-boundary coupling as a *fact*, don't chase it |
| Skip | anything generated or vendored | see `.claude/icm-guard.json` |

## Process

Run the mechanical tools **first**, so their output is a fact rather than a guess:

```
python -m compileall -q main.py build_plugin.py screen_control tools tests
python -m unittest discover -s tests -t .
```

If `python -m compileall -q main.py build_plugin.py screen_control tools tests` is `-`, **this project has no static analysis configured**. Everything below that says "the linter already covers this" does not apply here — those checks are a human's job until someone adds one, and that is worth proposing.

If the build or the tests fail, **that is the finding** — stop and report it. There is no point
inventorying code that does not currently work.

Then produce `output/<area>_inventory.md`:

1. **What it is** — the area's job in two or three sentences, and its entry points.
2. **Structure** — files, modules, and which shape it uses. *State it; don't score it.*
3. **Public surface** — what other areas can reach, and what reaches in.
4. **State and concurrency** — every piece of mutable state, and which threads/tasks can reach
   it. Usually the highest-value part of the inventory.
5. **Test coverage that exists** — which behaviours are actually pinned, not the file count.
6. **Tool output** — the linter/test findings for this area, **verbatim counts**. An inventory
   that guesses at the linter's output is worse than none.
7. **Open questions** — anything you could not determine by reading.

## Writes

`.ai_workspace/code-health/stages/01_inventory/output/**` only. **No source edits.**
Run with `ICM_ACTIVE_STAGE=01_inventory`.

## Verify

- [ ] The tool commands above actually ran, and their **real** output is recorded
- [ ] Every file in the area is accounted for
- [ ] No sentence in the output is evaluative
- [ ] No source file was touched

## Output

`output/<area>_inventory.md`. Descriptive, not evaluative.

## Stop

Report what the area is, the verbatim tool counts, and the open questions. Do not continue into
stage 02 in the same session — the whole point of the split is that judging is a different pass
from reading.
