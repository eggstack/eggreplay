# M022B — Regression Gate Integrity

Recorded 2026-12-11. Implemented and closed on the merge of #12.

## Qualifying revision

`ba92cd337f4b17c34adcf72990a4ef5065d054ef` — the merge commit of
`fix/m022-dependency-baseline` (PR #12) into `main`.

## Hosted evidence

- CI run [`48806691271`](https://github.com/eggstack/eggreplay/actions/runs/48806691271)
  on `ba92cd33`: `verify` on Ubuntu, macOS, Windows, and Linux 1.89 all
  succeeded. The Ubuntu entry recorded 35 suites, 595 passed, 0 failed, 0 ignored.
- The disagreement this removes, on one head with two verdicts: head `92e19105`,
  run `44537307603` passed while `44537322952` failed; head `fb2e8a91`, run
  `44537290373` passed while `44537310818` failed.

## Reproduced first

With the old predicate written as a temporary test, the focused suite failed at
`crates/eggreplay-http/src/regression.rs:1636`:

```
POST /trace HTTP/1.1\r\nhost: 127.0.0.1:43999\r\ncontent-length: 5\r\n\r\nhello
```

The wire carried the target's own ephemeral port in `Host` and a correctly
recomputed `content-length: 5`, and the scan rejected it because `43999`
contains `999`. 56 of the 28,232 ports in Linux's ephemeral range contain it.

## The fix

`candidate_violation` asserts on parsed header values instead of a substring of
the whole capture: exactly one `Host` equal to the target's authority, exactly
one `content-length` equal to the materialised body length, and no fixture host
in the request line. Every prohibition the scan encoded is restated on the header
that carries it — `Transfer-Encoding: chunked`, `Connection: keep-alive`,
`Proxy-Authorization`, `Proxy-Connection`, `Proxy-Authenticate`, `te`,
`trailer`, `expect`, `upgrade`, and the recorded framing — so the forbidden
set is unchanged, not loosened.

Both directions are pinned by fixtures whose input is bytes, with no socket and no
port:

| Fixture | Result |
|---|---|
| `host: 127.0.0.1:43999`, `content-length: 5`, body `hello` | clean — the pre-fix failure |
| `content-length: 999` with a five-byte body | violation, naming the framing |
| `Proxy-Authorization: Basic SENTINEL` | violation, naming the header |

## Commands

```sh
cargo test -p eggreplay-http --all-features --locked regression
```

16 tests in the lib suite, 0 failed.

## Deviations

None to behaviour. The plan predicted the defect exactly; the only addition is the
proxy-credential fixture, which pins the value scan that replaced the whole-wire
scan of `SENTINEL`.

## Known limitations

- A forbidden byte pattern that no header value carries is out of scope; the body
  is asserted exactly (`hello`), so it is not reachable here.
- `candidate_violation` is test-only. It is not a production check and does
  not gate a candidate at run time.
- The candidate's `Host` value is asserted against a `SocketAddr` formatted
  string, so a test that binds an IPv6 loopback would need that formatting
  revisited. No such test exists.
