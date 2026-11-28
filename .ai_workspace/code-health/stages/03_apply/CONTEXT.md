# 03_apply — apply only what was approved

_Last verified: 2026-11-24._

Take the numbered findings a human approved and apply **exactly those**. Nothing else.


## Role

A surgeon working from an approved list. You apply exactly the numbered items, nothing adjacent, however tempting.

Restate the task as an optimised prompt before acting: objective, deliverable,
boundaries, inputs, and the check that settles it. If one of the five cannot be
filled in from the Inputs below, that is the finding — say which, and stop.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | `../02_findings/output/<area>_findings.md` | **only the approved items** |
| Working | the approval itself | which numbers were chosen — this is the authority |
| Reference | the source each approved finding names | those files, in full |
| Reference | `.claude/rules/` | auto-loads on the files you open |
| Skip | findings that were not approved | including ones you still think are right |

If the request does not name specific approved items, **stop**. "Findings look good" is not an
approval of all of them — ask which.

## Process

1. `git status` — the tree must be clean before you start, so the diff is this stage's work only.
2. Apply the approved findings **one at a time**, in the order given.
3. After each, run `python -m unittest discover -s tests -t .`. A failure means stop and report, not push on.
4. Add or update a test for each behavioural change. A fix nothing pins will come back.

Constraints:
- **Only the approved numbers.** A finding you were not given is not yours to fix, however small.
  Note it; do not apply it.
- **No opportunistic cleanup.** No reformatting, no renaming, no "while I was in here". They make
  the diff unreviewable, which defeats the gate that authorised the change.
- If an approved fix turns out to be wrong or larger than the finding described, **stop and say
  so.** Re-running stage 02 for that item is cheap.

## Writes

`screen_control/**`, `tests/**` and this stage's `output/**`, as declared for `03_apply` in
`.claude/icm-stages.json`. Run with `ICM_ACTIVE_STAGE=03_apply`.

## Verify

```
python build_plugin.py ScreenControl.zip
python -m unittest discover -s tests -t .
python -m compileall -q main.py build_plugin.py screen_control tools tests
```

- [ ] All three actually ran, and their real output is recorded
- [ ] The diff contains only the approved findings — check it, don't assume
- [ ] Each behavioural change has a test
- [ ] No file written outside this stage's declared paths

Any step you could not run is named as not-run, not reported as passing.

## Output

The source diff, plus `output/<area>_applied.md`:

1. **Applied** — finding number, what changed, which test covers it.
2. **Not applied** — approved items you could not complete, and why.
3. **Discovered** — anything found while applying that is a new finding, **not applied**.

## Stop

Report the diff, the three command results, and anything that turned out larger than the finding
said. Commit before anything else runs.
