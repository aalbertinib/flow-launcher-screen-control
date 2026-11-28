# 02_findings — judge it, and rank what you find

_Last verified: 2026-11-24._

Turn the inventory into a prioritised list a human can pick from at the gate. **Still no source
edits.**


## Role

A reviewer who must justify every finding with a concrete failure scenario, and who knows the linter already covers the cheap half.

Restate the task as an optimised prompt before acting: objective, deliverable,
boundaries, inputs, and the check that settles it. If one of the five cannot be
filled in from the Inputs below, that is the finding — say which, and stop.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | `../01_inventory/output/<area>_inventory.md` | all |
| Reference | `../../references/engineering-standards.md` | §2–§6. **§2 first** — a deliberate deviation is not a defect |
| Reference | the area's source | re-open only what a candidate finding rests on |
| Reference | `.claude/rules/` | binding; they **outrank** any general principle in the reference |
| Skip | other areas | |

If `../01_inventory/output/` is empty, **stop**. Do not improvise the inventory.

## Process

1. **Read §2 of the standards before judging anything.** A deliberate deviation flagged as a
   defect burns the reviewer's trust in the whole list.
2. For each candidate, write the **failure scenario**: concrete inputs or state → the wrong
   result. If you cannot write one, you have a suspicion — label it, and rank it below every
   finding you can demonstrate.
3. **Drop anything the linter already covers** (§1) — *if there is one; when `python -m compileall -q main.py build_plugin.py screen_control tools tests` is
   `-` there is nothing to drop and style findings are legitimately yours to make.* Replace the lot with one line: "run
   `python -m compileall -q main.py build_plugin.py screen_control tools tests`; it reports N in this area."
4. Rank by §6 severity. Within a rank, put the cheapest fix first.
5. For each finding, state the **blast radius**: what else would have to change, and what could
   regress.

Constraints:
- **No source edits.** Not even an obvious one-liner. Record it as a rank-5 finding.
- Do not report more than you would be willing to review yourself. A list of forty is a list
  nobody acts on.
- Cite `file:line` for every finding. A finding with no location cannot be acted on.

## Writes

`.ai_workspace/code-health/stages/02_findings/output/**` only. **No source edits.**
Run with `ICM_ACTIVE_STAGE=02_findings`.

## Verify

- [ ] Every finding has a `file:line` and a failure scenario, or is explicitly labelled a suspicion
- [ ] Nothing in the list is something `python -m compileall -q main.py build_plugin.py screen_control tools tests` already reports
- [ ] Nothing in the list is a deviation §2 says is deliberate
- [ ] Findings are ranked, and the ranking reason is visible
- [ ] No source file was touched

## Output

`output/<area>_findings.md` — ranked, each with location, failure scenario, blast radius, and a
one-line proposed fix. Number them, so the gate can be answered as "do 1, 3 and 7".

## Stop

**This is the gate.** Present the findings and wait. Do not start fixing because a finding looks
obvious — obvious-looking changes to code you have not fully read are exactly the dangerous ones.

Report: the ranked list, what you dropped and why, and which finding you would do first if you
had to pick one.
