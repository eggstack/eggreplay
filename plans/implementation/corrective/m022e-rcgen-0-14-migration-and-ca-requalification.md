# M022E — rcgen 0.14 Migration and CA Re-qualification

Status: implemented
Depends on: M022D

## Objective

Migrate interception's certificate generation from `rcgen =0.13.2` to
`rcgen =0.14.10` and re-qualify the CA lifecycle — or record a deferral with an owner and a removal
condition, and close #7 on that decision.

## Why this is not a dependency bump

`rcgen` is a declared revision ("rcgen (interception only) `=0.13.2`") in
[`docs/release-process.md`](../../../docs/release-process.md), so the bump
needs a plan. #7 also does not compile, which settles that it cannot be merged
as it stands:

| Error | Site | Cause |
|---|---|---|
| `E0603`, `Ia5String` is private | [`crates/eggreplay-intercept/src/leaf.rs`](../../../crates/eggreplay-intercept/src/leaf.rs) line 360 | re-exported through `rcgen::string` |
| `E0599`, no `from_ca_cert_der` | [`crates/eggreplay-intercept/src/ca.rs`](../../../crates/eggreplay-intercept/src/ca.rs) line 425 | removed from `CertificateParams` |
| `E0061`, `signed_by` takes 2 arguments | `leaf.rs` line 384 | now takes an issuer rather than cert plus key |
| `E0609`, no `key_pair` | [`crates/eggreplay-http/tests/h2_inbound_serving.rs`](../../../crates/eggreplay-http/tests/h2_inbound_serving.rs) line 105 | `CertifiedKey` exposes `signing_key` |

Observed in hosted runs `44537286440` and `44537272752`. The first three are in
the CA and leaf path — rebuilding a CA from DER and signing a leaf with it.
A migration that compiles is not a migration that is qualified.

## Scope

- Rebuild a CA's parameters from its DER without changing what the exported CA
  means.
- Sign a leaf against an issuer, keeping the chain verifiable against the CA.
- Re-express the DNS name under the moved string type.
- Follow the `CertifiedKey` accessor change in the H2 test harness.
- Re-qualify CA initialize, import, inspect, export, and rotate, then leaf
  issuance, then one HTTPS MITM record and replay under H1.

## Required evidence

| Claim | Evidence |
|---|---|
| CA import is faithful | import a CA, export it, and compare the distributable form |
| issuance still chains | initialize → leaf for a host → verify the leaf against the CA |
| rotation still works | rotate, then the old CA is refused and the new one issues |
| MITM still records | one HTTPS MITM record and replay round trip under H1 |
| boundaries hold | `interception` on Ubuntu, macOS, and Windows; `dependency-boundary` |
| docs agree | [`docs/interception-threat-model.md`](../../../docs/interception-threat-model.md) and [`docs/interception-ca-trust.md`](../../../docs/interception-ca-trust.md) re-read; no support-matrix row expands |

If existing coverage is thin on any of the first three rows, the round trip is
added as a fixture rather than asserted by inspection.

## Outcome

Migrated to `rcgen =0.14.10` rather than deferred. The shape of the migration
was not the one this plan predicted:

- `CertificateParams::from_ca_cert_der` is gone, but
  `Issuer::from_ca_cert_der(&der, key)` both recovers the subject name,
  key-id method, and key usages *and* owns the CA key. `CaAuthority` therefore
  holds an `Issuer` instead of a throwaway self-signed `Certificate` whose
  self-signature was never published, which is what the old comment on that
  field already admitted.
- `signed_by` takes `(public_key, issuer)`; the CA key is no longer
  threaded alongside the issuer.
- `Ia5String` moved to `rcgen::string`, and `CertifiedKey` exposes
  `signing_key` rather than `key_pair`.

`x509-parser` moved 0.16 → 0.18 in the same change. `rcgen`'s
`x509-parser` feature requires 0.18, and leaving the parser at 0.16 would put
two copies of that seam in the `--all-features` graph.
`cargo tree -i x509-parser` now names `0.18.1` only.

Re-qualified: import, export, issuance, cross-CA refusal, and rotation.
Rotation had no cross-verification coverage, so
`rotation_issues_under_the_new_identity_and_not_the_old` asserts that the
rotated identity issues leaves the old identity refuses, that the reverse
holds, and that the old directory stays openable. The support matrix is
unchanged: no protocol, ALPN default, or tier moved.

## Deferral option

If the migration is not justified now, the deferral is recorded the way
[`deny.toml`](../../../deny.toml) records adapter exceptions: package, version,
owner, and the condition that removes it — here, in `docs/release-process.md`
and this registry — and #7 is closed with a pointer to that record. "Dependabot
keeps it open" is not a deferral record.

## Non-goals

- No change to CA lifecycle semantics, no new trust behaviour, no new algorithm.
- No expansion of the interception support matrix.
- No HTTP/2 or multiprotocol interception; the crate stays H1-only, per
  [`.skills/interception.md`](../../../.skills/interception.md).
- No `rcgen` fork, patch, or vendored copy.

## Acceptance

M022E may be marked implemented when either the migration is green with the
evidence above, or a deferral is recorded with an owner and a removal condition;
and #7 is closed with a pointer to whichever outcome was chosen. The interception
support matrix is unchanged either way.
