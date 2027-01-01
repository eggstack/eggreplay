# EggReplay Plan Registry

Status source of truth for implementation handoff.

## Historical v0.1 workstream

| ID | Plan | Status | Depends on | Release gate |
|---|---|---|---|---|
| M001 | `implementation/foundation/001-workspace-and-contracts.md` | closed | — | foundation |
| M002 | `implementation/foundation/002-flow-model-and-store.md` | closed | M001 | foundation |
| M003 | `implementation/recording/003-eggfetch-recording-path.md` | closed | M002 | v0.1 |
| M004 | `implementation/replay/004-eggserve-replay-server.md` | closed | M002 | v0.1 |
| M005 | `implementation/matching/005-matching-consumption-near-miss.md` | closed | M002, M004 | v0.1 |
| M006 | `implementation/regression/006-client-replay-and-diff.md` | closed | M002, M003, M005 | v0.1 |
| M007 | `implementation/integration/007-eggress-routing-and-cli.md` | closed | M003, M004, M006 | v0.1 |
| M008 | `implementation/security/008-v0.1-hardening-and-qualification.md` | closed (historical) | M001–M007 | v0.1 foundation closure |

## Corrective v0.1 workstream

| ID | Plan | Status | Depends on | Gate |
|---|---|---|---|---|
| C001 | `implementation/corrective/c001-lazy-replay-streaming.md` | closed | M001–M008 baseline | v0.1 requalification |
| C002 | `implementation/corrective/c002-concurrent-recording-session.md` | closed | M001–M008 baseline | v0.1 requalification |
| C003 | `implementation/corrective/c003-persistence-redaction-policy.md` | closed | M001–M008 baseline | v0.1 requalification |
| C004 | `implementation/corrective/c004-cli-eggress-contracts.md` | closed | M001–M008 baseline | v0.1 requalification |
| C005 | `implementation/corrective/c005-v0.1-requalification.md` | closed | C001–C004 | local qualification |
| C006 | `implementation/corrective/c006-windows-hosted-ci-qualification.md` | closed | C001–C005 | v0.1 hosted qualification |

v0.1 hosted qualification is closed. Qualifying implementation:
`9b9cc9552c8d1fdee8a64907a666ec2796c2f5d3`, Actions run
`35774531684`.

## Forward implementation queue

ADR 0005 owns versioned session extensions, ADR 0006 owns WebSocket semantic
conversation storage/matching, ADR 0007 owns the Python binding/runtime
boundary, and ADR 0008 owns interception security/transport ownership.

| ID | Plan | Status | Depends on | Primary result |
|---|---|---|---|---|
| M009 | `implementation/stateful/009-stateful-dynamic-replay.md` | closed | C006 | record modes, scenarios, deterministic templates |
| M010 | `implementation/streaming/010-streaming-timing-and-sse.md` | closed | M009 | stream events, timing, SSE |
| M010-C1 | `implementation/streaming/010c-stream-extension-and-regression-corrective.md` | closed | M010 implementation | extension contract + candidate stream regression closure |
| M011 | `implementation/websocket/011-websocket-semantic-record-replay.md` | closed | M010 + M010-C1 | WebSocket milestone umbrella |
| M011A | `implementation/websocket/011a-transport-dependency-and-upgrade-preflight.md` | closed | M010 + M010-C1 | dependency/upgrade substrate qualification |
| M011B | `implementation/websocket/011b-semantic-model-store-and-codec.md` | closed | M011A | semantic/store/codec authority |
| M011C | `implementation/websocket/011c-recording-gateway.md` | closed | M011B | recording gateway |
| M011D | `implementation/websocket/011d-offline-replay.md` | closed | M011C | deterministic offline replay |
| M011E | `implementation/websocket/011e-candidate-regression-cli-and-diff.md` | closed | M011D | regression/report/CLI/diff |
| M011F | `implementation/websocket/011f-hardening-qualification-and-closure.md` | closed | M011E | hardening + M011 closure |
| M012 | `implementation/python/012-python-pytest-ecosystem.md` | closed | M011 closure | Python/pytest milestone umbrella |
| M012A | `implementation/python/012a-toolchain-package-and-abi-preflight.md` | closed | M011 closure | Python toolchain/package/ABI substrate |
| M012B | `implementation/python/012b-fixture-report-and-data-bindings.md` | closed | M012A | fixture/report/data bindings |
| M012C | `implementation/python/012c-async-lifecycle-and-network-bindings.md` | closed | M012B | async/sync lifecycle + network operations |
| M012D | `implementation/python/012d-pytest-vcr-and-parallel-safety.md` | closed | M012C | pytest/VCR + parallel mutation safety |
| M012E | `implementation/python/012e-wheel-stubs-and-distribution-qualification.md` | closed | M012D | wheels, typing, clean install |
| M012F | `implementation/python/012f-hardening-hosted-qualification-and-closure.md` | closed | M012E | hardening + M012 closure |
| M013 | `implementation/interception/013-explicit-proxy-and-optional-mitm.md` | **closed** | M012 closure | interception milestone umbrella |
| M013A | `implementation/interception/013a-substrate-dependency-and-threat-preflight.md` | closed | M012 closure | dependency/TLS/route substrate + threat model |
| M013B0 | `implementation/interception/013b0-eggserve-0-3-adoption-and-absolute-form-qualification.md` | **closed** | M013A + published EggServe Plan-286 artifacts | EggServe 0.3 adoption + absolute-form qualification |
| M013B | `implementation/interception/013b-explicit-http-proxy-and-connect-policy.md` | **closed** | M013B0 | HTTP proxy + CONNECT deny/tunnel |
| M013C | `implementation/interception/013c-ca-lifecycle-and-leaf-issuance.md` | **closed** | M013B | CA/key lifecycle + leaf issuance |
| M013D | `implementation/interception/013d-https-mitm-http1-recording.md` | **closed** | M013C | HTTPS MITM H1 recording |
| M013E | `implementation/interception/013e-cli-policy-and-operator-experience.md` | **closed** | M013D | CLI/policy/operator surface |
| M013F | `implementation/interception/013f-hardening-qualification-and-closure.md` | **closed** | M013E | hardening + M013 closure |
| M014 | `implementation/compatibility/014-compatibility-program.md` | closed | M013 closure | umbrella compatibility stage |
| M014-R1 | `implementation/compatibility/014r1-planning-and-documentation-reconciliation.md` | closed | M013 closure | planning/status truth-source reconciliation |
| M014A | `implementation/compatibility/014a-har-and-migration.md` | closed | M013 closure, M014-R1 (closed) | HAR + migration |
| M014B | `implementation/compatibility/014b-http2-qualification.md` | closed | M013 closure, M010, M014-R1 (closed) | H2 qualification |
| M014C | `implementation/compatibility/014c-http3-feasibility-and-qualification.md` | closed | M014B (closed) | H3 architecture/support decision |
| M014D | `implementation/compatibility/014d-grpc-and-fault-polish.md` | closed | M014B (closed), M010 (closed) | gRPC view + bounded faults |
| M014-C1 | `implementation/corrective/m014c1-post-m014-closure-and-websocket-finalization.md` | closed | M014 closure | closure truth + deterministic WebSocket finalization |
| M014-C2 | `implementation/corrective/m014c2-websocket-finalization-qualification-and-closure-reconciliation.md` | closed | M014-C1 implementation (`b188c552`) | hosted qualification + closure reconciliation |
| M014-R2 | `implementation/corrective/m014r2-post-c2-documentation-reconciliation.md` | closed | M014-C2 closure (`cbc9257`) | final documentation/status reconciliation |
| M015 | `implementation/protocols/015-bidirectional-http2-and-transport-baseline.md` | closed | M014-R2, M014B, M014D | Stage 11 umbrella |
| M015A | `implementation/protocols/015a-published-dependency-and-h2-boundary-preflight.md` | closed | M014-R2, M014B | published dependency refresh + H2 ownership gate |
| M015B | `implementation/protocols/015b-inbound-http2-gateway-and-replay.md` | closed | M015A | inbound H2 gateway/replay |
| M015C | `implementation/protocols/015c-http2-end-to-end-semantic-and-regression-qualification.md` | closed | M015B, M010, M014B | end-to-end H2 semantic/regression qualification |
| M015D | `implementation/protocols/015d-grpc-over-http2-integration-qualification.md` | closed | M015C (closed), M014D (closed) | real gRPC-over-H2 qualification |
| M015E | `implementation/protocols/015e-h2-hardening-hosted-qualification-and-closure.md` | closed | M015A–M015D (all closed) | hardening + hosted Stage 11 closure |
| M016 | `implementation/corrective/m016-post-m015-corrective.md` | closed | M015E (closed), M015D (closed) | bounded outbound timeout, route error attribution, WebSocket shutdown race |
| M017 | `implementation/corrective/m017-unterminated-bidi-grpc.md` | closed | M016 closure, M015D closure | un-terminated bidirectional gRPC: classified body errors, pinned replay contract |
| M018 | `implementation/corrective/m018-candidate-error-attribution-and-h2-body-diagnostics.md` | closed | M017 closure | shared error table; 413 for a declared oversized body; retired the mis-measured H2 header-list limitation |
| M019 | `implementation/corrective/m019-comparison-authority.md` | closed | M018 (closed) | comparison authority: `date` normalization with a visible suppression, `TimingAssertion` wired to CLI and Python, request-direction stream comparison resolved by removal, gRPC decision, `curl_interop` record |
| M020 | `implementation/corrective/m020-dependency-advisory-remediation.md` | implemented | M019 (closed) | patched advisory dependencies; full locked local gate passed; optional SSH advisories remain dispositioned pending upstream fix |

### Current execution gate

M024 is implemented pending ordinary hosted qualification: the declared
`eggress-outbound` pin and coordinated lock closure move to released 1.0.14;
no route feature or other declared pin changes. The three obsolete lock-only
SSH advisory exceptions are removed. See the M024 plan below.

M011 and M011A–M011F are closed. The qualifying WebSocket run is
`35880303725` on `63d9e6c`; Linux stable, Linux Rust 1.89, and macOS ran
132 tests, while Windows ran 130 because two symlink-construction tests are
Unix-only.

M012A is closed on qualifying revision `4dd280e` with hosted run
`35953277189`. M012B is closed on qualifying revision `486de4b` with hosted
run `35956198913`. M012C is closed on qualifying revision `9c71c36` with hosted run
`35959113753`; that run also supplies corrected lifetime/symlink coverage for
M012B, recorded in its closure errata. M012D is closed on qualifying revision
`21aa5ae` with hosted run `35963105100`. M012E is closed on qualifying
revision `95e3686` with hosted wheel run `35967068775` and standard CI run
`35967055070`. M012 and M012F are closed on qualifying revision
`d7d64de3249ab2e7aab639262be68051454fcdaa`, with hosted standard CI run
`35970168269` and full wheel/sdist run `35970168143`. Local Python 3.14 tests
passed (37 tests), and the workspace suite passed (132 tests). The hosted run
qualified CPython 3.11–3.14 and Linux x86_64/aarch64, macOS arm64/x86_64, and
Windows x86_64 wheels. See
`closure/m012-python-pytest-ecosystem.md` for the full matrix, commands, and
the nonreproducing macOS test failure recorded during qualification. M013 is
decomposed. M013A is closed with caller-owned TLS-to-EggServe H1 handoff,
Eggress raw CONNECT routing, EggFetch upstream TLS verification, the
interception crate boundary, and the threat model qualified on Linux stable/
Rust 1.89, macOS stable, Windows stable, and dependency-boundary CI. See
`closure/m013a-interception-substrate-and-threat-preflight.md`.

EggServe Plan 286 published `eggserve-primitives 0.2.1` and
`eggserve-server 0.3.0`, including the opt-in absolute-form H1 service seam
and direct-runtime policy APIs required by M013B. M013B0 is closed on
implementation revision `86cf2ff` with hosted run `36094432787`; its closure
qualifies ordinary record/replay/WebSocket regressions, the real gateway
rejection boundary, the caller-owned TLS path, and the interception
absolute-form seam. M013B is closed with local verification green (188 workspace tests:
19 new `eggreplay-intercept` unit tests and 23 new `proxy_policy`
integration tests). See
`closure/m013b-explicit-http-proxy-and-connect-policy.md`. M013C is closed
with local verification green (223 workspace tests: 24 new
`eggreplay-intercept` unit tests and 11 new `ca_leaf` integration tests). See
`closure/m013c-ca-lifecycle-and-leaf-issuance.md`. M013D is closed
with local verification green (256 workspace tests: 10 new lib unit + 23
new `mitm` integration tests). See
`closure/m013d-https-mitm-http1-recording.md`. M013E is closed
with local verification green (288 workspace tests). See
`closure/m013e-cli-policy-and-operator-experience.md`. M013F is closed on
qualifying revision `5efc6f9` (Actions run
[36211265347](https://github.com/eggstack/eggreplay/actions/runs/36211265347))
with the closure commit `2bcf493` re-qualified in Actions run
[36456906216](https://github.com/eggstack/eggreplay/actions/runs/36456906216);
both runs passed every job including the dedicated `interception` lane on
Ubuntu, macOS, and Windows, the `dependency-boundary` lane, and the four
`python-bindings` lanes. Workspace suite: 316 tests passed across 22 suites.
See `closure/m013-explicit-proxy-and-optional-mitm.md` for the umbrella
evidence and the `hardening.rs`, `resource_bounds.rs`, `curl_interop.rs`,
`tls_shutdown_isolation.rs`, and `substrate.rs` pinning. M014-R1
planning/documentation reconciliation is closed on `5e7b136` (Actions run
`36731867169`); see
`closure/m014r1-planning-and-documentation-reconciliation.md`. M014A (HAR
interchange) is closed on `ec082b0` (Actions run `36736273433`); see
`closure/m014a-har-and-migration.md`. M014B (HTTP/2 qualification) is closed;
see `closure/m014b-http2-qualification.md`. M014C (H3 feasibility) is closed
as deferred with documented missing seams; see
`closure/m014c-http3-feasibility-and-qualification.md` and
`adrs/0009-http3-integration-boundary.md`. M014D (gRPC views + bounded
faults) is closed on the D-impl run (see
`closure/m014d-grpc-and-fault-polish.md`); the M014 umbrella is closed with
the consolidated support matrix in
`closure/m014-compatibility-program.md`.

M014-C1 landed on `b188c552` with failed hosted run
[36881596131](https://github.com/eggstack/eggreplay/actions/runs/36881596131)
(stable Clippy `assert_is_empty` in a pre-existing HAR test); the earlier
green M014 run `36778923619` on `c71ffd7` predates C1 and is not C1 evidence.
M014-C2 implementation `cbc9257` (C1 repair plus Clippy/async-boundary/
support-text corrections) is green on hosted CI run
[36891564494](https://github.com/eggstack/eggreplay/actions/runs/36891564494)
and wheel run
[36891564581](https://github.com/eggstack/eggreplay/actions/runs/36891564581).
M014-C1 is closed (qualified via M014-C2) and M014-C2 is closed; see
`closure/m014c1-post-m014-closure-and-websocket-finalization.md` and
`closure/m014c2-websocket-finalization-qualification-and-closure-reconciliation.md`.
Workspace suite at M014-R2 closure: 379 tests. M014-R2 documentation reconciliation is closed; see
`closure/m014r2-post-c2-documentation-reconciliation.md`. Stage 11 is now
executed as M015 (bidirectional HTTP/2 and transport baseline) and is closed:
M015A–M015E are all closed, and the umbrella record is
`closure/m015-bidirectional-http2-and-transport-baseline.md`. Inbound HTTP/2
serving, `h2c`, and gRPC over H2 are qualified **experimental** opt-in tiers
behind the `h2-inbound`/`h2-inbound-tls`/`grpc` features; H1 remains the
default and the only multiprotocol-free profile. Workspace suite at M015E
closure: 477 passed across 25 suites, with 2 pre-existing local
`curl_interop` failures that all four hosted `verify` jobs prove
machine-specific. Hosted run `37230175365` on `9581748` (all 14 jobs green). The M015 umbrella
authorized the program but was not a parallel implementation unit. See also
`closure/m013b0-eggserve-0-3-adoption-and-absolute-form-qualification.md`.

M016 is the post-M015 corrective and is closed; see
`closure/m016-post-m015-corrective.md`. It closed the three items Stage 11 left
open, and each turned out larger than first recorded: the CLI set **no** request
timeout at all (now `--timeout-secs`, with `total` populated, unset by default);
every Eggress route failure was categorised `Other` because `map_fetch_error`
had no `CustomTransport` arm (so `ErrorCategory::ConnectionRefused` was
unreachable in the product); and the WebSocket "flake" was a test racing
documented abort-on-shutdown behaviour, now bounded with the fail-closed
contract pinned by its own test. A fourth defect surfaced during hosted
qualification: `drive_with_deadline` could report a deadline as reached ~0.1ms
early on Windows and hand back a sub-deadline duration. Workspace suite at M016
closure: 479 passed across 26 suites, with the same 2 pre-existing local
`curl_interop` failures. Hosted run `37235015972` on `b5be2d1` (all 14 jobs
green).

M017 is the corrective for the one deferral Stage 11 left standing,
and is closed; see `closure/m017-unterminated-bidi-grpc.md`. M015D had
deferred un-terminated bidirectional gRPC on the stated ground that closing it
needed "either a gateway that forwards request DATA while response DATA is
still arriving, or a canonical model that records cross-direction ordering".
Investigation found the premise did not hold — the gateway is **already**
full-duplex (hyper's `ResponseFuture` resolves on headers while the connection
task pumps the request body), and the cut-off is **already** recorded as a
terminal stream event that M015D's test never looked at, because it asserted
only on trailers. The real defect was one layer down: body-stream errors were
hardcoded to `("other", "body")` with the error discarded, so a deadline
cut-off, a reset, and a protocol violation recorded identically — the same
defect M016 had just fixed for dial errors. The support row moves from
**deferred** to **supported (experimental)**: a gRPC client never observes a
false success, and the reason the call stopped is in the fixture. Notably the
milestone's own research *predicted* `Code::Unknown` on replay and was
**disproved** by a real client, which reports `Internal`; live and replayed
clients see different codes, and that asymmetry is recorded rather than
smoothed over. Workspace suite at M017 closure: 483 passed across 26 suites,
with the same 2 pre-existing local `curl_interop` failures. Hosted run
`37238704257` on `0c48a26` (all 14 jobs green).

M018 is the post-M017 corrective and is **closed** on qualifying revision
`17f4022` with hosted run `37644212037` (all 14 jobs green), including the two
Python lanes, all three Windows/macOS platforms, the MSRV lane, and both
boundary lanes. It takes the two audited
residual tracks that are dependency-free and inside EggReplay's ownership.
**Track A** found a third, independent copy of the transport-error table — in
the candidate/regression path — with no `CustomTransport` arm at all, so a dead
Eggress route seen by a candidate collapsed to `(Other, Other)` while the
recording path attributed it correctly, and a candidate body cut off by a
deadline recorded as `other` rather than `timeout`. That is the M016 defect and
then the M017 defect, both surviving one layer down in the file whose job is to
compare a recorded run against a candidate. The fix is a shared
`eggreplay-http::error_classify` module so a fourth copy cannot appear. An
existing test had asserted `category == "other"` — the assertion was the defect,
pinning the uninformative value; it now asserts `protocol`. **Track C** returns
413 for a body whose *declared* `content-length` exceeds the operator's ceiling,
decided from the headers alone; an undeclared oversized body still ends with the
runtime's bounded refusal, and a malformed length is deliberately left alone so
there is only one body-limit path. C2 is a **correction of a correction, and
the second correction was also wrong.** M015E recorded the header-list bound as
enforced-but-not-advertised, citing a SETTINGS frame carrying 16384. Source
reading suggested that was a documentation bug; a wire-level test was written to
check it, and its first run "confirmed" the claim. Both had read SETTINGS id
`0x5` as `SETTINGS_MAX_HEADER_LIST_SIZE`, but per RFC 9113 §6.5.2 and h2's own
codec `0x5` is `SETTINGS_MAX_FRAME_SIZE`; the header-list bound is `0x6`. The
16384 is hyper's default max *frame* size, which EggReplay never configures.
Re-probed at the correct id — through EggServe directly and through
`H2Limits::apply` — the operator's exact value is advertised and tracks the
setting (49152 → 49152, 204800 → 204800). So there is no upstream seam and no
wiring fault: `H2Limits::apply` was always correct, the limitation was a
measurement error, and it is **retired** in `docs/http2-support.md`. The test
that encoded it also asserted the wrong direction (`advertised > 1024`) and is
corrected.

M019 is **closed** on qualifying revision `005423b`, hosted runs `37983260082`
(14/14) and `37983259913` (10/10), and closes all five items it owned. Its unifying claim was that `eggreplay-core` exposed a
comparison surface partly unreachable from any product, and all three code items
were the same disease: public API that reads as supported and is not. Track A
gave the comparison authority a volatile-header concept, seeded narrowly to
`date` and kept deliberately separate from the matcher's ignore list. Track B
gave `TimingAssertion` its first product callers, `--max-elapsed-ms` on the CLI
and `regress_flow(max_elapsed_ms=...)` in Python, with one shared meaning: a
comparison bound on a finished candidate run, independent of `--timing-mode`.
Track C resolved the design fork by removal rather than deferral — recorded
request events are inbound transport-frame boundaries and the candidate side is
synthesized as a single `Full<Bytes>` body, so comparing them compares a foreign
client's framing against EggReplay's one write. The `request` loop arm was
deleted instead of left reading as working.

Two consequences of that work are worth naming. First, Track A's non-negotiable
(a suppression that is a distinct machine-readable disposition, never an absent
finding) cannot be met without changing the `RegressionReport` shape, and
`architecture/06` requires a schema bump for exactly that. The plan had listed a
bump as a non-goal; that non-goal was wrong and was not honoured.
`REPORT_SCHEMA_VERSION` is now **3**, with `suppressed` as `#[serde(default)]` so
a version-2 report still deserializes — asserted by
`a_schema_2_report_still_deserializes` and
`test_regression_report_still_reads_a_schema_2_payload`. Second, the M017
gRPC replay-semantics question is decided: replay reproduces the recorded
upstream truncation, because a clean downstream termination would match the live
client experience while erasing the only durable evidence of the deadline
cut-off. The `Unknown`/`Internal` asymmetry stays recorded, not smoothed over.
The `curl_interop` record was re-verified at `c32aa6b` with these changes
stashed — both tests fail identically there — so the note stays and was made
reproducible rather than deleted. Local gate: 495 passed, 2 failed (both the
known machine-specific `curl_interop` pair). See
`closure/m019-comparison-authority.md`.

M020 is implemented locally: rustls is at 0.23.46, the targeted lockfile
patches are applied, the full locked workspace gate passed, and the default,
interception, and Python boundary checks remain free of `eggserve-core` and
`eggserve-static`. `cargo audit` still reports three vulnerabilities confined
to the inactive optional russh/rsa SSH graph, plus the unmaintained `chrono`
warning. Hosted CI qualification is pending, so M020 remains open. See
`implementation/corrective/m020-dependency-advisory-remediation.md`.

M021 is the security audit remediation program opened after the 2026-11-17
read-only audit. All five subplans are implemented on the local worktree: the
full locked workspace gate passes (591 tests, 0 failures), `cargo deny check
advisories bans licenses sources` passes with four reasoned exceptions, and the
two High findings were reproduced against the post-fix binary. Hosted
qualification is pending and no closure records exist yet; M021A–M021E remain
`implemented`, not `closed`. M021E's advisory exceptions still depend on
M020's hosted qualification and the planned Eggress transport change.
See `implementation/corrective/m021-security-audit-remediation.md`.

M022 is the dependency intake and gate restoration program opened by the
2026-12-10 review of the six open Dependabot pull requests. `main` had failed
`dependency-policy` on every hosted run since 2026-11-23 — first on the
published `Url::origin()` advisory against `url 2.5.8`, then on yanked
resolutions for `pin-project-lite` and the `serde` family — so the queue was
blocked by a failure no pull request introduced. The program is closed: M022A
restored the advisory and yank baseline, M022B removed the port-derived failure
that made the `verify` verdict irreproducible, M022C merged #4, #6, and #9 on
post-baseline evidence, and M022D, M022E, and M022F moved eight declared
revisions, selected the crypto provider by crate feature, migrated `rcgen` 0.14
with the CA lifecycle re-qualified, and added a `declared-revisions` lane that
fails a pin which moved without a plan naming it. M022D also records a proven
blocker for `eggfetch-core`: no `eggress-protocol-http` release admits
`eggfetch-http-connect ^0.3`, so #8 and its re-proposal #16 are closed rather
than merged. Each milestone has a record under `plans/closure/`. `rcgen` 0.14.12
(#15) followed as M023: the upstream release moved `rcgen`'s default key
algorithm to P-384, which the interception CA policy refuses, so the bump
broke CA creation at runtime until the algorithm was pinned. M023 pinned the
algorithm at the three call sites that inherited it, merged #15 on a green run
(`1d38427`), and closed.
See `implementation/corrective/m022-dependency-intake-and-gate-restoration.md`.

## Security audit remediation workstream

Opened from the 2026-11-17 read-only audit. M021 is the tracking umbrella;
M021A–M021E are independently executable and locally implemented. Closure for
each requires the committed revision's hosted lanes, and M021E's advisory
exceptions remain until M020 qualifies and Eggress adopts patched
`russh`/`rsa`; the `chrono` migration is a separate, scheduled plan.

| ID | Plan | Status | Depends on | Primary result |
|---|---|---|---|---|
| M021 | `implementation/corrective/m021-security-audit-remediation.md` | implemented | — | tracking umbrella; closes when M021A–M021E close |
| M021A | `implementation/corrective/m021a-redaction-completeness.md` | implemented | — | stream-event trailer values never persisted; curated secret-header defaults; WebSocket fail-safe; warnings and HAR-output hardening |
| M021B | `implementation/corrective/m021b-destructive-path-safety.md` | implemented | — | fixture-aware replacement target; validate-before-delete; failed operations preserve the old fixture |
| M021C | `implementation/corrective/m021c-untrusted-input-hardening.md` | implemented | — | bounded manifest/JSONL/HAR reads; UTF-8-safe truncation; parser fuzz harnesses |
| M021D | `implementation/corrective/m021d-listener-and-request-boundaries.md` | implemented | — | non-loopback opt-in for `serve`/`record`/Python; regression header filtering; route redaction |
| M021E | `implementation/corrective/m021e-supply-chain-and-security-governance.md` | implemented | M020 (implemented; advisory baseline) | least-privilege pinned workflows; deny/audit/license gate; reporting governance |

## Dependency intake and gate restoration workstream

Opened from the 2026-12-10 review of the six open Dependabot pull requests.
M022 is the tracking umbrella; M022A–M022F are independently executable.
M022A and M022B closed on the baseline pull request (#12, `ba92cd33`);
M022D, M022E, and M022F closed on #13 (`74279e7`). Each has a record under
`plans/closure/` naming its qualifying revision, its hosted lanes, and its
limitations. M022D records a proven blocker for `eggfetch-core`: no
`eggress-protocol-http` release admits a newer `eggfetch-http-connect`, so #8
and #16 are closed rather than merged, and M022E supersedes #7. The intake
exclusion is observable — Dependabot closed the regenerated grouped patch pull
request (#14) once the declared pins had landed. M022C closed on #4 (`9b6e9ad`),
#9 (`9411d67`), and #6 (`2a3310d`), each on its own post-baseline green
runs, and the umbrella closed with it. M023 closed on #15 (`1d38427`): `rcgen`
0.14.12 moves the default key algorithm to P-384, which the interception CA
trust policy refuses, so the bump needed the algorithm pinned at the three
call sites that inherited it. The CA, the issued leaf, and the import path keep
their P-256 / ECDSA-SHA256 identity, and the `declared-revisions` lane saw the
manifest and the declared-revision table agree.

| ID | Plan | Status | Depends on | Primary result |
|---|---|---|---|---|
| M022 | `implementation/corrective/m022-dependency-intake-and-gate-restoration.md` | closed | — | tracking umbrella; closes when M022A–M022F close |
| M022A | `implementation/corrective/m022a-advisory-and-yank-baseline.md` | closed | — | `url` at a release that clears the advisory, and yanked resolutions replaced, targeted; no declared revision moves |
| M022B | `implementation/corrective/m022b-regression-gate-integrity.md` | closed | — | the sentinel/ephemeral-port collision removed; the `verify` verdict becomes reproducible |
| M022C | `implementation/corrective/m022c-ordinary-dependency-intake.md` | closed | M022A, M022B | #4, #6, #9 landed on post-baseline hosted evidence |
| M022D | `implementation/corrective/m022d-declared-revision-bump-intake.md` | closed | M022A, M022B | #8 and the transport half of #11 through the plan process; `rustls` provider decision; reconciled declared-revision table; intake exclusion |
| M022E | `implementation/corrective/m022e-rcgen-0-14-migration-and-ca-requalification.md` | closed | M022D | `rcgen` 0.14 migrated and the CA lifecycle re-qualified, or a recorded deferral with an owner |
| M022F | `implementation/corrective/m022f-declared-revision-drift-guard.md` | closed | M022D | a declared revision cannot move without a plan naming it |
| M023 | `implementation/corrective/m023-rcgen-0-14-12-bump-and-ca-requalification.md` | closed | M022E | `rcgen` at `=0.14.12` with the CA lifecycle unchanged and re-qualified; #15 merged on `1d38427` |

## Canonical planning documents

| Document | Purpose |
|---|---|
| `000-project-charter.md` | Product mission, scope, invariants, and non-goals |
| `001-architecture-and-boundaries.md` | Component topology and Eggstack ownership boundaries |
| `002-long-term-roadmap.md` | Milestones from bootstrap through compatibility |
| `003-qualification-and-release-strategy.md` | Evidence, CI, compatibility, and release gates |
| `004-research-and-compatibility-baseline.md` | External behavior baseline and Eggstack seams |

## Registry rules

A plan moves from **blocked** to **ready** only when every dependency is
closed or the plan explicitly permits an implemented-but-not-closed
dependency. A plan moves to **closed** only after implementation, required
tests/evidence, documentation updates, and a closure record are present.

For decomposed milestones, dependency-driven execution applies: an umbrella
milestone never authorizes skipping subplan dependencies; each decomposed
subplan is executable when its own declared dependencies and decision gates
are satisfied; independent sibling subplans may be ready/active concurrently;
a parent milestone closes only when all required child tracks have explicit
closure/support decisions.

Hosted-CI-gated plans remain open until their required remote evidence is
green.

 Historical closure records remain immutable audit artifacts.
| M024 | `implementation/corrective/m024-eggress-1-0-14-registry-adoption.md` | implemented | M022F, M023 | published Eggress 1.0.14 route dependency and patched lock-only SSH closure; existing narrow features and hosted gates retained |

| M025 | `implementation/corrective/m025-eggfetch-0-5-0-registry-adoption.md` | implemented | M022F, M024 (approved landed) | published EggFetch 0.5.0 with unchanged transport/trust policies; exact native gates pending |
