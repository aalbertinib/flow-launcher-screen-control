# Brownfield workspace — specs from code that already exists

_Last verified: 2026-11-25._

Layer 1. Identity + routing — read on entry from `.ai_workspace/CONTEXT.md`, never auto-loaded.

Turns an existing codebase into spec-kit artifacts — a constitution and one `specs/NNN-name/` per
feature, written **as built** — then keeps them true as the code moves. Commands come from the
vendored `spec-kit-brownfield` extension (`speckit-brownfield-*`); the `spec-extractor` agent finds
the evidence; the guard keeps each stage to its own files. Entry point: `/icm-extract`.

## When to use this — and when not to

| Situation | Go instead |
|---|---|
| Code exists, no specs, and new work will build on it | **here** |
| Specs exist, the code moved since | **here** — `04_drift`, then `03_migrate` for the stale ones |
| A new feature | `feature/` (`/icm-spec`) — extraction is for what is already built |
| One small change to an extracted feature | `feature/` on that feature; extract only to catch up |

**Extracted specs describe what the code does, not what it should do.** A bug in the code is a bug
in the spec. Anything the code cannot tell — intent, a business rule, why — is
`[NEEDS CLARIFICATION]`, answered later with `/speckit-clarify`, never guessed.

## Setup — once per project

```bash
specify init --here --integration claude
specify extension add --dev <framework>/profiles/tier3/speckit/vendor/spec-kit-brownfield
```

`icm extract` prints the second line with the real path.

## Layout

```
CONTEXT.md              ← you are here
stages/01_scan/         ← profile + feature inventory, with evidence → output/   [GATE after]
stages/02_baseline/     ← constitution from the code                  → constitution.md [GATE after]
stages/03_migrate/      ← ONE feature as built                        → {feature}/spec, plan, tasks, extract.json [GATE after]
stages/04_drift/        ← which extracted specs the code moved past   → output/   [GATE after]
```

## Rules at every stage

1. One stage per session; in `03_migrate`, one feature per run.
2. **The agent proposes, the human approves.** Nothing is written before the user says yes to the
   exact file list.
3. Evidence or `[NEEDS CLARIFICATION]`. Every requirement cites `file:line`.
4. Never `AGENTS.md`, `CLAUDE.md`, `.specify/templates/`, or source. Upstream `bootstrap` would write
   the first and the third; here they are proposals in `02_baseline/output/`.

## Routing

```bash
icm extract          # the state and the next step, stage-aware (JSON: --json)
```

| State | Stage |
|---|---|
| no scan report in `01_scan/output/` | `01_scan` |
| scan approved, no constitution (or still the template) | `02_baseline` |
| features in the inventory without `specs/*/extract.json` | `03_migrate`, next one |
| every feature extracted | `04_drift` |
| `04_drift` reported stale specs | `03_migrate` on each, in update mode |

## Claude Code wiring

| Stage | Command | Arm the guard with |
|---|---|---|
| 01 | `/icm-extract scan` | `icm stage 01_scan` |
| 02 | `/icm-extract baseline` | `icm stage 02_baseline` |
| 03 | `/icm-extract migrate <feature>` · `/icm-extract update <feature>` | `icm stage 03_migrate` |
| 04 | `/icm-extract drift` | `icm stage 04_drift` |

`icm run brownfield` arms the first stage. With no stage armed `/icm-extract` still runs, and only
the never-write list applies.
