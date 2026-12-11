#!/usr/bin/env python3
"""Declared-revision drift guard (M022F).

A declared revision is an Eggstack or TLS artifact whose version is recorded in
two places: the root `Cargo.toml` and the table under "Declared dependency
revisions" in `docs/release-process.md`. Every declared revision is pinned
exactly, so its bump is a *patch* bump, and a grouped Dependabot pull request
moved one as if it were ordinary churn (#5, #10, #11, regenerated twice
without merging). This check makes that the failure instead of the reviewer's
problem.

It does two things:

* always: compare the manifest with the table, and fail on a missing row, an
  unknown row, or a pin that differs between the two;
* with `--base <rev>`: for every pin that moved since `<rev>`, require a plan
  under `plans/implementation/` that names the artifact and both pins.

If `<rev>` cannot be read — which is what a force-push leaves behind — the merge
base with `origin/main` is compared against instead, and an unreadable base is
reported as an input problem rather than as a missing plan.

The check requires a *plan*, not a closure record: closure comes later, and
requiring it at bump time would make every bump unmergeable.

It is deliberately not a replacement for `cargo deny`: it checks declared
intent, not licences or advisories. It needs no network and writes nothing.
"""

import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MANIFEST = os.path.join(ROOT, "Cargo.toml")
RELEASE_PROCESS = os.path.join(ROOT, "docs", "release-process.md")
PLANS = os.path.join(ROOT, "plans", "implementation")

SECTION = "[workspace.dependencies]"
TABLE_HEADING = "## Declared dependency revisions"
BARE_VERSION = re.compile(r'^\s*"([^"]+)"\s*$')
INLINE_VERSION = re.compile(r'version\s*=\s*"([^"]+)"')
BACKTICK = re.compile(r"`([^`]+)`")


def parse_manifest(text):
    """Return every `name = version` pair under `[workspace.dependencies]`."""
    pins = {}
    inside = False
    depth = 0
    key = None
    buffer = []
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.strip()
        if not inside:
            if line == SECTION:
                inside = True
            continue
        if depth == 0:
            if not line or line.startswith("#"):
                continue
            if line.startswith("["):
                break
            name, _, rest = line.partition("=")
            key = name.strip()
            buffer = [rest]
            depth = rest.count("{") - rest.count("}")
        else:
            buffer.append(line)
            depth += line.count("{") - line.count("}")
        if depth <= 0:
            joined = " ".join(buffer)
            match = INLINE_VERSION.search(joined) or BARE_VERSION.match(joined)
            if match is not None and key:
                pins[key] = match.group(1)
            depth = 0
            key = None
            buffer = []
    return pins


def parse_table(text):
    """Return the `name = pin` pairs from the declared-revision table."""
    pins = {}
    inside = False
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.strip()
        if not inside:
            if line == TABLE_HEADING:
                inside = True
            continue
        if line.startswith("## "):
            break
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        name = BACKTICK.search(cells[0])
        pin = BACKTICK.search(cells[1])
        if name is None or pin is None:
            continue
        pins[name.group(1)] = pin.group(1)
    return pins


def declared(pins):
    """Split the manifest into exactly-pinned and caret declared revisions.

    Every exactly-pinned entry is declared. `eggfetch-core` is the one caret
    range the release process names, so a caret range is declared when it is an
    Eggstack artifact; that is a rule, not a hardcoded name.
    """
    exactly = {name: pin for name, pin in pins.items() if pin.startswith("=")}
    caret = {
        name: pin
        for name, pin in pins.items()
        if not pin.startswith("=") and name.startswith("egg")
    }
    return exactly, caret


def consistency(manifest, table):
    exactly, caret = declared(manifest)
    problems = []
    for name, pin in sorted(exactly.items()):
        listed = table.get(name)
        if listed is None:
            problems.append(
                f"{name}: pinned {pin} in Cargo.toml but absent from the table"
            )
        elif listed != pin:
            problems.append(
                f"{name}: Cargo.toml pins {pin}, the table says {listed}"
            )
    for name, pin in sorted(caret.items()):
        listed = table.get(name)
        if listed is None:
            problems.append(
                f"{name}: caret {pin} in Cargo.toml but absent from the table"
            )
        elif listed != pin:
            problems.append(
                f"{name}: Cargo.toml resolves {pin}, the table says {listed}"
            )
    for name, pin in sorted(table.items()):
        if name not in manifest:
            problems.append(
                f"{name}: the table lists {pin} but Cargo.toml does not declare it"
            )
        elif name not in exactly and name not in caret:
            problems.append(
                f"{name}: the table lists {pin} but it is not a declared revision"
            )
    return problems


def plan_covers(name, before, after):
    """Is there a plan naming the artifact and both pins?"""
    for directory, _, filenames in os.walk(PLANS):
        for filename in filenames:
            if not filename.endswith(".md"):
                continue
            path = os.path.join(directory, filename)
            with open(path, encoding="utf-8", errors="replace") as handle:
                text = handle.read()
            if name in text and before in text and after in text:
                return True
    return False


def manifest_at(revision):
    """Return the root `Cargo.toml` text at `revision`, or None if unreadable."""
    completed = subprocess.run(
        ["git", "show", f"{revision}:Cargo.toml"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        return None
    return completed.stdout


def merge_base():
    """The commit `origin/main` and `HEAD` diverged from, or None."""
    completed = subprocess.run(
        ["git", "merge-base", "origin/main", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        return None
    return completed.stdout.strip() or None


def delta(base, manifest):
    """Return `(plan problems, base problems)` for pins moved since `base`.

    A force-push — which is how Dependabot rebases — can leave `base`
    unreachable: the checkout fetches the built ref, so the previous head of a
    rewritten branch is not in the clone. That is an input problem, not a
    missing plan, so it is reported separately, and the merge base with
    `origin/main` is compared against instead.
    """
    text = manifest_at(base)
    if text is None:
        fallback = merge_base()
        if fallback is None or fallback == base:
            return (
                [],
                [
                    f"cannot read Cargo.toml at {base} and no merge base with "
                    f"origin/main is available; the pin delta was not checked"
                ],
            )
        print(
            f"cannot read Cargo.toml at {base} (force-pushed away?); comparing "
            f"against merge-base {fallback}",
            file=sys.stderr,
        )
        base = fallback
        text = manifest_at(base)
        if text is None:
            return [], [f"cannot read Cargo.toml at merge-base {base}"]
    before = parse_manifest(text)
    problems = []
    for name, pin in sorted(before.items()):
        if not pin.startswith("=") and not name.startswith("egg"):
            continue
        after = manifest.get(name)
        if after is None:
            problems.append(f"{name}: dropped since {base} ({pin}) without a plan")
        elif after != pin and not plan_covers(name, pin, after):
            problems.append(
                f"{name}: {pin} -> {after} without a plan naming both pins "
                f"under plans/implementation/"
            )
    return problems, []


def main(argv):
    parser = argparse.ArgumentParser(
        description="Fail when a declared revision moved without a plan."
    )
    parser.add_argument(
        "--base",
        help="revision to compare the declared pins against; without it only "
        "the manifest and the table are compared",
    )
    arguments = parser.parse_args(argv)

    with open(MANIFEST, encoding="utf-8") as handle:
        manifest = parse_manifest(handle.read())
    with open(RELEASE_PROCESS, encoding="utf-8") as handle:
        table = parse_table(handle.read())
    if not manifest:
        print("no [workspace.dependencies] entries were parsed from Cargo.toml")
        return 1
    if not table:
        print("no declared-revision table was parsed from docs/release-process.md")
        return 1

    problems = consistency(manifest, table)
    base_problems = []
    if arguments.base:
        plan_problems, base_problems = delta(arguments.base, manifest)
        problems.extend(plan_problems)
    else:
        print(
            "no --base: compared the table with the manifest only; the pin "
            "delta was not checked",
            file=sys.stderr,
        )

    for problem in base_problems:
        print(problem)
    if problems or base_problems:
        for problem in problems:
            print(problem)
        if base_problems:
            print(
                "declared-revisions: the base revision could not be read, so "
                "the pin delta was not checked",
                file=sys.stderr,
            )
        if problems:
            print(
                f"declared-revisions: {len(problems)} problem(s); a declared "
                f"revision needs a plan under plans/implementation/ naming it "
                f"and both pins",
                file=sys.stderr,
            )
        return 1

    exactly, caret = declared(manifest)
    print(
        f"declared-revisions: {len(exactly)} exactly pinned, {len(caret)} caret; "
        f"the table agrees and every moved pin is planned"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
