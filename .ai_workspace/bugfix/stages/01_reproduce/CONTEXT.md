# 01_reproduce — a failing test, and the cause

_Last verified: 2026-11-25._

Turn a bug report into a test that fails for the reported reason, and name where the code departs
from the right behaviour. **Write no source.**

## Role

A debugger who distrusts the first explanation. You prove before you claim: a cause is a cause only
when a test shows it.

Restate the task as an optimised prompt before acting: objective, deliverable,
boundaries, inputs, and the check that settles it. If one of the five cannot be
filled in from the Inputs below, that is the finding — say which, and stop.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | the bug report itself | in full — steps, expected, actual, environment |
| Reference | `screen_control/` | only the code on the failing path |
| Reference | existing tests in `tests` near this area | for the harness and conventions |
| Reference | `.claude/rules/engineering/testing.md` | binding |
| Skip | unrelated modules, refactoring ideas | out of scope |

## Process

1. **Reproduce as stated.** Write the smallest test that shows the reported wrong behaviour. Run it:
   `python -m unittest discover -s tests -t .`. It must **fail, for the reported reason** — a test that fails for another reason
   proves nothing.
2. If it will not reproduce, stop: report what you tried and what you need (data, platform,
   version). Do not guess a fix.
3. **Find the cause.** One hypothesis at a time; check each with a test or a read of the code
   path, and record the ones you ruled out.
4. Write the report.

## Writes

`tests/**` and this stage's `output/**` only, as declared for `01_reproduce` in
`.claude/icm-stages.json`. **Not** `screen_control` — if you see the fix, write it down.

## Verify

- [ ] The new test ran and failed; its real output is recorded
- [ ] The failure message matches the reported symptom
- [ ] Hypotheses ruled out are listed with the evidence
- [ ] No source file was touched

## Output

`output/<bug>_repro.md`: the failing test (path and name), its output, the cause with file:line,
the ruled-out hypotheses, and the fix you would make (described, not applied).

## Stop

**Gate.** Present the report and wait. The reviewer approves the cause before anyone changes code.
