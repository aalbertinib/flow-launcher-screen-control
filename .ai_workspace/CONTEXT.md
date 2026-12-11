# ScreenControl — workspace routing

_Last verified: 2026-11-24._

Layer 1. Read this on entry to `.ai_workspace/` — routed here from the root `CLAUDE.md`, **not
auto-loaded**. It holds staged workspaces for work that doesn't fit a single-turn edit:
multi-stage pipelines with their own inputs, outputs and human review gates.

Read this first for routing, then descend into the specific workspace's own `CONTEXT.md`.

## Workspaces

| Workspace | Handles | Start at |
|---|---|---|
| `feature/` | A change with a design decision in it — a new capability, a new public surface, a behaviour change other code depends on. Stages and gates are listed there — spec → implement → verify by default, replaced by a stack's pipeline or by spec-kit's (`speckit` profile). | `feature/CONTEXT.md` |
| `code-health/` | A deliberate health/architecture pass over **one bounded area**. Three stages: inventory → findings → apply, with a **gate before anything is changed**. | `code-health/CONTEXT.md` |
| `brownfield/` | Brownfield workspace — specs from code that already exists | `brownfield/CONTEXT.md` |
| `bugfix/` | A bug whose cause is **not obvious**, that came back, or whose first fix did not hold. Two stages, no spec: reproduce (tests only) → fix (source only), with a **gate on the cause**. An obvious bug is just a fix with a test. | `bugfix/CONTEXT.md` |

**Most work needs neither.** An ordinary change is just an edit — the constraints in
`.claude/rules/` load automatically when you open a matching file. Do not invent pipeline stages
for ordinary changes.

## Before reaching for a pipeline — check whether something simpler covers it

A staged pipeline is for work that genuinely needs multiple stages **and a human checkpoint in
the middle**. Plenty of requests that sound like they need one don't:

| Request shape | Use instead of a pipeline |
|---|---|
| Style, naming, formatting, complexity, magic numbers | `python -m compileall -q main.py build_plugin.py screen_control tools tests` if this project has one; otherwise a human — there is nothing mechanical to defer to |
| "clean up the diff I just wrote" | an ordinary edit; a pipeline is overkill for a diff you can still see |
| "review this PR" / "second opinion on this diff" | a review pass — `.ai_workspace/references/review.md` |
| a commit, branch or PR description | `.ai_workspace/references/git-hygiene.md` |
| "where is X" / "what breaks if I change X" | search, or a code-graph query if this project has one |
| "add a test for behaviour X" (no design decision) | just write it — `.claude/rules/engineering/testing.md` |
| a dependency bump | its own change with its own verification — `.claude/rules/engineering/dependencies.md` |
| a correction that reads as a project-wide convention | the `rule-capture` skill — proposes a rule diff, never applies it silently |
| the context looks stale after a merge or rename | the `icm-verify` skill |
| a task spanning several areas that needs routing and delegation, not a review gate | the `orchestrate` skill |

## Conventions for everything under `.ai_workspace/`

- Each workspace owns its own `references/` and `stages/` — **never reach across** into another
  workspace's folders.
- **Human review gates are real stops**, not formalities. Don't cross one on your own initiative
  regardless of how confident the output looks.
- If a workspace's reference material goes stale, fix it at the source in that workspace rather
  than routing around it here.
- Adding a workspace: give it its own `CONTEXT.md` (identity + layout + routing table, **no
  `CLAUDE.md`** — only the project root gets one) and add a row above. The test for whether it
  deserves one is *"do I shift mental modes?"* — if you are unsure, it doesn't.

> **Treat every contract as a working document, not a spec set in stone.** If an Inputs table
> asks for something that doesn't help, or a gate lands in the wrong place, **fix the contract in
> that run** rather than working around it — don't improvise past it and leave the next run to
> hit the same gap.

Layer 3 constraints (`.claude/rules/*.md`) are not routed through here — they load automatically
on a matching file, because they apply project-wide rather than only under `.ai_workspace/`.
