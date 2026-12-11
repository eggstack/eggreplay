# M022F — Declared Revision Drift Guard

Recorded 2026-12-11. Implemented and closed on the merge of #13.

## Qualifying revision

`74279e73828d551975aa7ec8dd1ab342d2825f7a` — the merge commit of
`fix/m022d-declared-revisions` (PR #13) into `main`, whose tree is the verified
pull request head `742452560fd73fd05b586a3d6690e1e267d2faf6`. The guard landed
in commit `7424525`.

Its base handling was corrected afterwards in `c95d4c3`; see "Defect found and
fixed" below. The milestone's qualification is the run above, and the
correction is qualified by the pull request that carries this record and by the
post-merge `main` run it produces.

## Where it executes

- [`.github/scripts/declared-revisions.py`](../../.github/scripts/declared-revisions.py),
  308 lines, standard library only: no toolchain, no network, no writes.
- The `declared-revisions` job in [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml),
  after `dependency-boundary`. It checks out with `fetch-depth: 0` so the base
  revision is present, then selects the base in this order:
  `github.event.pull_request.base.sha` for a pull request,
  `github.event.before` for a push, and `git merge-base origin/main HEAD` when
  the event supplies neither or supplies all zeroes. With no base at all it
  compares the table only and says so on stderr.
- First execution on a real pull request: job `150137421456` in run
  [`48818446316`](https://github.com/eggstack/eggreplay/actions/runs/48818446316),
  green in 5s — on a tree that moves eight declared pins, so the pass is a
  scheduled change finding its plan rather than an empty diff.

## Fixture evidence

Every row was observed on `74279e73` in a detached worktree, on 2026-12-11,
with the guard at `c95d4c3` invoked as the job invokes it. `HEAD~1` is the
base commit for each simulated change, and the ghost base is a well-formed SHA
that no object answers to.

| Fixture | Exit | Observed |
|---|---:|---|
| baseline, no `--base` | 0 | `14 exactly pinned, 1 caret; the table agrees and every moved pin is planned`, with a stderr note that the delta was not checked |
| baseline, `--base HEAD` (nothing moved) | 0 | same line, no note |
| two declared pins moved, table kept in step, no plan | 1 | `eggserve-primitives: =0.2.3 -> =0.2.4 without a plan naming both pins`, `rustls: =0.23.48 -> =0.23.49 …`, `2 problem(s)` |
| one declared pin moved, table untouched, no plan | 1 | the consistency problem (`Cargo.toml pins =0.2.4, the table says =0.2.3`) **and** the plan problem, `2 problem(s)` |
| pin moved, table updated, plan names the artifact and both pins | 0 | the green line above |
| formatting-only change to `Cargo.toml` | 0 | green; pins are parsed, not line-matched |
| formatting-only change to the table | 0 | green, same reason |
| CRLF line endings in both parsed files | 0 | green; both parsers normalise `\r\n` |
| unreachable base, lockfile-only change, merge base available | 0 | `cannot read Cargo.toml at 0123456… (force-pushed away?); comparing against merge-base 74279e73…` on stderr, then the green line |
| unreachable base and no `origin/main` | 1 | `cannot read Cargo.toml at 0123456… and no merge base with origin/main is available; the pin delta was not checked`, with `the base revision could not be read` on stderr — and no claim that a plan is missing |

That covers the plan's five required claims: the check catches the real
failure and names the artifact; a doc edit alone does not satisfy it; a
legitimate bump with a plan passes; formatting and line endings do not make it
brittle; and the contract is documented beside it.

## What it enforces

Two rules, in one pass:

1. **Always** — the manifest under `[workspace.dependencies]` and the table
   under "Declared dependency revisions" in
   [`docs/release-process.md`](../../docs/release-process.md) must list the
   same artifacts at the same pins. A missing row, an unknown row, and a pin
   that differs between the two are all problems.
2. **With a base** — every declared pin that moved since the base needs a plan
   under `plans/implementation/` naming the artifact and both pins. A pin
   dropped outright is a problem too.

A "declared revision" is every exactly-pinned entry plus any caret range on an
`egg*` artifact. That is a rule, not a hardcoded name: it is why
`eggfetch-core`, the one caret declaration, is covered.

The check requires a **plan**, not a closure record. Closure comes later, and
requiring it at bump time would make every bump unmergeable — M020 is still
open while its revisions move.

## Documentation

The contract is stated in the four places that define verification:
[`AGENTS.md`](../../AGENTS.md), [`docs/testing.md`](../../docs/testing.md),
[`.skills/verification-qualification.md`](../../.skills/verification-qualification.md),
and [`architecture/12-testing-and-qualification.md`](../../architecture/12-testing-and-qualification.md),
and the required-check lists in `docs/release-process.md` include the lane.

## Defect found and fixed

The first version compared against `github.event.before` unconditionally. A
force-push makes that commit unreachable — `actions/checkout` fetches the built
ref, not every branch — and the guard then reported

```text
cannot read Cargo.toml at <sha>: ... returned non-zero exit status 128
declared-revisions: 1 problem(s); a declared revision needs a plan ...
```

which is a missing-plan verdict for an unreadable input. It failed closed, so
nothing unsafe could merge, but it was unpassable: Dependabot rebases by
force-pushing, so #9's rebased pull request went red for a reason no plan could
fix. That is the intake path this lane exists to protect.

`c95d4c3` falls back to `git merge-base origin/main HEAD` — the branch point a
rebase produces — reports the substitution on stderr, and separates base
problems from plan problems so the summary describes the problem that is
present. With no merge base available it still fails closed, with an
input-problem message rather than a plan one.

The defect was found by the lane's first real use, not by its fixtures, which is
why the F6 and F7 rows above exist.

## Observed after landing

`rcgen` 0.14.12 (#15) is an open proposal that moves a declared pin and names
no plan. The guard is what makes it unmergeable; it is a correct proposal and a
correct failure at the same time. `eggfetch-core` 0.4.1 (#16) was
closed instead, because no Eggress release admits its CONNECT seam and no plan
could make it mergeable.

## Known limitations

- It checks declared intent, not resolution. A `cargo update` inside a declared
  caret range (`eggfetch-core` `0.2.x`) moves `Cargo.lock` and not
  `Cargo.toml`, so the guard is silent; `cargo deny` and the lockfile diff own
  that case. This is deliberate and is the reason the check does not replace
  `deny`.
- On a scheduled run the base resolves to `HEAD`, so the weekly cron compares
  the table and the delta comes from pull requests. The cron exists for the
  advisory refresh that `dependency-policy` owns, not for this lane.
- It is not a merge gate by itself: `main` has no branch protection, so the
  lane reports rather than blocks. A red `declared-revisions` job is evidence a
  reviewer can act on, and it is listed in the required set so a protected
  branch would enforce it.
- The plan requirement is substring-based: a plan that names the artifact and
  both pins satisfies it, even if the plan says something else about them. The
  check cannot judge intent, only traceability.
