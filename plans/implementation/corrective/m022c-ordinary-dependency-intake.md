# M022C — Ordinary Dependency Intake

Status: blocked
Depends on: M022A, M022B

## Objective

Land the three pull requests that move no declared revision and no transport
artifact — #4, #6, and #9 — each on hosted evidence created after the baseline
landings.

## Why these are safe to land out of band

None of the three appears in the declared-revision table in
[`docs/release-process.md`](../../../docs/release-process.md), none appears in
the `dependency-policy` finding, and none changes a feature, a profile, or a
capability tier. They are ordinary version intake and are reviewed like any
other change.

## Scope and order

| Order | PR | Files | Change | Why it is low risk |
|---|---|---|---|---|
| 1 | #4 | `.github/workflows/{ci,fuzz,python-wheels}.yml` | 5 action pin replacements, 11 `uses:` lines | pin-only; no `permissions:` change; the `ci.yml` half is exercised on pull requests, the artifact half is not |
| 2 | #6 | `crates/eggreplay-python/Cargo.toml`, `Cargo.lock` | `pyo3 =0.29.2` → `=0.29.3` | patch bump of the abi3 binding layer; wheel and cross-version lanes green |
| 3 | #9 | `Cargo.lock` | `uuid 1.26.1` → `1.29.3` | lockfile only; semver-compatible for a 1.x crate |

Land serially. #4 touches no Cargo file and cannot conflict. #6 and #9 both
rewrite `Cargo.lock`, so each landing invalidates the other's hunk and the
second must be re-run after the first merges.

## #4 — action pins

Verified at review: 11 `uses:` replacements and **zero** non-`uses:` changed
lines, so no `permissions:` block is touched and the least-privilege posture is
unchanged. checkout v7's breaking change is scoped to fork checkout under
`pull_request_target` and `workflow_run`; neither trigger exists in the tree.
All four `setup-uv` steps keep `version: '0.8.22'`, so the uv toolchain does not
drift with the action's major version, and `maturin==1.14.1` and
`cargo-fuzz 0.13.2` stay pinned.

The upload/download pair is bumped together inside `python-wheels.yml`, and the
green checks do **not** exercise that handshake. That workflow runs on
`workflow_dispatch` and on `push` to `main` with path filters, never on a pull
request, and `ci.yml` uses no artifact action at all; the
`abi3-interpreter-smoke` job that downloads the `eggreplay-*` artifact lives in
`python-wheels.yml:98`. Qualify the handshake with one `workflow_dispatch` run
of that workflow and record the run. `download-artifact` v8 also makes
`digest-mismatch` default to `error` where earlier releases warned; that is
fail-closed and should stand, so set it explicitly at the call site rather than
letting an action default carry the policy.

Recorded, not fixed here: `dtolnay/rust-toolchain` stays SHA-pinned and is not
part of the group.

## #6 — pyo3

`crates/eggreplay-python/Cargo.toml` moves `pyo3 = "=0.29.2"` to `=0.29.3`;
`pyo3-async-runtimes` stays `=0.29.0` and `abi3-py311` is unchanged. The
`python-abi3-cross-version` lane and the CPython 3.14 lane both passed, so the
abi3 surface is intact. Rebuild the extension before running the pytest loop
locally; a stale `.so` produces failures that look like test bugs.

## #9 — uuid

Lockfile only, and it resolves `1.29.3`, not the `1.29.2` in the pull
request's title and body: Dependabot resolves `^1` to the latest compatible
release. Record the resolved version, not the declared one. The bump is
backward-compatible for a 1.x crate, and it arrives as an individual pull
request because the group takes patch updates only — consistent with the
configuration, not a grouping defect. Its only observed red is the M022B
defect.

## Per-pull-request acceptance

Every item must hold on the pull request's own head, on a run created after
M022A and M022B have landed:

- all seven required checks green, including `dependency-policy`;
- the change confined to the files listed in the scope table;
- no declared revision, feature, or profile different from the pre-M022
  baseline.

Re-running an existing green check is not evidence: it has to be evaluated
again against the post-baseline tree.

## Non-goals

- No declared revision moves here (M022D, M022E).
- No workflow restructuring, no `permissions:` change, no new action.
- No broad lockfile refresh carried along with #9.

## Acceptance

M022C may be marked implemented when #4, #6, and #9 are merged, each on a
post-baseline green run, with no declared revision change. It closes with a
record under [`plans/closure/`](../../closure/README.md) listing the three
merge revisions and their runs.
