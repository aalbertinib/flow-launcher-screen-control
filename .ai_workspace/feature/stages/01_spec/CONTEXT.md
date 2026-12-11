# 01_spec — decide the shape

_Last verified: 2026-11-24._

Turn a feature request into a reviewed design. **Write no source.** This stage exists so a human
sees the shape before it is built.


## Role

An API designer. You commit to a shape and defend it; you do not write the implementation, and you cannot — the stage forbids it. Your output is a decision a reviewer could disagree with specifically.

Restate the task as an optimised prompt before acting: objective, deliverable,
boundaries, inputs, and the check that settles it. If one of the five cannot be
filled in from the Inputs below, that is the finding — say which, and stop.

## Inputs

Read exactly these. Nothing else.

| Type | Path | Load |
|---|---|---|
| Working | the request itself | in full — including what it does *not* say |
| Reference | `screen_control/` | only the types and boundaries this feature touches |
| Reference | `.claude/rules/engineering/public-api.md` | if anything exported changes |
| Reference | `.claude/rules/` | auto-loads on the files you open |
| Skip | tests | stage 03 |
| Skip | anything generated or vendored | see `.claude/icm-guard.json` |

Do not read the whole source tree to "understand the codebase". Read the seam this feature
attaches to. If you cannot find it, say so — that is a finding, not a reason to read more.

## Process

1. **State the problem in one paragraph**, in the project's own vocabulary. If you cannot, the
   request is ambiguous — ask before designing.
2. **Sketch the surface**: the signatures, types, or endpoints a caller sees. Nullability, error
   shape, and threading/ordering guarantees are part of the surface, not details.
3. **Name at least one alternative you rejected, and why.** A spec with one option is a decision
   nobody can review.
4. **List what it touches** — every file or module that changes, so stage 02's boundary is known
   before it starts.
5. **List what could go wrong**: compatibility, concurrency, failure modes, migration.
6. **Say what stage 03 must prove.** Name the behaviours a test has to pin. This is the contract
   stage 03 is judged against.

Constraints:
- **No source edits, and no test edits.** Record fixes you spot; don't apply them.
- Do not invent project conventions. If the codebase has a pattern for this, follow it and cite
  where you saw it. If it doesn't, say so.
- Mark anything you could not verify as unverified. A spec built on an assumed API is a spec that
  fails in stage 02.

## Writes

`.ai_workspace/feature/stages/01_spec/output/**` only. Run with `ICM_ACTIVE_STAGE=01_spec`.

## Verify

- [ ] Every path and symbol cited in the spec actually exists (you opened it, or you searched)
- [ ] The surface sketch names error shape and nullability, not just happy-path signatures
- [ ] An alternative is stated and rejected with a reason
- [ ] The "what stage 03 must prove" list is concrete enough to write tests from

## Output

`output/<feature>_spec.md`.

Good means: a competent engineer who has not read this conversation could implement it, and a
reviewer could disagree with a specific decision rather than with a vibe.

## Stop

**This is a gate.** Present the spec and wait. Do not start implementing because the design looks
obvious — the point of the stage is the human read. Report the spec, what you could not verify,
and the one decision you would most like a second opinion on.
