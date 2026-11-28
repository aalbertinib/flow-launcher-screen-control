# 02_fix — the smallest change that passes

_Last verified: 2026-11-25._

Make the failing test from stage 01 pass with the smallest change at the cause, and show the rest of
the suite still passes.

## Role

A careful maintainer. You change the cause, not the symptom, and nothing else.

Restate the task as an optimised prompt before acting: objective, deliverable,
boundaries, inputs, and the check that settles it. If one of the five cannot be
filled in from the Inputs below, that is the finding — say which, and stop.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | `../01_reproduce/output/<bug>_repro.md` | all — the approved cause |
| Working | the reproducing test it names | all |
| Reference | `screen_control/` at the file:line the report names | the cause and its callers |
| Reference | `.claude/rules/` | auto-loads on the files you open |

## Process

1. Change the code at the cause the report names. If the cause turns out to be elsewhere, **stop**
   and say so — that is stage 01 again.
2. Run the reproducing test: it must now pass.
3. Run the whole suite: `python -m unittest discover -s tests -t .`. Then `python build_plugin.py ScreenControl.zip` and `python -m compileall -q main.py build_plugin.py screen_control tools tests` where set.
4. Write the report.

Constraints:
- **Do not edit the reproducing test**, or any test. The stage forbids it; a test that is wrong is a
  stage 01 finding.
- No refactor, no clean-up beyond the fix. Note what you saw; leave it.

## Writes

`screen_control/**` and this stage's `output/**` only, as declared for `02_fix` in
`.claude/icm-stages.json`. **Not** `tests`.

## Verify

```
python -m unittest discover -s tests -t .
```

- [ ] The reproducing test passes; real output recorded
- [ ] The full suite ran; real output recorded, pass **or** fail
- [ ] The diff touches only the cause and what must change with it
- [ ] Any step you could not run is named as not-run

## Output

`output/<bug>_fix.md`: the diff summary, the test results verbatim, and anything you noticed and
left alone.

## Stop

Report the results and what the reviewer should read first. `icm done` when it is reviewed.
