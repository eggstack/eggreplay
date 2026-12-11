# M022A — Advisory and Yank Baseline

Status: implemented
Depends on: none

## Objective

Restore a green `dependency-policy` on `main` by resolving `url` to a release
that clears the published advisory and by replacing the yanked resolutions with
compatible non-yanked releases, without moving a declared revision and without
adding an advisory exception.

## Why this is the critical path

`main` failed this job on every run from 2026-11-23 onward, and the failures
are external to the tree: a published advisory against `url 2.5.8`, and yanked
releases selected into [`Cargo.lock`](../../../Cargo.lock). Because
[`deny.toml`](../../../deny.toml) denies yanked crates on purpose, both are
correct refusals rather than noise.

The release process requires this check for a qualifying revision, so while it
is red the whole queue is blocked by a failure no pull request introduced —
including the two that read `CLEAN` only because their checks last ran on
2026-11-19.

## Scope

- **`url`.** Resolve to the first release that clears the `Url::origin()`
  stack-overflow advisory. The root requirement is already a caret range
  (`url = { version = "2", features = ["serde"] }`,
  [`Cargo.toml`](../../../Cargo.toml) line 60), so this is a lockfile change
  and not a manifest edit. `2.5.9` is the release observed to clear it in #11's
  lock; confirm against a refreshed advisory database at implementation time
  rather than trusting this plan.
- **`serde_json`.** Three advisories published after this plan was written —
  `RUSTSEC-2026-0649`, `-0650`, and `-0659` — fail the same job against
  `serde_json 1.0.151`. The requirement is again a caret range
  (`serde_json = "1"`), so it is a lockfile change; resolve to a release that
  clears all three. This is the advisory database moving rather than the tree
  changing: the cause table above is a snapshot, and a refreshed database is
  the authority.
- **Yanked resolutions.** Replace each with the highest compatible, non-yanked
  release. Observed at 2026-12-10: `pin-project-lite 0.2.17`, `serde 1.0.229`,
  `serde_core 1.0.229`, `serde_derive 1.0.229`. Do not record a target
  version — the requirement is "not yanked", and the yank set moves.
- **Targeted only.** Reject a broad lockfile refresh that happens to clear the
  gate, as M020 rejected the 93-package dry run.
- **Supersede #11's policy half.** #11 carries the `url` bump that this plan
  lands. Close #11 with a pointer to this plan and to M022D, rather than
  merging a group pull request to obtain one lockfile change.

## Explicit non-scope

| Item | Why not here |
|---|---|
| any declared revision | `tokio-tungstenite`, `eggserve-primitives`, `eggserve-server`, `eggress-outbound`, `eggnet-tls`, `eggserve-core`, `rustls`, `tokio-rustls`, `rcgen`, `tonic`, `tonic-prost`, `prost`, `prost-types`, and `tower` are exactly pinned and belong to M022D or M022E |
| `eggfetch-core` | caret range held by the lockfile; a 0.2 → 0.3 move is a transport change (M022D) |
| new `deny.toml` exceptions | an ignore entry would hide the finding instead of resolving it |
| source changes | none expected; a source change means this was not a baseline |

## Required evidence

| Claim | Evidence |
|---|---|
| the advisory is cleared | `cargo deny check advisories` reports no vulnerability for `url`, and the hosted `dependency-policy` log contains no `error[vulnerability]` |
| no yanked crate remains | no `error[yanked]` in the same log |
| nothing else moved | a reviewed lockfile diff limited to the named packages, with the added and removed package list stated |
| the transport graph is unchanged | `cargo tree --workspace -e normal` before and after |
| the boundary lanes are unaffected | `dependency-boundary` and `protocol-boundary` green on the landing revision |

## Verification

The supported gate, from [`AGENTS.md`](../../../AGENTS.md):

```sh
cargo fmt --all -- --check \
  && cargo check --workspace --all-targets --all-features --locked \
  && cargo clippy --workspace --all-targets --all-features --locked -- -D warnings \
  && cargo test --workspace --all-features --locked --no-fail-fast
```

Plus `cargo deny check advisories bans licenses sources`, `cargo audit` as a
second opinion over the whole lockfile, `git diff --check`, and a lockfile diff
review.

## Acceptance

M022A may be marked implemented when `main`'s `dependency-policy` is green with
no added exception, no yanked crate remains, and the lockfile diff is confined
to the packages named above. It closes with a record under
[`plans/closure/`](../../closure/README.md) naming the landing revision and
the hosted run.
