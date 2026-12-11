# M022 — Dependency Intake and Gate Restoration

Recorded 2026-12-11. Implemented and closed when M022C merged.

## Program acceptance

| Requirement | Evidence |
|---|---|
| `main` is green on every required check, and the `verify` verdict is reproducible | CI run [`48876967177`](https://github.com/eggstack/eggreplay/actions/runs/48876967177) at `2a3310d`: 16/16 green, including `verify (ubuntu-latest, stable)` `150308142372`, `dependency-policy` `150308142394`, and `declared-revisions` `150308142492` |
| Every pull request in the 2026-12-10 queue is merged or closed with a pointer | #4, #6, #9 merged; #7, #8, and #11 closed with pointers to their plans; #16, a re-proposal of #8 on a later base, closed the same way |
| No declared revision differs from `docs/release-process.md`, and no advisory exception was added | the guard reports `14 exactly pinned, 1 caret; the table agrees` on every run, and `deny.toml` gained no exception |
| M022F's guard is in the required checks, so the next grouped bump cannot repeat #11 | the `declared-revisions` lane is in the required set and executes on every push and pull request |

The `verify` verdict is reproducible rather than merely green once: the same
suites ran green at `ba92cd33`, `74279e73`, `9b6e9ad`, `9411d67`, and `2a3310d`,
and the port-derived failure M022B removed never recurred.

## Subplan closures

| Milestone | Record | Merge |
|---|---|---|
| M022A | [`m022a-advisory-and-yank-baseline.md`](m022a-advisory-and-yank-baseline.md) | #12, `ba92cd33` |
| M022B | [`m022b-regression-gate-integrity.md`](m022b-regression-gate-integrity.md) | #12, `ba92cd33` |
| M022C | [`m022c-ordinary-dependency-intake.md`](m022c-ordinary-dependency-intake.md) | #4 `9b6e9ad`, #9 `9411d67`, #6 `2a3310d` |
| M022D | [`m022d-declared-revision-bump-intake.md`](m022d-declared-revision-bump-intake.md) | #13, `74279e73` |
| M022E | [`m022e-rcgen-0-14-migration-and-ca-requalification.md`](m022e-rcgen-0-14-migration-and-ca-requalification.md) | #13, `74279e73` |
| M022F | [`m022f-declared-revision-drift-guard.md`](m022f-declared-revision-drift-guard.md) | #13 `74279e73`; base handling fixed in `c95d4c3` |

## What the program left behind

- one declared-revision table, in the release process, kept in step with the
  manifest by a check rather than by review;
- an intake that cannot move a declared pin as grouped churn, and a lane that
  makes an unplanned move unmergeable;
- one crypto provider, selected by crate feature at the interception boundary,
  with no call site naming a provider;
- `rcgen` 0.14.10 and `x509-parser` 0.18.1, one copy each, with the CA
  lifecycle re-qualified;
- `eggfetch-core` 0.2.2 with a recorded blocker, an owner, and the condition
  that removes the record.

## Not adopted

`eggfetch-core` 0.3.0 and 0.4.1 (#8, #16) are blocked upstream and closed
with the blocker record. `rcgen` 0.14.12 (#15) is open: it is a live proposal
that needs its own plan, and the guard keeps it unmergeable until one exists.
Neither is a defect in this program.
