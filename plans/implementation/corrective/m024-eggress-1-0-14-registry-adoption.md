# M024: published Eggress 1.0.14 adoption

Status: implemented, qualification pending.

## Scope

Move the root declared `eggress-outbound` pin from `=1.0.12` to `=1.0.14`
using the published crates.io family. Preserve `default-features = false`,
`pproxy-compat` only, the existing EggFetch constraint and resolution
(`0.2.2`), and all other declared dependency pins. The migration does not
activate SSH, QUIC, experimental PQC profiles, listeners, interception,
or additional transport defaults. Product source and routing/verification
semantics are unchanged in this dependency-only migration.

## Resolution and security boundary

Generate the lock with Rust 1.89 Cargo using
`cargo update -p eggress-outbound --precise 1.0.14`. All twelve resolved
Eggress crates move coherently. The optional, currently inactive SSH lockfile
closure moves `russh` from 0.62.7 to 0.65.4, `rsa` from 0.10.0-rc.18 to 0.10.0,
and related resolver-required packages. The public RustSec advisory records
[RUSTSEC-2026-0492](https://rustsec.org/advisories/RUSTSEC-2026-0492.html),
[RUSTSEC-2026-0495](https://rustsec.org/advisories/RUSTSEC-2026-0495.html), and
[RUSTSEC-2023-0071](https://rustsec.org/advisories/RUSTSEC-2023-0071.html)
list patched floors 0.63.1, 0.65.0, and 0.10.0 respectively. Remove those
three historical ignores, not the remaining unrelated `chrono` exception.
The advisory gate must remain green without adding an exception; SSH remains
unreachable in product graphs.

The targeted update retains the pre-existing inactive P-521 dependency at
0.14.0, below the patched floor in
[RUSTSEC-2026-0662](https://rustsec.org/advisories/RUSTSEC-2026-0662.html).
Match the upstream release's repaired signing-closure floor with
`cargo update -p p521@0.14.0 --precise 0.14.1`. This resolves exactly three
version changes: `p521 0.14.1`, `ecdsa 0.17.1`, and `elliptic-curve 0.14.3`.
The SSH path remains lock-only, so this is a dependency-hygiene measure, not
evidence of vulnerable signing use or an expanded feature profile.
Preserve the baseline `tempfile 3.27.0` lock edge to `getrandom 0.4.3`:
the precise P-521 resolver pass selected the alternative `0.3.4` edge for
the unchanged tempfile artifact. The existing compatible choice is restored
to avoid unrelated product-graph drift; the exact locked native gates must
validate this reconciliation.

The published release is not itself a claim that EggReplay supports a new
PQC, H3, SSH or CNSA profile. Any such support belongs in separate bounded
qualification against the actual feature graph.

## Required qualification

- Declared-revision guard checks both prior/new pins and the release table.
- Locked Rust fmt/check/Clippy/full tests (including MSRV), native platform
  matrix, and all dependency/protocol/feature-profile boundary gates.
- Existing local synthetic route/record/replay/interception tests, without
  external peer traffic or real credentials; wheel and ABI checks as existing.
- `dependency-policy` (advisories, bans, licenses, sources) passes unchanged
  thresholds with obsolete ignores removed.

Do not close this milestone until the exact candidate passes its hosted gates;
record actual per-suite counts and qualifying revision in the closure then.
