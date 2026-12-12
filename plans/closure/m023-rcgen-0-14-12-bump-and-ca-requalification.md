# M023 — rcgen 0.14.12 Bump and CA Re-qualification

Recorded 2026-12-12. Implemented and closed on the merge of #15.

## Qualifying revision

`1d3842732cd148a2cdca70a551a6168675b30618` — the merge commit of
`dependabot/cargo/rcgen-0.14.12` (PR #15) into `main`. Its tree is identical
to the pull request head `aecf85de92b112c4048e01774cbb671c6d6c4da5`;
`git diff aecf85d 1d38427` is empty.

## What moved

| Artifact | From | To |
|---|---|---|
| `rcgen` | `=0.14.10` | `=0.14.12` |

`Cargo.lock` moves `rcgen` and nothing else. `pyo3` stays `0.29.3` and
`uuid` stays `1.29.3`; #15's own lockfile, opened against the pre-#6,
pre-#9 tree, would have reverted both. The bump was applied with a targeted
`cargo update -p rcgen --precise 0.14.12`, not a grouped refresh.

`docs/release-process.md` moves the `rcgen` row of the declared-revision
table from `=0.14.10` to `=0.14.12` in the same change, which is what the
`declared-revisions` lane requires.

## The break, and what fixed it

`rcgen` v0.14.11 moved `KeyPair::generate()` from
`PKCS_ECDSA_P256_SHA256` to `PKCS_ECDSA_P384_SHA384`. Interception's CA
trust policy is ECDSA P-256 with SHA-256, so the product refused everything it
generated: 21 interception tests failed with `CaError::UnsupportedAlgorithm`,
and `eggreplay ca init` failed closed with "unsupported CA algorithm (ECDSA
P-256 with SHA-256 is required)". The plan records the full reproduction.

Three call sites now state the algorithm instead of inheriting the crate's
moving default:

| Site | Change |
|---|---|
| `crates/eggreplay-intercept/src/ca.rs:332` (`CaAuthority::create_new`) | `KeyPair::generate()` → `KeyPair::generate_for(&rcgen::PKCS_ECDSA_P256_SHA256)` |
| `crates/eggreplay-intercept/src/ca.rs:1064` (test fixture key) | the same |
| `crates/eggreplay-intercept/src/leaf.rs:369` (`LeafIssuer::issue`) | the same |

The import path needed no pin and got none: `rcgen_key_pair`
(`crates/eggreplay-intercept/src/ca.rs:673`) recovers the algorithm from the
parsed key bytes, so a P-256 CA written by any version of the crate still
imports. That is the compatibility half of the fix, and it is what the second
new test pins.

## New coverage

| Test | File | Asserts |
|---|---|---|
| `issued_leaf_keeps_the_p256_identity` | `crates/eggreplay-intercept/src/leaf.rs:575` | the issued leaf's subject key is still P-256 and its signature is still ECDSA-with-SHA256 |
| `import_accepts_a_ca_whose_key_predates_the_crate_default` | `crates/eggreplay-intercept/tests/ca_leaf.rs:164` | a P-256 CA whose key was written before the crate's default moved still imports |

Both were verified to fail without their fix — the first with `left: 97,
right: 65` (a P-384 subject key is 97 bytes, a P-256 one 65), the second with
`import: UnsupportedAlgorithm`. Both ran and passed on the Ubuntu, macOS,
and Windows interception lanes.

## Hosted evidence

Run `48932568015` (`push`, `main`, `1d38427`) — 16 jobs, all green:
<https://github.com/eggstack/eggreplay/actions/runs/48932568015>

| Job | ID | Result |
|---|---|---|
| `verify (ubuntu-latest, stable)` | `150498150871` | 35 suites, 598 passed, 0 failed |
| `verify (ubuntu-latest, 1.89.0)` | `150498150829` | green |
| `verify (macos-latest, stable)` | `150498150681` | green |
| `verify (windows-latest, stable)` | `150498150648` | green |
| `interception (ubuntu-latest)` | `150498150845` | 18 suites, 267 passed, 0 failed |
| `interception (macos-latest)` | `150498150685` | 18 suites, 267 passed, 0 failed |
| `interception (windows-latest)` | `150498150910` | 18 suites, 264 passed, 0 failed |
| `declared-revisions` | `150498150838` | green |
| `dependency-boundary` | `150498150717` | green |
| `dependency-policy` | `150498150751` | green |
| `protocol-boundary` | `150498150596` | green |
| `python-abi3-cross-version` | `150498150759` | green |
| `python-bindings` (ubuntu 3.11 / 3.14, macOS 3.11, Windows 3.11) | `150498150795`, `150498150969`, `150498150909`, `150498150670` | green |

The pull request run `48931427038` (`pull_request`, `aecf85de`) is green on
the same 16 jobs.

The Windows interception lane reports 264 where the other two report 267,
across the same 18 suites. The difference is three pre-existing Unix-only
tests, one each in `crates/eggreplay-intercept/tests/ca_leaf.rs`,
`crates/eggreplay-cli/src/main.rs`
(`symlink_target_is_refused_without_following_it`), and
`crates/eggreplay-cli/tests/har_migrate.rs`
(`har_export_and_loss_reports_are_private_on_unix`). This change adds no
platform-gated test.

The CA policy-reason assertions — `NotCa`, `MissingKeyCertSign`,
`Expired`, `NotYetValid` rather than `UnsupportedAlgorithm` — are in the
`eggreplay-intercept` lib unit suite, which reports 66 passed on all three
platforms. The precedence is distinct again because the fixture key is
pinned, not because the assertion changed.

## Local gate

On the merged tree (`1d38427`):

```sh
cargo fmt --all -- --check
cargo check --workspace --all-targets --all-features --locked
cargo clippy --workspace --all-targets --all-features --locked -- -D warnings
cargo test --workspace --all-features --locked --no-fail-fast
```

`fmt`, `check`, and `clippy` are clean. The test run reports 35 suites, 598
passed, 0 failed.

## The recorded flake

The first local gate run on the merged tree failed one test:
`recording::tests::websocket_relay_records_bidirectional_messages_and_clean_close`
in `eggreplay-http` (`relay timed out: Elapsed`,
`crates/eggreplay-http/src/recording.rs:2681`). It passes 3/3 in isolation,
and the full suite passes 598/598 on re-run. It is the flake the plan
recorded before the merge, in a crate this change does not touch, and it did
not occur in any hosted job on any platform. It is recorded here rather than
hidden.

## Seam copies

`cargo tree -i rcgen` names `0.14.12` only, in the default graph and in the
`--all-features` graph. `cargo tree -i x509-parser` names `0.18.1` only,
`cargo tree -i ring` names `0.17.14` only, and `aws-lc-rs` is absent from
both graphs. No rcgen fork, patch, or vendored copy exists.

`cargo deny check advisories bans licenses sources` reports `advisories ok,
bans ok, licenses ok, sources ok`. No new advisory exception was added and no
`#[allow(deprecated)]` was used.

## The interception support matrix

Unchanged. No protocol, ALPN default, tier, or feature moved;
`eggreplay-intercept` remains an H1-only leaf that no product crate depends
on, and `eggreplay-python` remains a leaf in both directions.

## Deviations

- The flake the plan predicted did recur once, locally, and did not recur on
  the second run and did not appear in any hosted job.
- #15's branch was rebased by hand rather than by Dependabot. Dependabot
  rebases only on conflict, and the branch was stale without conflicting — the
  same situation as #6, where the rebase was also done by hand. The audited
  result: the lock diff between `main` and the PR head moves `rcgen` and
  nothing else, so `pyo3` and `uuid` are unmoved.
- The pull request carries two commits: Dependabot's bump (`5374767`) and the
  compatibility fix (`aecf85d`), so the version move and the code change
  stay separately reviewable.
- The leaf pin is a judgement, not a necessity. With only the CA pinned, the
  interception suite is also green — rcgen takes the certificate's signature
  algorithm from the issuer and the subject key from the subject, so a P-384
  leaf signed by a P-256 CA is a valid ECDSA-with-SHA256 signature. The leaf
  stays P-256 so that a patch release does not move what the product issues.

## Track B — deferred, not rejected

Adopting P-384 deliberately remains open, with the maintainers as owner. The
removal condition is unchanged from the plan: adopt it when a plan exists that
moves the CA policy to accept both curves for import and issues P-384 for new
material, re-qualifies the matrix, and states the operator-visible change.
Until then `rcgen` stays at `=0.14.12` under Track A and the default does
not move.

## Known limitations

- `rcgen` stays at `=0.14.12` rather than the newest patch. The pin is exact
  and the `declared-revisions` guard fails an unplanned move, so a later patch
  is a new plan-and-closure.
- The `eggreplay-http` WebSocket relay flake above is unresolved and
  pre-existing.
- #17, the grouped `cargo-patch` pull request, is still open and
  unmergeable: its lockfile would revert `pyo3` to `0.29.2` and `uuid` to
  `1.26.1`. It needs a Dependabot rebase before it can be assessed.
