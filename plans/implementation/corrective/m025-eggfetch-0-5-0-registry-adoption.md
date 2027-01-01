# M025: published EggFetch 0.5.0 adoption

Status: implemented, hosted qualification pending.

The approved M024 dependency is already on main; this independent intake
permits M024's implemented-but-not-closed planning state without changing
its historical closure record.

## Scope

Move the declared `eggfetch-core` caret constraint from `0.2.2` to
`0.5.0`, resolved to the published crates.io version 0.5.0. Keep
`default-features = false` and the existing exact feature recipe
`native-http1`, `high-level-url`, `tls-rustls`, `tls-native-roots`.
Leave optional outbound H2 and dev-only proxy feature edges unchanged.
No new HTTP/3, redirect following, logical retries, TLS provider,
classical/PQC profile, native roots or route fallback choices are enabled.
Product source and interception authority remain unchanged.

The prior M022D deferral was tied to the old CONNECT parser release
constraint. Cargo now resolves `eggfetch-http-connect` 0.5.0 for the new
client alongside the existing independent 0.2.2 parser for
`eggress-protocol-http` 1.0.14. Do not force unification, override the
Eggress parser, or claim the earlier dependency's behavior is upgraded.

## Resolution evidence

Disposable rehearsal branch `520b32b8d5f34553ac16b9278cca592fb4eb6374`,
exact baseline `61c1ca3e826871e14cb3753078356c3cd12e1e97`, hosted run
`53096858923`, job `164420689152` (Rust/Cargo 1.89.0):
after the one manifest replacement, `cargo update -p eggfetch-core@0.2.2
--precise 0.5.0` resolved the complete lock. The recorded lock SHA-256 is
`3b16172abd94e9051f143fe57e4392d9cd6a89b5fee2de9e0b62443833020ce8`.
Core registry checksum:
`9b7cbb546e1b770b76e5ee35f84ae502596741d018fecc4cd85efa4a6f5bfe00`.
CONNECT 0.5.0 registry checksum:
`f5cdde2a3a9eeb0a785e82e56a32d35cf02815b8418914601f4a0579804a3e19`.
The exact reconstructed lock matches the recorded digest. Apart from the
core revision, new CONNECT 0.5.0 and disambiguation of the existing
Eggress CONNECT 0.2.2 edge, no package or dependency edge changes.

The rehearsal compiled ordinary direct all-targets, selected H1/H2
Eggress/WebSocket all-targets, and interception all-targets. Native direct
dependency graph excluded QUIC/H3, EggServe Core/Static and AWS-LC.

Ten individually selected real synthetic loopback tests each passed
one test, zero failed and zero ignored: direct/routed 101 ownership and
leading bytes, dead route without fallback, unknown-length chunked body,
TLS-to-plaintext refusal; explicit proxy EggFetch interoperation,
untrusted origin CA and wrong-hostname refusal, routed logical SNI/Host
preservation, and dead MITM route with no direct fallback. These are
controlled entry-point witnesses, not a new public protocol or trust claim.

## Required qualification

- Exact branch locked Rust fmt/check/Clippy/full tests, MSRV and native
  platform matrix, feature and protocol boundary lanes, declared revision
  gate, Python wheel/ABI and dependency policy unchanged.
- Preserve actual H1/default behavior, optional H2, caller CA/native roots,
  redaction, non-replayable semantics and fail-closed route failures.
- No public traffic or real credentials in the migration rehearsal.
  No release or new security/compliance claim.

Do not close this milestone before the exact branch passes the hosted
gates and the corresponding closure record is written.
