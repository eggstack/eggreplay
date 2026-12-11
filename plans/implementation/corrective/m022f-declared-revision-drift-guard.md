# M022F — Declared-Revision Drift Guard

Status: implemented
Depends on: M022D (its reconciled table is the guard's source of truth)

## Objective

Make it impossible to change a declared revision without a plan that names it.

## Why a guard, and not just a corrected configuration

M022D fixes this queue: it reconciles the table and excludes the declared
revisions from the automated group. Neither survives the next month. The group
pull request has already been closed and regenerated twice (#5, #10, #11), and
every regeneration is a fresh chance for a reviewer to merge a transport bump
because the diff looked like a patch bump.

A reviewer currently has to reconstruct the policy by comparing the root
manifest with a table that disagrees with it. The guard makes the disagreement
the failure instead of the reviewer's problem.

## Scope

- A workspace check that reads the exactly-pinned entries from the root
  `Cargo.toml` and the declared-revision table from
  [`docs/release-process.md`](../../../docs/release-process.md), and fails when
  either side changes without a plan under `plans/implementation/` that names
  the artifact and the pin delta.
- The check requires a **plan**, not a closure record. The record comes at
  closure — M020 is still open — and requiring it at bump time would make every
  bump unmergeable.
- The comparison parses pins rather than matching raw lines, so a formatting
  change is not a violation and a moved pin cannot hide in one.
- Add the check to the required set, and document it in the four places that
  state the verification contract:
  [`AGENTS.md`](../../../AGENTS.md), [`docs/testing.md`](../../../docs/testing.md),
  [`.skills/verification-qualification.md`](../../../.skills/verification-qualification.md),
  and [`architecture/12-testing-and-qualification.md`](../../../architecture/12-testing-and-qualification.md).

## Required evidence

| Claim | Evidence |
|---|---|
| the check catches the real failure | replay #11's manifest diff with no plan and confirm the check fails, naming `eggserve-primitives` |
| the check is not satisfiable by a doc edit alone | a pin change plus a table edit with no plan still fails |
| the check passes a legitimate bump | a pin change plus a plan naming the artifact passes |
| the check is not brittle | a formatting-only change to either side passes; a CRLF checkout passes |
| the contract is documented | the four documents above updated in the same change |

## Verification

The supported gate, plus the guard itself run against the three fixtures above.
The guard is not permitted to weaken an existing lane: if it needs to read the
manifest, it does so in-process and adds no dependency to a product crate.

## Non-goals

- No network access at check time; a guard that needs the registry is a guard
  that fails for the wrong reason.
- No replacement of `cargo deny`. This checks declared intent, not licences or
  advisories.
- No auto-fix, and no auto-merge of anything.

## Acceptance

M022F may be marked implemented when the check is in the required set, the
three fixtures behave as stated, and the verification contract is updated in
all four documents. It closes with a record naming the landing revision and a
hosted run in which the guard executes.
