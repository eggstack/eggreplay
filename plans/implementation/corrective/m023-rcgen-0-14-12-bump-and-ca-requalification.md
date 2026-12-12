# M023 — rcgen 0.14.12 Bump and CA Re-qualification

Status: closed
Depends on: M022E (closed)

## Objective

Move the declared revision `rcgen` from `=0.14.10` to `=0.14.12` (pull request
#15) without changing what interception issues or trusts, and re-qualify the CA
lifecycle against the upstream default that changed underneath it.

## Why this is not a dependency bump

`rcgen` is a declared revision — "`rcgen` | `=0.14.10` | interception only" in
[`docs/release-process.md`](../../../docs/release-process.md) — and is pinned
**exactly** in the root `Cargo.toml`. The release process is explicit that the
pin form does not decide whether a bump needs a plan: "an exactly-pinned entry
moves as a patch bump, and a caret range resolves without moving the manifest,
so the plan names the resolved version either way."

It also cannot be merged as it stands. #15's branch was opened against the
pre-#6, pre-#9 tree, so its `Cargo.lock` would revert `pyo3 0.29.3` to
`0.29.2` and `uuid 1.29.3` to `1.26.1`. And the bump itself breaks CA
creation at runtime — see the reproduction below.

## What changed upstream

| Release | Date | Change |
|---|---|---|
| `v0.14.11` | 2026-12-04 | `KeyPair::generate()` switches from `PKCS_ECDSA_P256_SHA256` to `PKCS_ECDSA_P384_SHA384` |
| `v0.14.12` | 2026-12-07 | ML-DSA PKCS#8 key import, on the `aws_lc_rs` backend |

The second is inert here: the workspace takes `rcgen` with `default-features =
false` and `features = ["ring", "pem", "x509-parser"]`, and the ML-DSA path is
`aws_lc_rs`-gated, so it is not compiled and no new dependency enters the graph.

The first is not inert. `rcgen::KeyPair::generate()` is the default, and
interception uses it for both the CA key and the leaf key.

## Reproduction

Observed on `a301819` with the pin moved to `=0.14.12` and nothing else changed:

```text
$ cargo test -p eggreplay-intercept --all-features --no-fail-fast
test result: FAILED. 58 passed; 7 failed          # lib
test result: FAILED. 23 passed; 0 failed ...       # ca_leaf, curl_interop, hardening, mitm
error: 5 targets failed
```

21 tests fail with `CaError::UnsupportedAlgorithm`, and the CLI shows the
operator-facing shape:

```text
$ eggreplay ca init --dir ca-new
configuration: unsupported CA algorithm (ECDSA P-256 with SHA-256 is required).
import a self-signed ECDSA P-256 root CA with keyCertSign usage
```

The cause is three sites that pin the algorithm to P-256:

| Site | Check |
|---|---|
| [`ca.rs`](../../../crates/eggreplay-intercept/src/ca.rs) `CaAuthority::create_new` | `key_pair.algorithm() != &rcgen::PKCS_ECDSA_P256_SHA256` → `CaError::UnsupportedAlgorithm` |
| [`ca.rs`](../../../crates/eggreplay-intercept/src/ca.rs) `rcgen_key_pair` (import) | the same check on the parsed key |
| [`ca.rs`](../../../crates/eggreplay-intercept/src/ca.rs) `parse_and_validate_ca` | `cert.signature_algorithm.algorithm != OID_SIG_ECDSA_WITH_SHA256` |

The interception CA trust policy is ECDSA P-256 with SHA-256 end to end: the
key curve, the CA's self-signature, and the CA that signs every leaf. rcgen
0.14.11 moved the default under that policy, so the policy now refuses
everything the product itself generates.

A second-order effect matters too. `parse_and_validate_ca` tests the signature
algorithm *before* it tests `is_ca`, so a fixture that is no longer P-256 is
rejected with `UnsupportedAlgorithm` where the test expected `NotCa`,
`MissingKeyCertSign`, `Expired`, or `NotYetValid`. Seven of the 21 failures are
policy-precedence assertions that changed their reason, not their verdict.

## Compatibility of CAs that already exist

Proven on `a301819`, same tree, no source change:

| Operation | Result under `=0.14.12` |
|---|---|
| import a CA created under `=0.14.10` (P-256 key, PKCS#8 PEM) | `ca-import: ok` |
| inspect that imported CA | `ca-inspect: ok` |
| create a new CA | fails closed, `unsupported CA algorithm` |

The reason the import path survives is that the algorithm is recovered from the
**key bytes**, not from the default: `KeyPair::from_pem` parses the PKCS#8
block and reports `PKCS_ECDSA_P256_SHA256` for a P-256 key regardless of which
version wrote it. So an operator's existing CA keeps working; only *new* CAs
are affected.

## Track A — pin the algorithm (recommended)

Keep the identity exactly as it is today and take the upstream fix for what it
is: three call sites stop inheriting a moving default.

| Site | Change |
|---|---|
| [`ca.rs`](../../../crates/eggreplay-intercept/src/ca.rs) `CaAuthority::create_new` | `KeyPair::generate()` → `KeyPair::generate_for(&rcgen::PKCS_ECDSA_P256_SHA256)` |
| [`ca.rs`](../../../crates/eggreplay-intercept/src/ca.rs) test fixture key | the same, so the policy-precedence assertions still test precedence |
| [`leaf.rs`](../../../crates/eggreplay-intercept/src/leaf.rs) `LeafIssuer::issue` | the same, so the issued leaf stays P-256 |

Verified on `a301819` with all three applied and `rcgen =0.14.12`:

- `cargo test -p eggreplay-intercept --all-features --no-fail-fast` — 11 targets,
  0 failed;
- `cargo fmt --all -- --check`, `cargo check --workspace --all-targets
  --all-features`, `cargo clippy --workspace --all-targets --all-features --
  -D warnings` — clean;
- `cargo test --workspace --all-features` — green, with one caveat recorded
  below.

### The leaf pin is a judgement, not a necessity

With only the CA pinned and the leaf left on the new P-384 default, the whole
interception suite is also green. That is not an accident: `rcgen` takes the
certificate's signature algorithm from the **issuer** and the subject public key
from the **subject**, so a P-384 leaf signed by a P-256 CA is a valid
ECDSA-with-SHA256 signature, and the real TLS verifier accepts it.

It is still pinned, because a patch release should not silently change what the
product issues. Leaving the leaf unpinned would move every issued leaf from a
P-256 key to a P-384 key — a stronger one, but a different identity, with a
larger handshake and a different key on the wire, arrived at by a dependency
bump rather than by a decision. M022E made "no change to CA lifecycle
semantics, no new trust behaviour, no new algorithm" a non-goal, and this plan
keeps that.

## Track B — adopt P-384 (deferred)

Adopting the new default deliberately is defensible: P-384 is a stronger curve
and the upstream change exists because the maintainers prefer it. It is not
this plan's job, because it is a **policy change**, not an intake:

- the interception CA trust policy is ECDSA P-256 with SHA-256 in three places
  plus the operator-facing error text, and all of it would move;
- every CA an operator already holds is P-256, so the two populations would
  coexist and the import path would have to accept both curves — a wider
  acceptance surface than a patch bump should carry;
- the issued leaves would change curve, which is an operator-visible change;
- the interception support matrix and its documentation would need re-reading.

Recorded as deferred, with an owner (maintainers) and a removal condition:
adopt P-384 when a plan exists that moves the CA policy to accept both curves
for import and issues P-384 for new material, re-qualifies the matrix, and
states the operator-visible change. Until then `rcgen` stays pinned at
`=0.14.12` with Track A, and the default does not move.

## Required evidence

| Claim | Evidence |
|---|---|
| the bump is green | the supported gate in `AGENTS.md`, exit 0 |
| the CA lifecycle is unchanged | import, export, issuance, cross-CA refusal, and rotation re-run; the CA is still P-256 / ECDSA-SHA256 |
| an existing CA still opens | a CA created under `=0.14.10` imports and inspects under `=0.14.12`, asserted by a test rather than by hand |
| the leaf identity is unchanged | the issued leaf's subject key is still P-256; the leaf signature is still ECDSA-with-SHA256 |
| the policy reasons are still distinct | the precedence assertions still see `NotCa`, `MissingKeyCertSign`, `Expired`, and `NotYetValid`, not `UnsupportedAlgorithm` |
| no seam forked | `cargo tree -i rcgen` and `cargo tree -i x509-parser` each name one version in the default and the `--all-features` graph |
| no advisory moved | `cargo deny check advisories bans licenses sources` |
| boundaries hold | `interception` on Ubuntu, macOS, and Windows; `dependency-boundary`; `protocol-boundary` |

The "an existing CA still opens" row needs a fixture, because it is the claim
that cannot be proven by the tests as they stand: every CA in the current
coverage is created by the build under test. The fixture is a CA created under
`=0.14.10`, stored, and imported under `=0.14.12`.

## Disposition of #15

#15 stays open until this plan is implemented, and is not merged as it stands.

- **Rebase** onto the post-M022C `main` (`2a3310d` and later). Dependabot rebases
  on conflict; #15's branch is stale without conflicting, so it does not rebase
  by itself. The same happened to #6, and the rebase was done by hand there.
- **Update the lockfile targeted**, not by Dependabot's grouped refresh:
  `cargo update -p rcgen --precise 0.14.12`. A broad refresh would drag in
  whatever else moved, which is the thing M022F's guard exists to prevent.
- **Audit the diff** before merging: `pyo3` must stay `0.29.3` and `uuid` must
  stay `1.29.3`. #15's current lockfile would revert both.
- **The pin is a declared revision**, so `docs/release-process.md` moves from
  `=0.14.10` to `=0.14.12` in the same change, and the `declared-revisions`
  lane requires a plan naming the artifact and both pins. **This plan is that
  plan**: it names `rcgen`, `=0.14.10`, and `=0.14.12`, which is what the
  guard's `plan_covers` check looks for.

## Known limitations

- `cargo test --workspace --all-features` produced one failure on the
  validated tree — `recording::tests::websocket_relay_records_bidirectional_messages_and_clean_close`
  in `eggreplay-http`. It passes 3/3 in isolation and the suite passes 3/3
  repeated, so it is a load-dependent flake in a crate this change does not
  touch. It is recorded rather than hidden, and it is not in
  `eggreplay-intercept`.
- The leaf pin is a deliberate choice, and a reader may reasonably prefer
  P-384. Track B records what that would take; the decision is not closed
  here.

## Non-goals

- No change to the CA trust policy, no new curve, no new trust behaviour.
- No change to the interception support matrix, no HTTP/2 or multiprotocol
  interception.
- No `rcgen` fork, patch, or vendored copy.
- No broad lockfile refresh, and no other dependency's bump carried along.
- No `#[allow(deprecated)]` and no new advisory exception.

## Acceptance

M023 may be marked implemented when `rcgen` is at `=0.14.12`, the three
algorithm pins are in place, the evidence above is produced on one revision, the
declared-revision table agrees with the manifest, and #15 has been merged on a
post-M022C green run with `pyo3` and `uuid` unmoved. It closes with a record
under [`plans/closure/`](../../closure/README.md) naming the qualifying
revision, the run URLs, the per-suite counts, and the deviations — including
the flake above, if it recurs.
