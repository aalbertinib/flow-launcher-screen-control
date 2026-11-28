# Engineering standards — the yardstick for a code-health pass

_Last verified: 2026-11-24._

Layer 3 reference for `.ai_workspace/code-health/`. Stage contracts name which sections apply.

**This file is a seed. Rewrite it for ScreenControl.** The sections below are the shape a
useful yardstick has; the content has to come from what this project actually decided, not from
generic best practice. A findings list generated against a yardstick the project never adopted is
noise that costs a reviewer more than it saves.

---

## §1 — What the tooling already enforces

**Fill this in first. It is the highest-value section**, because everything it lists is a finding
the pipeline must *not* produce.

Run `python -m compileall -q main.py build_plugin.py screen_control tools tests` and record what it covers:

| Tool | Gated in CI? | Covers |
|---|---|---|
| _(e.g. formatter)_ | | line length, import order, whitespace |
| _(e.g. linter)_ | | complexity, naming, dead code, magic numbers |
| _(e.g. type checker)_ | | nullability, type mismatches |

Anything in this table is **a command to run, not a finding to report**.

Note which tools are *configured but not gated in CI* — those are the ones where real violations
accumulate, and they are worth a single "run this" line rather than N hand-written findings.

## §2 — Deliberate deviations

**The section that stops a wrong review.** Every codebase deviates from generic best practice on
purpose, and a review that flags a deliberate decision as a defect burns trust fast.

| Deviation | Why | Do not flag |
|---|---|---|
| _(e.g. no use-case layer; layering is per-module)_ | _(the reason)_ | "missing use cases" |

If you find yourself about to flag something structural, check here first. If it is not listed and
it still looks deliberate, that is a **question for the gate**, not a finding.

## §3 — Architecture

What this project actually decided about boundaries, layering, and where state lives. Write what
is true here, not what a textbook says:

- Module/layer boundaries, and which direction dependencies flow.
- Where state lives, and what owns it.
- The error model — exceptions, typed returns, or both, and when each.
- The dependency-injection or composition approach, and its one non-obvious constraint.

## §4 — State and concurrency

Usually the highest-value part of an inventory, and the hardest to see by reading:

- Every piece of mutable state, and which threads/tasks/coroutines can reach it.
- Scopes created outside the standard mechanism, and whether they have an exception handler.
- Ordering assumptions that are not enforced by a type or a lock.

## §5 — Testability

- Which behaviours are actually pinned by tests, not the test file count.
- Seams that exist for substitution, and the ones that should but don't.
- Anything reaching a real clock, network, filesystem, or randomness from a unit test.

## §6 — Severity

Rank findings so a human can pick at the gate:

| Rank | Means |
|---|---|
| **1 — correctness** | a concrete input or state produces a wrong result, a crash, or data loss. Has a failure scenario |
| **2 — contract** | a public signature, documented guarantee, or project rule is broken |
| **3 — concurrency/state** | unsynchronised shared state, an unhandled scope, an unenforced ordering assumption |
| **4 — missing verification** | a behaviour with no test pinning it |
| **5 — simplification** | genuine duplication, or a clearer construct for the same thing |

Below rank 5 — naming preferences, structure you would have done differently, speculative
future-proofing — do not report at all.
