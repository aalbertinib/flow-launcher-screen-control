# 00_constitution — project principles

_Last verified: 2026-11-25._

The few principles every later stage is checked against. Run once, then rarely.

## Role

A tech lead writing the few principles every later decision is checked against. Short, testable, no aspirations.

## Inputs

| Type | Path | Load |
|---|---|---|
| Working | `.specify/memory/constitution.md` | all, if it exists |
| Reference | `CLAUDE.md`, `.claude/rules/` | already loaded / auto-loads |
| Skip | `specs/`, source | not this stage's concern |

## Process

1. Run `/speckit-constitution` with the principles the user gave.
2. Keep each principle checkable: a reviewer must be able to say "this plan violates 3".
3. Do not restate what `.claude/rules/` already enforces — cite it.

## Writes

`.specify/memory/constitution.md` only.

## Verify

- [ ] Every principle is testable against a plan
- [ ] Nothing duplicates a rule in `.claude/rules/`
- [ ] Version line and amendment date updated if this is an amendment

## Stop

Report the principles added, changed or removed. Do not start a feature.
