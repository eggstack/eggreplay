# M022E — rcgen 0.14 Migration and CA Requalification

Recorded 2026-12-11. Implemented and closed on the merge of #13.

## Qualifying revision

`74279e73828d551975aa7ec8dd1ab342d2825f7a` — the merge commit of
`fix/m022d-declared-revisions` (PR #13) into `main`, whose tree is the verified
pull request head `742452560fd73fd05b586a3d6690e1e267d2faf6`
(`feaa04b08babe8414af02239e36a3ee9a6faff6f`). The migration landed in commit
`8ceb237`.

## What moved

| Artifact | From | To | Upstream reference |
|---|---:|---:|---|
| `rcgen` | `=0.13.2` | `=0.14.10` | [`v0.14.10`](https://github.com/rustls/rcgen/releases/tag/v0.14.10) |
| `x509-parser` | `0.16` | `0.18.1` | [`v0.18.1`](https://github.com/rusticata/x509-parser/releases/tag/v0.18.1) |

`x509-parser` moved because rcgen 0.14's `x509-parser` feature requires `^0.18`
(verified in the published manifest). Leaving the parser at 0.16 would have put
two copies of that seam in the `--all-features` graph.

## API migration

`rcgen` 0.14 is a breaking release, not a rename:

- `CertificateParams::from_ca_cert_der` plus a throwaway self-signed certificate
  becomes `Issuer::from_ca_cert_der`;
- `CaAuthority` holds `Issuer<'static, KeyPair>` instead of threading the CA key
  alongside the parameters, and `signing_keys()` returns only the issuer;
- `signed_by` takes `(public_key, issuer)`;
- `Ia5String` moved to `rcgen::string`;
- `CertifiedKey` exposes `signing_key` rather than `key_pair`.

The parser was not hand-rolled to avoid the bump: `KeyIdMethod::from_x509`
decides authority key identifiers, and re-implementing it is security-relevant
duplication of an upstream decision.

## Re-qualification

- `interception (ubuntu-latest)` job `150137310789` ran both interception
  commands — eighteen suites, all green, no failures — and the lane is green on
  macOS and Windows as well.
- `verify (ubuntu-latest, stable)` job `150137405541`: 35 suites, 596 passed,
  0 failed. M022A recorded 595 over the same suite count at the same tree shape;
  the added test is this milestone's.
- New coverage: `rotation_issues_under_the_new_identity_and_not_the_old`
  (`crates/eggreplay-intercept/src/leaf.rs:625`) asserts that the rotated
  identity issues leaves the old identity refuses, that the reverse holds, and
  that the old directory stays openable. Rotation had no cross-verification
  coverage before this migration.
- Import, export, issuance, and cross-CA refusal are covered by the existing
  substrate, CA, and leaf suites, which is what "re-qualified" means here: the
  same assertions were re-earned against a new certificate generator rather
  than assumed to hold.

The interception support matrix is unchanged. No protocol, ALPN default, tier,
or feature moved, and `eggreplay-intercept` remains an H1-only leaf that no
product crate depends on.

## #7

Dependabot closed #7 (`rcgen` 0.13.2 → 0.14.10) as superseded by #15 once this
landed; a comment on #7 records the migration and points here. #15
(`0.14.10` → `0.14.12`) is the live proposal and needs its own plan: `rcgen` is
a declared revision, so its bump fails `declared-revisions` when no plan under
`plans/implementation/` names the artifact and both pins.

## Seam copies

`cargo tree -i rcgen --workspace --all-features --edges normal` names `0.14.10`
only, and `cargo tree -i x509-parser` names `0.18.1` only. No rcgen fork, patch,
or vendored copy exists.

## Deviations

- The migration also moved `x509-parser` 0.16 → 0.18, which the plan's scope
  table did not name. It is required by rcgen 0.14's feature set, and the
  alternative was a second copy of the parser seam or a hand-written
  replacement for `KeyIdMethod::from_x509`. The outcome section of
  [`m022e-rcgen-0-14-migration-and-ca-requalification.md`](../implementation/corrective/m022e-rcgen-0-14-migration-and-ca-requalification.md)
  records it.
- The plan's acceptance allowed either the migration or a recorded deferral.
  The migration was taken, so the deferral option is unused rather than
  rejected.

## Known limitations

- `rcgen` stays at the revision #7 proposed (`0.14.10`) rather than the newest
  patch. A later patch is a new plan-and-closure; the pin is exact, and the
  guard fails an unplanned move.
- The migration changes how the CA is loaded and signs, not what the CA means.
  Existing operator trust stores do not need to be touched by this record; a
  CA created before the migration remains usable because the serialized
  identity is unchanged.
