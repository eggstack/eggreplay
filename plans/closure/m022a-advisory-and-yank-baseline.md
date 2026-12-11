# M022A — Advisory and Yank Baseline

Recorded 2026-12-11. Implemented and closed on the merge of #12.

## Qualifying revision

`ba92cd337f4b17c34adcf72990a4ef5065d054ef` — the merge commit of
`fix/m022-dependency-baseline` (PR #12) into `main`. This is the only place
the SHA is recorded; other documents point here.

## Hosted evidence

- CI run [`48806691271`](https://github.com/eggstack/eggreplay/actions/runs/48806691271)
  on `ba92cd33`.
- `dependency-policy` job `150058866936`: `advisories ok, bans ok, licenses
  ok, sources ok` — the first green `dependency-policy` on `main` since
  2026-11-23.
- `verify (ubuntu-latest, stable)` job `150058866975`: 35 suites, 595 passed,
  0 failed, 0 ignored.
- The other thirteen jobs succeeded: `dependency-boundary`,
  `protocol-boundary`, `interception` on Ubuntu, macOS, and Windows,
  `python-bindings` on four entries, `python-abi3-cross-version`, and
  `verify` on macOS, Windows, and the 1.89 MSRV.

## Commands

```sh
cargo update -p url --precise 2.5.9
cargo update -p pin-project-lite --precise 0.2.19
cargo update -p serde --precise 1.0.230
cargo update -p serde_json --precise 1.0.157
cargo deny check advisories bans licenses sources
```

## What moved

| Package | From | To |
|---|---|---|
| `url` | 2.5.8 | 2.5.9 |
| `form_urlencoded` | 1.2.2 | 1.2.3 |
| `serde_json` | 1.0.151 | 1.0.157 |
| `serde`, `serde_core`, `serde_derive` | 1.0.229 | 1.0.230 |
| `pin-project-lite` | 0.2.17 | 0.2.19 |

Seven packages, all patch-level. No declared revision moved, no `deny.toml`
exception was added, and the three `advisory-not-detected` warnings for the
inert SSH-path exceptions still appear, so no ignored advisory became reachable.

## Supported matrix

Unchanged. No capability tier, profile, or feature moved.

## Deviations

- The plan named one advisory; the database had four. `url`
  (`RUSTSEC-2026-0592`) was as recorded. `serde_json 1.0.151` also failed
  `RUSTSEC-2026-0649`, `-0650`, and `-0659` — a map-key validation
  bypass, a stack overflow, and a non-UTF-8 map key — all published after the
  plan was written. They are resolved in the same targeted update, and the plan's
  scope now names them.
- The plan recorded `Cargo.lock`'s `2.5.9` only by example in #11's lock;
  the resolved baseline is `2.5.9`, and `serde_json` resolved `1.0.157` with
  `pin-project-lite` `0.2.19`. The plan deliberately named no target for
  the yanks, because the yank set moves, so these are consistent rather than
  deviations.
- The scope table's row count moved from one advisory and four yanks to four
  advisories and four yanks.

## Known limitations

- No `ignore` entry was added and no severity threshold was introduced: any new
  vulnerability still fails the job.
- The yank set moves. A later yanked release can fail the job again with no
  change to the tree, which is why M022F's guard covers intent and not this.
- The advisory database is a moving input. Resolving to "the first release that
  clears the advisory" is evaluated against a refreshed database at
  implementation time, not against the plan's snapshot.
