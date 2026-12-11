# M022D — Declared-Revision Bump Intake

Status: implemented
Depends on: M022A, M022B

## Objective

Move the declared Eggstack and TLS revisions through the plan-and-closure
process that [`docs/release-process.md`](../../../docs/release-process.md)
requires, adopt #8 and the transport half of #11, decide the `rustls` provider
question, reconcile the declared-revision table with the manifest, and stop the
automated intake from moving these pins.

## What the policy requires

The release process states that "Every Eggstack and TLS artifact is pinned
**exactly** in the root `Cargo.toml`, except `eggfetch-core`, which is a caret
range held by `Cargo.lock`", and that "A transport version bump is a plan with a
closure record, not a `cargo update`".

Nothing there exempts a bump that happens to arrive as a patch. Most of the
bumps below are exactly pinned, so their bumps *are* patch bumps, and the policy
still applies. `eggfetch-core` moves through its caret range but is still a
declared revision and still a transport change.

## Revisions in scope

| Artifact | Current | Proposed | From | Kind |
|---|---:|---:|---|---|
| `eggfetch-core` | `0.2.2` (caret) | `0.3.0` — **blocked** | #8 | delegated outbound client |
| `eggserve-primitives` | `=0.2.2` | `=0.2.3` | #11 | inbound serving primitives |
| `eggress-outbound` | `=1.0.11` | `=1.0.12` | #11 | raw route establishment |
| `rustls` | `=0.23.46` | `=0.23.48` | #11 | TLS |
| `tokio-rustls` | `=0.26.2` | `=0.26.6` | #11 | TLS |
| `tonic` | `=0.14.6` | `=0.14.9` | #11 | gRPC oracle, dev edge only |
| `tonic-prost` | `=0.14.6` | `=0.14.9` | #11 | gRPC oracle, dev edge only |
| `prost` | `=0.14.4` | `=0.14.6` | #11 | protobuf runtime |
| `prost-types` | `=0.14.4` | `=0.14.6` | #11 | protobuf types |

`tokio-tungstenite`, `eggserve-server`, `eggnet-tls`, `eggserve-core`, and
`tower` do not move. #11 leaves them alone, so the inbound serving and TLS
facades do not move with the bumps above — say that explicitly in the change,
because a reader will assume they did.

## Recorded blocker — `eggfetch-core` 0.3.0

The adoption of #8 is blocked, and the condition is upstream rather than local.
Every `eggress-protocol-http` release requires the CONNECT seam at `^0.2.0`:

| `eggress-protocol-http` | `eggfetch-http-connect` requirement |
|---|---|
| 1.0.10 | `0.2.0` |
| 1.0.11 | `0.2.0` |
| 1.0.12 | `0.2.0` |
| 1.0.13 | `0.2.0` |

`eggfetch-core 0.3.0` requires `eggfetch-http-connect 0.3.0`, so adopting it
puts two versions of the seam in the `--all-features` graph — exactly the fork
Track C rules out. `eggress 1.0.13` is the newest release and still pins
`0.2`. The requirement is `0.2.0`, not the `0.2.2` this plan predicted;
either way `0.3` is outside it.

Recorded condition: `eggfetch-core` stays at `0.2.2` until an
`eggress-protocol-http` release admits `eggfetch-http-connect ^0.3`. Owner:
maintainers. Remove this record when that release exists and the adoption is
re-proposed. #8 is closed with a pointer to this record rather than merged.

## Track A — the `rustls` provider decision

`rustls 0.23.48` deprecates `rustls::crypto::ring::default_provider()` with the
message "no support for post-quantum algorithms". `verify` runs Clippy with
`-D warnings`, so the deprecation becomes a build failure at two call sites:

| Site | Use |
|---|---|
| [`crates/eggreplay-intercept/src/mitm.rs`](../../../crates/eggreplay-intercept/src/mitm.rs) line 345 | MITM |
| [`crates/eggreplay-intercept/src/leaf.rs`](../../../crates/eggreplay-intercept/src/leaf.rs) line 428 | leaf issuance |

This is why `verify (ubuntu-latest, 1.89.0)` and
`verify (macos-latest, stable)` fail on #11, and why the remaining `verify`
jobs were cancelled.

Do **not** answer it with `#[allow(deprecated)]`. The provider decides which
TLS implementation signs and verifies intercepted traffic: a trust decision,
not a lint. Choose between installing a provider explicitly at the interception
entry point and moving to the provider the deprecation points at, record the
choice, and state its consequence in
[`docs/interception-ca-trust.md`](../../../docs/interception-ca-trust.md).

Required behaviour:

- one provider selection, at the interception boundary, not per call site;
- the deprecation error gone with no blanket allow;
- no second provider in the graph;
- intercepted TLS still completes under the selected provider, with a test.

## Track B — upstream evidence

Per bump, cite the upstream release note and say what it changes for the seam
EggReplay delegates. `eggfetch-core` 0.2.2 → 0.3.0 is semver-breaking for a 0.x
crate and is the outbound client — HTTP-version negotiation, TLS verification,
pooling, and upgraded connection IO. CI showing that no source change is
required is not the claim "behaviour is unchanged". For `eggress-outbound`
1.0.11 → 1.0.12 and `eggserve-primitives` 0.2.2 → 0.2.3, confirm that no
feature name, ALPN default, or policy API changed. "The tests pass" is not
upstream evidence.

## Track C — graph delta and boundary evidence

| Claim | Evidence |
|---|---|
| `tonic` stays a dev edge | `cargo tree -e normal -p eggreplay-http` shows no `tonic`, and the [`AGENTS.md`](../../../AGENTS.md) rule holds |
| no new package enters a product graph | `cargo tree --workspace -e normal` before and after, diffed |
| the optional profiles stay narrow | `dependency-boundary` and `protocol-boundary` green |
| the SSH path stays inert | the `advisory-not-detected` warnings for `rsa` and `russh` still appear; if they vanish, an ignored advisory became reachable — [`deny.toml`](../../../deny.toml) says so for `RUSTSEC-2026-0492` |

The delta above runs with `-e normal`, which cannot see a duplicate that
enters through a dev edge. One does. On #8's head,
`cargo tree -i eggfetch-http-connect --all-features` is ambiguous between
`0.2.2` (through `eggress-protocol-http 1.0.11`) and `0.3.0` (through
`eggfetch-core 0.3.0`'s optional `proxy` feature, which only the
`eggfetch-core` entry in
[`eggreplay-intercept`'s dev-dependencies](../../../crates/eggreplay-intercept/Cargo.toml)
enables). On `main` the same query names one version.

Shipped profiles still carry `0.2.2` only — `cargo tree -p eggreplay-intercept
--edges normal` and `-p eggreplay-http --features eggress` both name a single
copy — so the fork is in the qualification graph, not in a shipped binary. It
is still a defect, and the kind M013B0 rules out: a CONNECT/proxy policy
regression can pass against `0.3.0` and fail on the path the product ships, or
the reverse, and no lane asserts the copy count.

Required: if Eggress still requires `eggfetch-http-connect ^0.2.2` when #8 is
proposed, the adoption is blocked on an Eggress release that admits `0.3` —
record that as the blocking condition rather than merging the fork. After
adoption, `cargo tree -i eggfetch-http-connect` must name exactly one version
in both the default and the `--all-features` graphs, and the closure record
quotes both.

## Track D — the declared-revision table

The manifest has 14 exactly-pinned entries and one caret range. The table lists
six of the fourteen:

| Root `Cargo.toml` | Pin | In the table |
|---|---|---|
| `tokio-tungstenite` | `=0.30.0` | no |
| `eggserve-primitives` | `=0.2.2` | yes |
| `eggserve-server` | `=0.4.0` | yes |
| `eggress-outbound` | `=1.0.11` | yes |
| `eggnet-tls` | `=0.2.0` | yes |
| `eggserve-core` | `=0.4.0` | yes |
| `rustls` | `=0.23.46` | no |
| `tokio-rustls` | `=0.26.2` | no |
| `rcgen` | `=0.13.2` | yes |
| `tonic` | `=0.14.6` | no |
| `tonic-prost` | `=0.14.6` | no |
| `prost` | `=0.14.4` | no |
| `prost-types` | `=0.14.4` | no |
| `tower` | `=0.5.3` | no |
| `eggfetch-core` | `0.2.2` (caret) | yes, marked caret |

Either enumerate every exactly-pinned artifact and mark which the bump rule
covers, or state the rule's domain precisely. The section must not read as
complete while omitting eight entries; that is the class of error
[`.skills/documentation.md`](../../../.skills/documentation.md) records for
"pins every artifact exactly".

## Track E — intake exclusion

[`.github/dependabot.yml`](../../../.github/dependabot.yml) says grouping must
not "move a transport pin without a plan", but every declared revision is
patch-bumpable, so the group moves them anyway. Add `exclude-patterns` for the
declared revisions so those bumps arrive as individual pull requests and the
group keeps ordinary patches only.

That this is not theoretical is observed: the group pull request has been closed
and regenerated twice without merging — #5 (closed 2026-11-26), #10 (closed
2026-12-10T03:35:10Z), #11 (opened 2026-12-10T03:35:41Z). Prefer
`exclude-patterns` over disabling the group, because one reviewable patch diff
per week is still worth having.

## Required evidence

| Claim | Evidence |
|---|---|
| each bump is justified | the upstream release note per artifact, in the change description |
| the provider decision is deliberate | the selected provider named, its consequence in the CA-trust doc, and a test that intercepts |
| the graph did not widen | the two tree diffs and both boundary lanes |
| the table matches the manifest | a checked comparison, not a reading |
| the exclusion is effective | the next Dependabot cycle produces no grouped transport bump, or a dry run does |
| the queue is discharged | #8 and #11 merged or closed with pointers |

## Verification

The supported gate, plus:

```sh
cargo deny check advisories bans licenses sources
cargo tree --workspace -e normal
cargo tree -e normal -p eggreplay-http
```

Hosted lanes required: `verify` on all four jobs, because the deprecation is
toolchain- and platform-sensitive; `dependency-boundary`; `protocol-boundary`;
`interception` on Ubuntu, macOS, and Windows; and `dependency-policy`.

## Acceptance

M022D may be marked implemented when the in-scope revisions are at their
proposed pins, the provider decision is recorded and tested, the table matches
the manifest, the intake exclusion is in place, and every lane above is green on
one revision. It closes with a record naming the qualifying revision, the run
URLs, and the per-artifact upstream reference.

## Non-goals

- No capability change: a bump is not a grant of HTTP/2, gRPC, or SSH.
- No HTTP/3 work.
- No broad lockfile refresh.
- No new advisory exception; the existing four are not re-reviewed here beyond
  the reachability check in Track C.
- No `#[allow(deprecated)]`.
