# M022C — Ordinary Dependency Intake

Recorded 2026-12-11. Implemented and closed on the merges of #4, #6, and #9.

## Merge revisions

| PR | Change | Merge commit | Hosted runs, both green 16/16 |
|---|---|---|---|
| #4 | five action-pin replacements in `ci.yml`, `fuzz.yml`, and `python-wheels.yml` — 26 `uses:` lines, zero non-`uses:` lines | `9b6e9ad` | push [`48865617375`](https://github.com/eggstack/eggreplay/actions/runs/48865617375), pull request [`48865628688`](https://github.com/eggstack/eggreplay/actions/runs/48865628688) |
| #9 | `uuid 1.26.1 → 1.29.3`, lockfile only | `9411d67` | push [`48858870359`](https://github.com/eggstack/eggreplay/actions/runs/48858870359), pull request [`48858884840`](https://github.com/eggstack/eggreplay/actions/runs/48858884840) |
| #6 | `pyo3 0.29.2 → 0.29.3` in `crates/eggreplay-python/Cargo.toml` and the lock | `2a3310d` | push [`48864985548`](https://github.com/eggstack/eggreplay/actions/runs/48864985548), pull request [`48864993740`](https://github.com/eggstack/eggreplay/actions/runs/48864993740) attempt 2 |

Every run above is on a head rebased after M022A and M022B landed, so each is
post-baseline evidence rather than a re-run of a pre-baseline verdict. That is
why all three branches were rebased instead of re-run: the plan is explicit that
re-running an existing green check is not evidence.

`main` at `2a3310d`: CI run [`48876967177`](https://github.com/eggstack/eggreplay/actions/runs/48876967177),
16/16 green, including `verify (ubuntu-latest, stable)` `150308142372`,
`dependency-policy` `150308142394`, and `declared-revisions` `150308142492`.

## #4 — action pins

The diff is pins only: 26 `uses:` lines changed and **zero** non-`uses:` lines,
verified by filtering the diff to non-`uses:` lines. No `permissions:` block
moved, so the least-privilege posture is unchanged, and no workflow gained a
trigger or a job.

Dependabot rebased #4 itself once (`ce1c3cdf`); it was rebased again onto
`9411d67`, which is what carried M022F's guard fix into the branch. Before that
rebase its `push` run failed on the guard's force-push defect — the failure was
the guard, not the pins.

The artifact handshake is qualified rather than assumed. `python-wheels.yml` runs
on `push` to `main` for `crates/eggreplay-python/**`, so #6's merge dispatched
it, and #4's merge touched the workflow itself: run
[`48869680729`](https://github.com/eggstack/eggreplay/actions/runs/48869680729)
at `9b6e9ad` completed successfully with the bumped `upload-artifact`/
`download-artifact` pair, which exercises the handshake the `verify` matrix never
touches. Run `48876967143` for `2a3310d` was still queued when this record was
written, and no claim is made about it.

## #9 — uuid

Lockfile only, resolving `1.29.3` rather than the `1.29.2` in the pull request's
title and body, because Dependabot resolves `^1` to the latest compatible
release. The merge subject records `1.26.1 → 1.29.3` for the same reason.

Dependabot rebased it automatically when `main` moved, and its first rebased
`push` run failed `declared-revisions` — again the guard's force-push defect, not
the lockfile. After M022F's fix landed it was rebased again onto `9411d67`, and
both runs are 16/16.

## #6 — pyo3

`crates/eggreplay-python/Cargo.toml` moves `pyo3 = "=0.29.2"` to `"=0.29.3"`;
the lock diff is that one package. `pyo3-async-runtimes` stays `=0.29.0` and
`abi3-py311` is unchanged, so the abi3 surface does not move.

Two infrastructure facts are recorded rather than hidden:

- Dependabot would not rebase #6. It was mergeable and unconflicted, so its
  checks stayed at 2026-11-19 — before the baseline — and `@dependabot rebase`
  was not acted on for over an hour. The branch was rebased by hand onto
  `9411d67` and force-pushed; Dependabot keeps working from a branch it did not
  rewrite, and the force-push moved the single commit and nothing else.
- Its pull request run then wedged: `verify (ubuntu-latest, stable)` started at
  20:07 and produced no log for over fifty minutes, and a cancellation request
  did not take effect for several minutes. It was cancelled and re-run, and
  attempt 2 is 16/16 green. The same commit's `push` run was green throughout,
  which is what identifies the wedge as the runner rather than the change.

## Declared revisions

None moved. `declared-revisions` compares the manifest with the table on every
lane run and reports `14 exactly pinned, 1 caret; the table agrees`, and
`dependency-policy` is green on `2a3310d`. No `deny.toml` exception was added
and no feature, profile, or capability tier moved.

## Known limitations

- #4's `download-artifact` v8 makes `digest-mismatch` default to `error` where
  earlier releases warned. That is fail-closed and stands; the call sites were not
  given an explicit value in this change.
- `dtolnay/rust-toolchain` stays SHA-pinned and is not part of the group, as #4
  itself records.
