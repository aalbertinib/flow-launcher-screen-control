# Architecture — what ScreenControl decided

_Last verified: 2026-11-28._

Layer 3 reference, **yours** (seeded once, never overwritten). Every spec or plan stage checks its
design against this file, and every verify stage checks the diff against it. A design that
contradicts it is either a mistake or a decision to change this file. Both are fine, but only the
second one gets written down here.

**This is a seed. Rewrite it from the code.** Generic best practice here makes reviews wrong. Write
down what the project actually does. Leave a section as `unknown` rather than guess. `icm-verify`
re-checks it against the source.

## Boundaries

Modules or layers, and which way dependencies flow. One line each.

| Module / layer | Owns | May depend on | Must not depend on |
|---|---|---|---|
| _(e.g. `domain/`)_ | | | |

## Where shared code lives

Most agent slop comes from re-creating something that already exists. Name the places a change
should look **before** writing a new helper, type, client or abstraction:

| Need | Existing home | Example |
|---|---|---|
| _(e.g. HTTP calls)_ | _(e.g. src/net/client.ts — in backticks once it is a real path, so `icm check` follows it)_ | _(the one call to copy)_ |
| _(e.g. date/time formatting)_ | | |
| _(e.g. errors and results)_ | | |

## State, errors, composition

- Where state lives, and what owns it.
- The error model: exceptions, typed results, or both, and when to use each.
- How dependencies are wired (DI, factories, modules), and its one non-obvious constraint.

## Deliberate deviations

Things that look wrong but are on purpose, so a review does not "fix" them:

| Deviation | Why |
|---|---|
| | |
