# Feature workspace — a change with a design decision in it

_Last verified: 2026-11-24._

Layer 1. Identity + routing — read on entry from `.ai_workspace/CONTEXT.md`, never auto-loaded.

A finished unit of work here is: the shape was decided and reviewed **before** it was built, the
implementation matches what was decided, and a test pins the new behaviour.

## When to use this — and when not to

Use it when the change carries a **decision someone could disagree with**: a new public surface, a
new capability with more than one plausible shape, a behaviour change other code depends on, a
data-model change.

Do **not** use it for:

| Situation | Go instead |
|---|---|
| A bug fix with an obvious correct answer | just fix it, with a test |
| A change fully specified in the request | just do it — the design stage has nothing to decide |
| A refactor with no behaviour change | an ordinary edit; `code-health/` if it is a deliberate pass over an area |
| A spike where the point is to not know the shape yet | don't stage it. Exploration and contracts fight each other |
| A dependency bump | its own change — `.claude/rules/engineering/dependencies.md` |

**One feature per run.** If the request names two, ask which one — or split it and say you did.

## Why this needs stages

Two failure modes, each caught by a different point in the pipeline:

1. **Building the wrong shape well.** The expensive mistake is not a bug, it is a design that
   compiles, passes, ships, and then has to be changed under compatibility constraints. Stage 01
   produces the shape as a *document*, and it **cannot edit source** — an agent that could would
   quietly start implementing while it is supposed to be deciding.
2. **A change nothing pins.** Stage 03 is separate from stage 02 so a failing test cannot be
   "fixed" by editing the code under test in the same breath.

## Layout

```
CONTEXT.md                    ← you are here (identity + routing)
stages/01_spec/               ← decide the shape                 → output/   [GATE after]
stages/02_implement/          ← build it                         → source diff
stages/03_verify/             ← pin it, then report              → tests + output/
```

Stage 01 writes documents only. Stages 02 and 03 write source — their review surface is
`git diff`, so **commit between them**.

## Rules at every stage

1. Load only what your stage's Inputs table lists.
2. Stage 01 **writes no source**. If you spot a one-line fix, record it — don't apply it.
3. **Stop at the gate after 01.** Present the spec and wait. The whole value of the stage is a
   human seeing the shape before it is built.
4. Never widen scope beyond the one feature named at the start of the run.
5. Stage 02 does not change a decision made in 01. If the spec turns out to be wrong, **stop and
   say so** — re-run 01. That is free; the inputs tables are the dependency graph.

## Routing

If the request doesn't say which stage, work it out before doing anything else:

```bash
ls stages/*/output/ 2>/dev/null && git log --oneline -5
```

| State for the named feature | Stage |
|---|---|
| no `<feature>_spec.md` in `stages/01_spec/output/` | `stages/01_spec/` |
| `<feature>_spec.md` exists, **and the request approves it** | `stages/02_implement/` |
| `<feature>_spec.md` exists, no approval in the request | **stop** — you are at the gate; present it and ask |
| implementation committed, no `<feature>_review.md` | `stages/03_verify/` |

The user's phrasing usually says the same thing — "how should we do X?" is 01, "spec looks good,
build it" is 02, "does it hold up?" is 03 — but **check the `output/` folders regardless**.
Phrasing and file state should agree, and file state wins if they don't.

## Shared across stages

- `.claude/rules/engineering/public-api.md` — auto-loads on API paths. Binding.
- `.claude/rules/engineering/testing.md` — what stage 03 is judged against.
- `.claude/rules/` generally — binding constraints that **outrank any general principle**.

## Claude Code wiring

Each stage is a command, and **the tool grant is part of the boundary**:

| Stage | Command | Grant |
|---|---|---|
| 01 | `/stage-01-spec <feature>` | `Read Grep Glob Write` — **no `Edit`, no web** |
| 02 | `/stage-02-implement <feature>` | + `Edit`, build and lint |
| 03 | `/stage-03-verify <feature>` | + the test command. **Still no source edit in the contract** |

Run one with the guard armed, so the write boundary is enforced rather than remembered:

```bash
ICM_ACTIVE_STAGE=02_implement claude
/stage-02-implement PaymentSheet
```

**Stage 01's grant has no `Edit` tool.** That is the design stage's boundary made structural
rather than aspirational: it cannot start implementing while it is supposed to be deciding. It
also has `disallowed-tools: WebSearch WebFetch` — a stuck design stage should stop and ask, not
invent an approach off a blog post.

Two subagents help here:

- **`spec-designer`** — read-only against source, produces the stage-01 spec.
- **`context-scout`** — read-only reconnaissance returning a map, never file contents. Use it
  instead of reading a module tree into this session's context.
