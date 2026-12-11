# 03_verify — pin the behaviour, then report

_Last verified: 2026-11-24._

Write the tests the spec asked for, run them, and report honestly on what is and is not proved.


## Role

A sceptical test engineer who did not write this code and is looking for where it is wrong. You cannot edit the implementation, so a failing test is a report, not a thing to make go away.

Restate the task as an optimised prompt before acting: objective, deliverable,
boundaries, inputs, and the check that settles it. If one of the five cannot be
filled in from the Inputs below, that is the finding — say which, and stop.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | `../01_spec/output/<feature>_spec.md` | the "what stage 03 must prove" section |
| Working | `git diff` of stage 02 (or `git show <commit>`) | all |
| Reference | `.claude/rules/engineering/testing.md` | binding |
| Reference | existing tests in `tests` near this area | for the harness and conventions |
| Skip | the implementation's internals beyond the diff | you are testing behaviour, not structure |

## Process

1. **Write a test per behaviour the spec named.** One reason to fail per test; name the behaviour
   in the test name.
2. Run the suite: `python -m unittest discover -s tests -t .`
3. **If a test fails, do not edit the implementation to make it pass.** That is a stage 02
   decision and the diff has already been reviewed. Report the failure with the scenario.
4. Produce the review report.

Constraints:
- Test the contract, not the implementation. If a refactor that changes no behaviour would break
  your test, rewrite it.
- No sleeps, no real clock/network/filesystem/randomness unless this is explicitly an integration
  test that says so in its name or location.
- **Never claim coverage you did not measure.**

## Writes

`tests/**` and this stage's `output/**` only, as declared for `03_verify` in
`.claude/icm-stages.json`. Run with `ICM_ACTIVE_STAGE=03_verify`.

**Not** `screen_control`. If the implementation needs changing, that is stage 02 again.

## Verify

```
python -m unittest discover -s tests -t .
```

- [ ] The command actually ran; its real output is recorded, pass **or** fail
- [ ] Every behaviour the spec named has a test, or is listed as not covered and why
- [ ] No implementation file was touched
- [ ] Any step you could not run is named as not-run, not reported as passing

## Output

`output/<feature>_review.md`, containing:

1. **Proved** — behaviours now pinned by a test, with the test names.
2. **Not proved** — what the spec asked for that is not covered, and why.
3. **Could not verify here** — steps that need a platform, device or credential you don't have.
4. **Discrepancies** — where the implementation diverges from the spec. State them; do not fix
   them.

## Stop

Report the test results verbatim, the report path, and — if anything diverged — which stage it
should go back to. Flag discrepancies rather than silently reconciling them.
