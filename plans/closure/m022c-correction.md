# M022C — Correction

Recorded 2026-12-11, after M022C closed. Historical records are immutable, so
this corrects two statements rather than editing
[`m022c-ordinary-dependency-intake.md`](m022c-ordinary-dependency-intake.md).

## 1. The wheel qualification on the final commit

The record said run `48876967143` (`python-wheels` at `2a3310d`) "was still
queued when this record was written, and no claim is made about it". It has since
completed with `failure`, and the reason matters:

- `wheel (macos-arm64, macos-15, arm64, macosx_11_0_arm64)` was **cancelled with
  zero steps executed** — the macOS runner was never provisioned — and
- `abi3-interpreter-smoke` was skipped as a consequence, because its download
  step depends on the wheels.

The other five wheels and `source-distribution` succeeded, so no build failed.
The handshake qualification stands on run `48869680729` at `9b6e9ad`, where all
six wheels and **four `abi3-interpreter-smoke` jobs** (3.11 through 3.14)
succeeded — that is the run that exercised `upload-artifact`/`download-artifact`
with the bumped pins, which is what the plan required.

`ci.yml` on the final commit is green: run `48883887160` at `acf8460`, 16/16.
A reader seeing a red `python-wheels` run on `2a3310d` should read it as a lost
macOS runner, not as a regression in the pyo3 bump.

## 2. Who rebased #4 the second time

The record says #4 "was rebased again onto `9411d67`" without naming the actor.
The second rebase was done **by hand** — `git rebase` plus a force-push — for the
same reason as #6:

- Dependabot rebases a pull request when it conflicts, and #4 did not conflict;
- its checks therefore predated M022F's guard fix, which is what made its `push`
  run fail on the guard.

Dependabot rebased #9 by itself, and rebased #4 once by itself (`ce1c3cdf`).
#6's rebase and #4's second rebase were manual, and neither changed any content
beyond the guard fix arriving from `main`.

## Unchanged

Everything else in the record stands: the three merge revisions, #4's pin-only
diff (26 `uses:` lines, zero non-`uses:` lines), the resolved `uuid 1.29.3`, the
one-package lock diff for `pyo3`, and the wedged `verify (ubuntu-latest, stable)`
job on #6's first pull request run.
