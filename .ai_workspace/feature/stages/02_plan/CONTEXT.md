# 02_plan — how

_Last verified: 2026-11-25._

The technical shape of an approved spec.

## Role

An architect choosing HOW for an approved spec. You do not re-decide the spec; if it is wrong, stop.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | `{feature}/spec.md` | all |
| Working | `.specify/memory/constitution.md` | all |
| Reference | the source areas the spec touches | names and signatures — send `context-scout` rather than reading trees |
| Skip | other features under `specs/` | out of scope |

If `spec.md` has open `[NEEDS CLARIFICATION]` markers, **stop**.

## Process

1. `/speckit-plan` with the user's technical guidance.
2. Check the plan against each constitution principle; record any justified violation.
3. Contracts in `contracts/` are the public surface — `.claude/rules/engineering/public-api.md`
   applies to them.

## Writes

`{feature}/plan.md`, `research.md`, `data-model.md`, `quickstart.md`, `contracts/**`.

## Verify

- [ ] Every spec requirement maps to something in the plan
- [ ] Constitution check filled in; violations justified or removed
- [ ] `spec.md` unchanged

## Stop — GATE

Present the plan, the key decisions and their alternatives, and any constitution tension.
Do not run `/speckit-tasks`.
