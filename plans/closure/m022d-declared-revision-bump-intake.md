# M022D — Declared Revision Bump Intake

Recorded 2026-12-11. Implemented and closed on the merge of #13.

## Qualifying revision

`74279e73828d551975aa7ec8dd1ab342d2825f7a` — the merge commit of
`fix/m022d-declared-revisions` (PR #13) into `main`. The verified revision is the
pull request head `742452560fd73fd05b586a3d6690e1e267d2faf6`, and the merge
commit's tree is `feaa04b08babe8414af02239e36a3ee9a6faff6f`, the same tree the
pull request head has. Every lane below ran on exactly the tree that landed.

## Hosted evidence

- CI run [`48818446316`](https://github.com/eggstack/eggreplay/actions/runs/48818446316)
  at `7424525`: all sixteen jobs green — `verify` on Ubuntu (stable and 1.89),
  macOS, and Windows; `python-bindings` on its four entries;
  `python-abi3-cross-version`; `dependency-boundary`; `protocol-boundary`;
  `dependency-policy`; `declared-revisions`; and `interception` on Ubuntu,
  macOS, and Windows.
- `dependency-policy` job `150137312913`: `advisories ok, bans ok, licenses ok,
  sources ok`.
- `verify (ubuntu-latest, stable)` job `150137405541`: 35 suites, 596 passed,
  0 failed, 0 ignored. M022A recorded 595 over the same 35 suites; the one test
  added since is M022E's rotation case.
- `declared-revisions` job `150137421456`: green in 5s. That is the lane M022F
  adds, running on a tree that moves eight declared pins — the strongest
  evidence available that a *planned* move passes it.

The macOS lane took two attempts, and the reason is recorded rather than
hidden because it is why this record cites a pull request run. Attempt 1 of run
`48818446316` was cancelled after the runner was never provisioned — the job
executed **zero steps** — and the `push` run at the same revision
(`48818438969`) was cancelled twice for the same reason, once after 25m54s in
the queue. Attempt 2 of the `pull_request` run passed in 3m23s with no source
or test change in between, which identifies the cancellations as
infrastructure.

## What moved

| Artifact | From | To | Upstream reference |
|---|---:|---:|---|
| `eggserve-primitives` | `=0.2.2` | `=0.2.3` | crates.io [`0.2.3`](https://crates.io/crates/eggserve-primitives/0.2.3) — `eggserve` publishes release-line tags only (`v0.2.0`, `v0.4.0`, `v0.5.0`), so a patch has no tag |
| `eggress-outbound` | `=1.0.11` | `=1.0.12` | [`v1.0.12`](https://github.com/eggstack/eggress/releases/tag/v1.0.12) |
| `rustls` | `=0.23.46` | `=0.23.48` | [`v/0.23.48`](https://github.com/rustls/rustls/releases/tag/v/0.23.48) |
| `tokio-rustls` | `=0.26.2` | `=0.26.6` | [`v/0.26.6`](https://github.com/rustls/tokio-rustls/releases/tag/v/0.26.6) |
| `tonic` | `=0.14.6` | `=0.14.9` | [`tonic-v0.14.9`](https://github.com/hyperium/tonic/releases/tag/tonic-v0.14.9) |
| `tonic-prost` | `=0.14.6` | `=0.14.9` | [`tonic-prost-v0.14.9`](https://github.com/hyperium/tonic/releases/tag/tonic-prost-v0.14.9) |
| `prost` | `=0.14.4` | `=0.14.6` | [`v0.14.6`](https://github.com/tokio-rs/prost/releases/tag/v0.14.6) |
| `prost-types` | `=0.14.4` | `=0.14.6` | the same `prost` release; the two crates are published together |

`tokio-tungstenite`, `eggserve-server`, `eggnet-tls`, `eggserve-core`, and
`tower` did not move, which is what #11 left alone. `rcgen` moved under M022E.
`eggfetch-core` is the recorded blocker below.

## Track A — the `rustls` provider decision

rustls 0.23.48 deprecates `crypto::ring::default_provider()` with "no support
for post-quantum algorithms", and `verify` runs Clippy with `-D warnings`, so
the ten call sites became a build failure the moment the pin moved. This is
observable rather than theoretical: the regenerated grouped intake (#14) failed
on exactly this, at `crates/eggreplay-intercept/src/mitm.rs`.

Both options the plan listed fail against the code. `ring::default_provider()`
is the only ring-backed constructor — `SUPPORTED_SIG_ALGS` and the `Ring`
marker are private, so a provider cannot be hand-assembled. And `aws_lc_rs`
cannot be adopted while `eggnet-tls`, `eggserve-core`, and `tokio-rustls` all
take `ring`: that puts two providers in one graph and makes the process default
ambiguous, which is the fork the dependency rules forbid.

The answer taken is the one the process already used: select by crate feature,
once. The workspace disables rustls's `aws_lc_rs` default and enables `ring`
only, and every call site reads the resolved default through
`ServerConfig::builder()` or `WebPkiServerVerifier::builder(roots)`. Twelve
construction sites across two source files and nine test files now name no
provider; the only surviving mention of
`crypto::ring::default_provider()` in the tree is the doc comment on
`build_intercept_server_config` that records why.

The provider change is commit `6074f64`, and it was verified standalone: with
the pin bumps stashed, the interception suites were green at the pre-bump
`rustls 0.23.46`. No `#[allow(deprecated)]` was added anywhere.

The consequence is recorded for operators in
[`docs/interception-ca-trust.md`](../../docs/interception-ca-trust.md):
interception offers the classical key exchange groups only, so a client that
requires a post-quantum hybrid group fails the handshake rather than
negotiating through interception. That does not change what the CA means — the
same public certificate is the anchor for the same leaves.

## Track D — the table and the intake exclusion

The table under "Declared dependency revisions" in
[`docs/release-process.md`](../../docs/release-process.md) listed six of the
fourteen exactly-pinned entries plus the `eggfetch-core` caret row. It now
lists all fourteen plus the caret row, with the roles the manifest assigns
them. The duplicate table in [`docs/architecture.md`](../../docs/architecture.md)
was removed rather than corrected a third time: it had fallen behind the
manifest twice, so the section now records roles and points at the canonical
table.

[`.github/dependabot.yml`](../../.github/dependabot.yml) excludes all fifteen
declared revisions from the grouped `cargo-patch` intake, so a declared pin
cannot arrive as grouped churn. The exclusion is observable: Dependabot
regenerated the group as #14 against post-#12 `main`, that pull request still
carried the declared pins, and after this change landed Dependabot closed it
with "Looks like these dependencies are updatable in another way".

`eggfetch-core` remains excluded from the group as a declared revision but is
still proposed individually (#16), which is correct: an exclusion removes a
proposal from a group, and the guard is what makes an unplanned one
unmergeable.

## Recorded blocker — `eggfetch-core` (#8, #16)

The adoption is blocked upstream rather than locally. Every published
`eggress-protocol-http` release requires the CONNECT seam at `^0.2.0`,
verified against the published manifests:

| `eggress-protocol-http` | `eggfetch-http-connect` requirement |
|---|---|
| 1.0.10 | `0.2.0` |
| 1.0.11 | `0.2.0` |
| 1.0.12 | `0.2.0` |
| 1.0.13 | `0.2.0` |

`eggfetch-core 0.3.0` requires `eggfetch-http-connect 0.3.0` (#8), and `0.4.1`
requires the `0.4` line (#16). Either adoption puts two versions of the same
seam in one graph. `eggress 1.0.13` is the newest release and still pins `0.2`.

Recorded condition: `eggfetch-core` stays at `0.2.2` until an
`eggress-protocol-http` release admits a newer `eggfetch-http-connect`.
Owner: maintainers. #8 and #16 are closed with a pointer to this section.

## Seam copies

`cargo tree -i <name> --workspace --all-features --edges normal` names exactly
one version for every row, and the default graph is a subset of that graph:

| Seam | Copies |
|---|---|
| `eggfetch-http-connect` | `0.2.2` only |
| `eggserve-primitives` | `0.2.3` only |
| `eggserve-core` | `0.4.0` only |
| `rustls` | `0.23.48` only |
| `tokio-rustls` | `0.26.6` only |
| `rcgen` | `0.14.10` only |
| `x509-parser` | `0.18.1` only |
| `ring` | `0.17.14` only |
| `aws-lc-rs` | absent |

## Deviations

- Eight pins moved, not the nine the plan listed. `eggfetch-core` is the
  recorded blocker, and the plan's own Track C rule required recording it
  rather than merging the fork.
- The plan predicted `eggress-protocol-http` would require
  `eggfetch-http-connect ^0.2.2`; every release requires `0.2.0`. The
  conclusion is unchanged — `0.3` is outside it either way — but the recorded
  requirement was corrected in the plan.
- Track A's two options were both unusable, so the decision is the crate-feature
  selection above. The reason is recorded in the plan, in the milestone
  comment on `build_intercept_server_config`, and in the operator document.

## Known limitations

- Interception offers the classical key exchange groups only. A client that
  requires a post-quantum hybrid group fails the handshake; that is a
  consequence of taking `ring`, not a defect to be worked around locally.
- `eggfetch-core` stays at `0.2.2`. It is the one declared revision this plan
  could not move, and #16 will keep proposing it until Eggress changes its
  requirement.
- The `interception (macos-latest)` evidence is attempt 2 of a run whose
  attempt 1 never reached a runner. Any later reader comparing runs will see
  cancellations next to this record; they are infrastructure, not a signal.
