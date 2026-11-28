# Code-health workspace — a deliberate pass over one bounded area

_Last verified: 2026-11-24._

Layer 1. Identity + routing — read on entry from `.ai_workspace/CONTEXT.md`, never auto-loaded.

Reviews **one area at a time** against `references/engineering-standards.md`, produces a
prioritised findings list, **stops for a human to choose what to act on**, then applies only what
was chosen.

## When to use this — and when not to

Use it for a deliberate health pass over a bounded area: one module, one subsystem, one layer,
the dependency graph.

Do **not** use it for:

| Situation | Go instead |
|---|---|
| "clean up the code I just wrote" | an ordinary edit — this pipeline is overkill for a diff you can still see |
| "review this PR" | a review pass — `.ai_workspace/references/review.md` |
| Style, naming, complexity, magic numbers | `python -m compileall -q main.py build_plugin.py screen_control tools tests` — it already enforces these mechanically |
| A change with a design decision in it | `.ai_workspace/feature/` |
| A specific known bug | just fix it, with a test |

**Scope one area per run.** "Review the whole codebase" produces a list nobody acts on. A pass you
actually ship beats an audit you skim.

## Why this needs stages

Two failure modes, each caught by a different stage:

1. **Reviewing against the wrong yardstick.** Every codebase has deliberate deviations from
   generic best practice, and the linter already covers most of what a naive review would flag.
   Stage 01 reads the code and the *actual* standards before judging anything.
2. **Refactoring on the agent's initiative.** A "cleanup" in code the agent has not fully read is
   how a regression ships. Stage 02 ends at a **gate**: a human decides what gets touched. Stage
   03 applies only that.

## Layout

```
CONTEXT.md                            ← you are here (identity + routing)
references/engineering-standards.md   ← Layer 3: the yardstick, and what the linter already covers
stages/01_inventory/                  ← read it, run the tools, describe   → output/
stages/02_findings/                   ← prioritise, judge                  → output/   [GATE after]
stages/03_apply/                      ← apply only what was approved       → source diff
```

Stages 01 and 02 write documents into their own `output/`. Stage 03 writes source — its review
surface is `git diff`. **Commit before stage 03** so the diff is clean.

## Rules at every stage

1. Load only what your stage's Inputs table lists.
2. Stages 01 and 02 **write no source**. If you spot a one-line fix, record it — don't apply it.
3. **Stop at the gate after 02.** Present the findings and wait. Do not start fixing because a
   finding looks obvious; obvious-looking changes to code you have not fully read are exactly the
   dangerous ones.
4. Never widen scope beyond the one area named at the start of the run.
5. **A finding the linter fixes mechanically is not a finding — it's a command to run.** Say so
   and move on.
6. A finding needs a **failure scenario**: concrete inputs or state → the wrong result. If you
   cannot write one, you have a suspicion. Label it as such and rank it below the ones you can.

## Routing

One area per run. If the request names more than one, or "the codebase" generally, **stop and ask
which single one**.

If the request doesn't say which stage, work it out before doing anything else:

```bash
ls stages/*/output/ 2>/dev/null
```

| State for the named area | Stage |
|---|---|
| no `<area>_inventory.md` in `stages/01_inventory/output/` | `stages/01_inventory/` |
| `<area>_inventory.md` exists, no `<area>_findings.md` | `stages/02_findings/` |
| `<area>_findings.md` exists **and** the request approves specific items | `stages/03_apply/` |
| `<area>_findings.md` exists, no approval in the request | **stop** — you are at the gate; present the findings and ask what to apply |

Phrasing usually says the same thing — "what's wrong with this module?" is 01, "the inventory's
done, what should we fix?" is 02, "findings approved, do items 1 and 3" is 03 — but **check the
`output/` folders regardless**. File state wins if they disagree.

## Shared across stages

- `references/engineering-standards.md` — the yardstick. Stage contracts name which sections apply.
- `.claude/rules/*.md` — auto-load on matching files. They are this project's **binding**
  constraints and **outrank any general principle** in the reference.

## Claude Code wiring

| Stage | Command | Grant |
|---|---|---|
| 01 | `/stage-01-inventory <area>` | `Read Grep Glob Write` + the lint and test commands. **No `Edit`** |
| 02 | `/stage-02-findings <area>` | `Read Grep Glob Write`. **No `Edit`, no web** |
| 03 | `/stage-03-apply <area>` | + `Edit`, build, test, lint, git |

```bash
ICM_ACTIVE_STAGE=03_apply claude
/stage-03-apply scheduler
```

**Stages 01 and 02 have no `Edit` tool.** "Record the fix, do not apply it" is the single
instruction this pipeline most depends on, and here it is a missing tool rather than a sentence
someone hopes was read.

`context-scout` is worth using in stage 01: it maps an area and returns paths and entry points
rather than file contents, which keeps the survey out of this session's context.
