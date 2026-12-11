# M022B — Regression Gate Integrity

Status: implemented
Depends on: none

## Objective

Remove the port-derived failure mode from
`candidate_never_forwards_fixture_host_framing_or_proxy_credentials` so that
the `verify` lane's verdict is reproducible, without weakening what the test
forbids.

## The defect

[`crates/eggreplay-http/src/regression.rs`](../../../crates/eggreplay-http/src/regression.rs)
captures one request against a raw TCP server bound to `127.0.0.1:0`
(`capture_one_request`, line 1393), then asserts that no forbidden sentinel
appears anywhere in the captured bytes, with `"999"` standing in for a
recorded `content-length` (line 1539):

```rust
for sentinel in ["internal.example", "SENTINEL", "keep-alive", "chunked", "999"] {
    assert!(
        !wire.contains(sentinel),
        "{sentinel} must not reach the target: {wire}"
    );
}
```

The captured request carries the target's own address in `Host`, so the scan
also covers the port. In the observed failure the wire read
`host: 127.0.0.1:43999` and `content-length: 5`: the framing had been
recomputed correctly and the foreign `Host` had been replaced, and the test
failed only because `"43999"` contains `"999"`.

56 of the 28,232 ports in Linux's ephemeral range contain `999`, and Windows's
49,152–65,535 range overlaps it as well. The failure is therefore a few
percent per run, on every platform, and is not attributable to the change
under test.

| PR | Push run | Pull request run | Head |
|---|---|---|---|
| #9 | `44537307603` passed | `44537322952` failed | `92e19105` |
| #8 | `44537290373` passed | `44537310818` failed | `fb2e8a91` |

## Scope

- Assert on header *values* returned by `request_parts`, not on a substring of
  the whole capture: `content-length` equals the materialised body length,
  `host` is the target's address, and no forbidden header *name* is present.
- Keep every existing prohibition: the foreign `Host`,
  `Proxy-Authorization`, `Proxy-Connection`, `Transfer-Encoding: chunked`,
  `Connection: keep-alive`, `te`, `trailer`, `expect`, `upgrade`, and the
  recorded `content-length`.
- Pin both directions with tests whose input is a byte capture, so no socket
  and no port is involved: a capture carrying `host: 127.0.0.1:43999` with
  correctly recomputed framing must pass, and a capture carrying a real
  `content-length: 999` must fail.

## Non-goals

- **No change to candidate behaviour.** The wire was correct in the observed
  failure; the assertion was wrong. M018 is the precedent: a test asserted
  `category == "other"` and the assertion, not the code, was the defect.
- **No loosening of the forbidden set.** Deleting `999` instead of scoping the
  scan would silently drop the framing assertion.
- **No new helper that re-implements parsing.** `request_parts` already splits
  the capture; use it.

## Required evidence

| Claim | Evidence |
|---|---|
| the defect is real and reproducible | a byte capture from a port containing `999` fails before the fix |
| the fix is targeted | the same capture passes, and a capture with a real `content-length: 999` still fails |
| coverage is unchanged | the forbidden set and the framing assertion are enumerated in the test and unchanged |
| the lane is stable | the file's suite passes repeatedly, and the hosted `verify` matrix is green |

## Verification

The supported gate, from [`AGENTS.md`](../../../AGENTS.md), plus the focused
suite:

```sh
cargo test -p eggreplay-http --all-features --locked regression
```

Then the hosted `verify` matrix on Ubuntu, macOS, and Windows stable and Linux
on 1.89, and `protocol-boundary` for the all-feature compile.

## Acceptance

M022B may be marked implemented when the test cannot fail for a port-derived
reason, both byte-capture tests exist and pass, and the forbidden set is
unchanged and enumerated. It closes with a record under
[`plans/closure/`](../../closure/README.md) naming the landing revision, the
hosted run, and the reproduced pre-fix failure.
