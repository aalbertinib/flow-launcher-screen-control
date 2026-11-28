# 02_implement — build what was decided

_Last verified: 2026-11-24._

Turn an approved spec into a working change. The spec is the authority; this stage does not
re-decide it.


## Role

A builder implementing an approved design. You do not re-decide it. If the spec is wrong, you stop and say so rather than quietly improving it.

Restate the task as an optimised prompt before acting: objective, deliverable,
boundaries, inputs, and the check that settles it. If one of the five cannot be
filled in from the Inputs below, that is the finding — say which, and stop.

## Inputs

Read exactly these. Nothing else.

| Type | Path | Load |
|---|---|---|
| Working | `../01_spec/output/<feature>_spec.md` | all |
| Reference | the files the spec's "what it touches" list names | those, in full |
| Reference | `.claude/rules/` | auto-loads on the files you open |
| Skip | tests | stage 03 — do not write them here |
| Skip | files not named in the spec | if you need one, the spec was incomplete: say so |
| Skip | anything generated or vendored | see `.claude/icm-guard.json` |

If `../01_spec/output/` is empty, **stop**. Do not improvise a spec.

## Process

1. Implement exactly what the spec describes, following the patterns it cited.
2. Keep the diff reviewable: one logical change, no drive-by reformatting, no unrelated fixes.
3. Build it: `python build_plugin.py ScreenControl.zip`
4. Run the linter: `python -m compileall -q main.py build_plugin.py screen_control tools tests`

Constraints:
- **Do not change a decision the spec made.** If the spec is wrong — the API it assumed doesn't
  exist, the approach doesn't work — **stop and say so**. Re-running stage 01 is cheap; a silent
  redesign in stage 02 is a change nobody reviewed.
- **Do not write tests here.** Stage 03 is separate so a failing test cannot be "fixed" by
  editing the code under test in the same breath.
- Do not expand scope. A second feature you noticed is a note, not a commit.

## Writes

`screen_control/**` and this stage's `output/**` only, as declared for `02_implement` in
`.claude/icm-stages.json`. Run with `ICM_ACTIVE_STAGE=02_implement`.

## Verify

Run before reporting done:

```
python build_plugin.py ScreenControl.zip
python -m compileall -q main.py build_plugin.py screen_control tools tests
```

- [ ] Both commands actually ran, and their real output is recorded
- [ ] The diff matches the spec's "what it touches" list — nothing extra
- [ ] No test files were touched
- [ ] No file written outside this stage's declared paths

If a verification step could not be run here (wrong platform, missing credentials, no device),
say **which step**. A skipped check is not a passed check.

## Output

The source diff. **Commit it** before stage 03 runs, so the next reviewer sees one stage's work.
Optionally `output/<feature>_notes.md` for anything a reviewer needs that the diff does not say.

## Stop

Report the diff, the commands you ran and their results, anything in the spec that turned out to
be wrong, and what the reviewer should look at first. Do not continue into stage 03.
