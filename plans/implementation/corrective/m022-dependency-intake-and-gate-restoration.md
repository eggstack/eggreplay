# M022 — Dependency Intake and Gate Restoration

Status: closed
Depends on: none to open; M022A–M022F for closure

## Why this program exists

The 2026-12-10 review of the six open Dependabot pull requests (#4, #6, #7,
#8, #9, #11) established that **no pull request is the reason `main` is red**.

`main` failed `dependency-policy` on every hosted run from 2026-11-23 onward,
for causes external to the tree:

| Window | Finding | Evidence |
|---|---|---|
| 2026-11-23 → 2026-11-30 | `error[vulnerability]`: stack overflow in `Url::origin()` on nested `blob:` URLs, against `url 2.5.8` | runs `45213014191`, `46469104084` |
| 2026-12-07 | the same advisory, plus `error[yanked]` for `pin-project-lite 0.2.17` | run `47875785465`, job `146826947264` |
| 2026-12-10 | `error[yanked]` for `pin-project-lite 0.2.17` and `serde`/`serde_core`/`serde_derive 1.0.229` | run `48465565120`, job `148876568397` |
| 2026-12-11 | the same yanks, plus three advisories against `serde_json 1.0.151` (`RUSTSEC-2026-0649`, `-0650`, `-0659`) | local `cargo deny` during M022A implementation |

[`deny.toml`](../../../deny.toml) sets `yanked = "deny"` so that a yanked
release fails the job rather than warning, and it carries no severity
threshold. Both findings are therefore policy-correct failures, and neither is
a reason to add an exception.

Two consequences set the shape of this program.

1. **The queue cannot be drained while the baseline is red.** The release
   process requires `dependency-policy` — with the six other named checks —
   for a qualifying revision, and records that requirement as an
   operator-confirmed repository setting rather than a fact of the checkout
   ([`docs/release-process.md`](../../../docs/release-process.md)). Where that
   setting is in force, every pull request in the queue is blocked by a failure
   none of them introduced.
2. **The `verify` lane's verdict is not reproducible.** The regression test
   `candidate_never_forwards_fixture_host_framing_or_proxy_credentials`
   forbids the literal `999` with a substring scan over the whole captured
   request, while the request it captures carries the target's ephemeral port
   in `Host`. Two hosted runs on one head disagree: for #9, run `44537307603`
   passed and run `44537322952` failed on head `92e19105`; for #8, run
   `44537290373` passed and run `44537310818` failed on head `fb2e8a91`.

Intake also has a governance defect that this program closes at the source.
The `cargo-patch` group in
[`.github/dependabot.yml`](../../../.github/dependabot.yml) is documented as
unable to "move a transport pin without a plan", but every declared revision in
the root manifest is `=`-pinned, so every bump of one is a *patch* bump and the
group moves it. That group pull request has now been closed and regenerated
twice without merging — #5 (11 updates, closed 2026-11-26), #10 (14 updates,
closed 2026-12-10T03:35:10Z), #11 (15 updates, opened 2026-12-10T03:35:41Z).

## Review state at 2026-12-10

All six pull requests are based on `ae850bc1`. That revision is the base of
record for this review only; it is not a qualifying revision, and this plan
claims no release evidence for it.

| PR | Change | Observed state | Disposition |
|---|---|---|---|
| #4 | github-actions group, 5 updates | `CLEAN`, 30 checks green | M022C |
| #6 | `pyo3` 0.29.2 → 0.29.3 | `CLEAN`, 30 checks green | M022C |
| #9 | `uuid` 1.26.1 → 1.29.3, lockfile only | red only on the M022B defect | M022C |
| #8 | `eggfetch-core` 0.2.2 → 0.3.0 | red only on the M022B defect | M022D |
| #11 | cargo-patch group, 15 updates | two real failures: transport pins without a plan, and a `rustls` deprecation made fatal by `-D warnings` | split: `url` half → M022A, transport half → M022D |
| #7 | `rcgen` 0.13.2 → 0.14.10 | four compile errors in the CA/leaf path | M022E |

The `CLEAN` rows are date-dependent: their checks last ran on 2026-11-19,
before the advisory and the yanks. A re-run on either head fails
`dependency-policy` through no fault of the diff.

## Program decomposition

| ID | Plan | Status | Depends on | Primary result |
|---|---|---|---|---|
| M022A | [`m022a-advisory-and-yank-baseline.md`](m022a-advisory-and-yank-baseline.md) | ready | — | `dependency-policy` green on `main`; `url` fixed; yanked resolutions replaced; no declared revision moves |
| M022B | [`m022b-regression-gate-integrity.md`](m022b-regression-gate-integrity.md) | ready | — | the port-derived regression failure removed; the `verify` verdict becomes reproducible |
| M022C | [`m022c-ordinary-dependency-intake.md`](m022c-ordinary-dependency-intake.md) | blocked | M022A, M022B | #4, #6, #9 landed on post-baseline evidence |
| M022D | [`m022d-declared-revision-bump-intake.md`](m022d-declared-revision-bump-intake.md) | blocked | M022A, M022B | #8 and the transport half of #11 through the plan process; `rustls` provider decision; declared-revision table reconciled; intake exclusion |
| M022E | [`m022e-rcgen-0-14-migration-and-ca-requalification.md`](m022e-rcgen-0-14-migration-and-ca-requalification.md) | blocked | M022D | `rcgen` 0.14 migrated and the CA lifecycle re-qualified, or a deferral recorded with an owner |
| M022F | [`m022f-declared-revision-drift-guard.md`](m022f-declared-revision-drift-guard.md) | blocked | M022D | a declared revision cannot move without a plan naming it |

## Program rules

1. **Baseline before intake.** No pull request in this queue merges on evidence
   older than the M022A and M022B landings, including the two that read
   `CLEAN` today.
2. **No broad lockfile refresh.** A targeted update with a reviewed diff, as
   M020 did; not a whole-lockfile refresh that happens to clear the gate.
3. **Declared revisions move by plan and closure record**, per
   [`docs/release-process.md`](../../../docs/release-process.md). A green
   matrix is not that record.
4. **The code is the authority.** Where a plan assumption and the tree
   disagree, the tree wins and the plan is corrected in the same change.
   M021E is not amended by this program; M022F supersedes its intake guidance.
5. **One logical change per commit.** A dependency bump, a test correction, and
   a provider decision are three changes.
6. **Never widen a capability to make a bump compile.** No new feature, no
   activation of the optional SSH path, no HTTP/2 or gRPC surface gained as a
   side effect of an upgrade.
7. **Record what is deferred.** A deferral needs a package, a version, an
   owner, and the condition that removes it — the shape `deny.toml` already
   uses for its advisory exceptions.
8. **One copy per seam.** A second `eggfetch-http-connect`, `x509-parser`,
   or `eggserve-primitives` in any graph is a finding, not an accepted
   duplicate. After a seam move, `cargo tree -i <seam>` must name exactly one
   version in both the default and the `--all-features` graphs.

## Sequencing

| Wave | Plans | Why |
|---|---|---|
| 1 | M022A, M022B | disjoint files (lockfile against regression test); both are `ready`; together they make the gate mean something |
| 2 | M022C, M022D | both blocked on wave 1; they may be active together, but must land serially because each rewrites `Cargo.lock` |
| 3 | M022E | after M022D, because the provider decision and the `rcgen` rewrite touch the same call sites in `mitm.rs` and `leaf.rs` |
| 4 | M022F | after M022D, because the reconciled table is the guard's source of truth |

## Program acceptance

- `main` is green on all seven required checks, and the `verify` verdict is
  reproducible.
- Every pull request in the 2026-12-10 queue is merged or closed with a
  pointer to the plan that owns it.
- No declared revision differs from `docs/release-process.md`, and no advisory
  exception was added.
- M022F's guard is in the required checks, so the next grouped bump cannot
  repeat #11.

## Out of scope

- Any new protocol or capability tier, including HTTP/3.
- Adopting an HTTP, TLS, or serving stack inside EggReplay.
- The `chrono` migration, which is a separate scheduled plan
  ([`m021e-supply-chain-and-security-governance.md`](m021e-supply-chain-and-security-governance.md)
  Track C).
- Closing or merging any pull request as part of writing this plan.

## Closure evidence required

Each subplan closes on its own evidence: the qualifying revision, the hosted
run URLs, the exact commands and per-suite counts, and the deviations. Then
update [`plans/registry.md`](../../registry.md) — both the row and the
current-execution prose — and add a record under
[`plans/closure/`](../../closure/README.md). Historical closure records are
immutable; a later correction is a new record.
