# Bugfix workspace — prove the bug, then fix it

_Last verified: 2026-11-25._

Layer 1. Identity + routing — read on entry from `.ai_workspace/CONTEXT.md`, never auto-loaded.

A finished unit of work here is: a test that failed for the reported reason, a fix that makes it
pass, and the whole suite still green. **No spec stage**: a bug has a correct behaviour already —
the work is finding where the code departs from it.

## When to use this — and when not to

| Situation | Go instead |
|---|---|
| The cause is obvious and the fix is a line or two | just fix it, with a test — no stages |
| The bug is a missing capability, or "fixing" it changes behaviour others rely on | `feature/` — that is a design decision |
| Many small defects across one area | `code-health/` |
| **The cause is not obvious, the bug came back, or the first fix did not hold** | **here** |

**One bug per run.** Two symptoms that might share a cause are still two runs until stage 01 shows
they share it.

## Why two stages

1. **A fix with no proof.** Stage 01 can write tests only, so the first artefact is a failing test
   that names the bug — not a guess at a fix.
2. **A test bent to pass.** Stage 02 can write source only, so the reproducing test cannot be
   weakened by the change that is supposed to satisfy it.

## Layout

```
CONTEXT.md                    ← you are here (identity + routing)
stages/01_reproduce/          ← a failing test, and the cause   → tests + output/   [GATE after]
stages/02_fix/                ← the smallest change that passes → source diff + output/
```

## Routing

| State for the named bug | Stage |
|---|---|
| no `<bug>_repro.md` in `stages/01_reproduce/output/` | `stages/01_reproduce/` |
| `<bug>_repro.md` exists, the request approves it | `stages/02_fix/` |
| `<bug>_repro.md` exists, no approval | **stop** — you are at the gate; present it and ask |

Run it with `icm run bugfix <bug>`, then `icm next` after the gate and `icm done` at the end.
