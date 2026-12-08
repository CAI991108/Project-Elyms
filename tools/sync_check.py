#!/usr/bin/env python3
"""Check this machine's repos are clean and in sync with upstream/main.

Run at session start and end. Exit code 1 on drift.

Topology:
- `upstream` is the canonical repo; local `main` must be 0 ahead / 0 behind
  `upstream/main`.
- `origin` is a personal fork. Its `main` drifts behind upstream by design;
  that drift is reported as WARN and never fails the check.
- A repo that does not exist on this machine is SKIP, not FAIL
  (Windows/Arch split, #34).

Usage:
    python tools/sync_check.py
    python tools/sync_check.py --project /path/to/Project-Elyms --prism /path/to/ElymsPrism
    python tools/sync_check.py --no-fetch

Defaults: `--project` is the repo containing this script; `--prism` is
$ELYMS_PRISM_DIR or ~/项目/ElymsPrism. `ELYMS_MACHINE` labels the machine.
"""

from __future__ import annotations

import argparse
import os
import platform
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class RepoState:
    name: str
    path: Path
    branch: str
    head: str
    ahead: int  # ahead of the authoritative remote
    behind: int  # behind the authoritative remote
    dirty: list[str]
    fetch_errors: list[str]
    compare_error: str | None
    authority: str  # "upstream/main" or "origin/main"
    fork_ahead: int  # origin/main relative to authority; -1 = n/a
    fork_behind: int


def git(repo: Path, *args: str, timeout: int = 60) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        env=env,
    )


def remotes(repo: Path) -> list[str]:
    proc = git(repo, "remote")
    return proc.stdout.split() if proc.returncode == 0 else []


def rev_count(repo: Path, older: str, newer: str) -> int | None:
    """Commits reachable from `newer` but not `older`; None when the ref is missing."""
    proc = git(repo, "rev-list", "--count", f"{older}..{newer}")
    if proc.returncode != 0:
        return None
    return int(proc.stdout.strip() or "0")


def check(repo: Path, name: str, fetch: bool, timeout: int) -> RepoState:
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    head = git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
    dirty = [
        line
        for line in git(repo, "status", "--porcelain").stdout.splitlines()
        if line.strip()
    ]

    names = remotes(repo)
    authority_remote = "upstream" if "upstream" in names else "origin"
    authority = f"{authority_remote}/main"

    fetch_errors: list[str] = []
    if fetch:
        for remote in ("upstream", "origin"):
            if remote not in names:
                continue
            try:
                proc = git(repo, "fetch", "--quiet", remote, timeout=timeout)
                if proc.returncode != 0:
                    detail = (proc.stderr or proc.stdout).strip()
                    fetch_errors.append(
                        f"{remote}: {detail or f'git fetch exited {proc.returncode}'}"
                    )
            except subprocess.TimeoutExpired:
                fetch_errors.append(f"{remote}: git fetch timed out after {timeout}s")

    ahead = rev_count(repo, authority, "HEAD")
    behind = rev_count(repo, "HEAD", authority)
    compare_error = None
    if ahead is None or behind is None:
        compare_error = f"cannot compare to {authority}; fetch may have failed"
        ahead = behind = -1

    fork_ahead = fork_behind = -1
    if authority_remote == "upstream" and "origin" in names:
        behind_proc = rev_count(repo, "origin/main", "upstream/main")
        ahead_proc = rev_count(repo, "upstream/main", "origin/main")
        if behind_proc is not None and ahead_proc is not None:
            fork_behind, fork_ahead = behind_proc, ahead_proc

    return RepoState(
        name=name,
        path=repo,
        branch=branch,
        head=head,
        ahead=ahead,
        behind=behind,
        dirty=dirty,
        fetch_errors=fetch_errors,
        compare_error=compare_error,
        authority=authority,
        fork_ahead=fork_ahead,
        fork_behind=fork_behind,
    )


def resolve_project(value: Path | None) -> Path:
    if value is not None:
        return value
    return Path(__file__).resolve().parents[1]


def resolve_prism(value: Path | None) -> Path:
    if value is not None:
        return value
    env = os.environ.get("ELYMS_PRISM_DIR")
    if env:
        return Path(env)
    return Path.home() / "项目" / "ElymsPrism"


def report(state: RepoState) -> bool:
    ok = True
    print(f"== {state.name}")
    print(f"   path:       {state.path}")
    print(f"   branch:     {state.branch}")
    print(f"   head:       {state.head}")
    print(f"   authority:  {state.authority}")

    if state.branch != "main":
        print(f"   FAIL: branch is {state.branch}, expected main")
        ok = False

    if state.dirty:
        print(f"   FAIL: working tree is dirty ({len(state.dirty)} entries)")
        for line in state.dirty[:10]:
            print(f"     {line}")
        if len(state.dirty) > 10:
            print(f"     ... {len(state.dirty) - 10} more")
        ok = False
    else:
        print("   status:     clean")

    for error in state.fetch_errors:
        print(f"   FAIL: fetch: {error}")
        ok = False

    if state.compare_error:
        print(f"   FAIL: {state.compare_error}")
        ok = False
    elif state.ahead != 0 or state.behind != 0:
        print(f"   FAIL: {state.ahead} ahead / {state.behind} behind {state.authority}")
        if state.ahead:
            if state.authority.startswith("upstream/"):
                print("     ahead of upstream/main: land through a PR; do not push main")
            else:
                print(f"     push: git -C {state.path} push origin main")
        if state.behind:
            print(f"     pull: git -C {state.path} pull --ff-only {state.authority} main")
        ok = False
    else:
        print(f"   sync:       0 ahead / 0 behind {state.authority}")

    if state.fork_behind >= 0 or state.fork_ahead >= 0:
        if state.fork_ahead == 0 and state.fork_behind == 0:
            print("   fork:       origin/main in sync")
        else:
            print(
                f"   fork:       origin/main {state.fork_behind} behind / "
                f"{state.fork_ahead} ahead (WARN; fork drift is expected, "
                "sync with: git push origin upstream/main:main)"
            )

    print()
    return ok


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        # Keep non-ASCII default paths readable on Windows consoles.
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    home = Path.home()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project",
        type=Path,
        default=None,
        help=f"Project-Elyms path (default: this repo, {resolve_project(None)})",
    )
    parser.add_argument(
        "--prism",
        type=Path,
        default=None,
        help=(
            "ElymsPrism path (default: $ELYMS_PRISM_DIR or "
            f"{home / '项目' / 'ElymsPrism'})"
        ),
    )
    parser.add_argument("--no-fetch", action="store_true", help="skip git fetch")
    parser.add_argument("--timeout", type=int, default=60, help="fetch timeout seconds")
    args = parser.parse_args()

    project = resolve_project(args.project).expanduser()
    prism = resolve_prism(args.prism).expanduser()

    machine = os.environ.get("ELYMS_MACHINE", platform.node())
    print(f"machine: {machine} ({platform.system()})")
    print()

    ok = True
    checked = skipped = 0
    for path, name in ((project, "Project-Elyms"), (prism, "ElymsPrism")):
        if not path.exists():
            print(f"== {name}")
            print(f"   SKIP: not present on this machine ({path})")
            print("   pass --prism / set ELYMS_PRISM_DIR if it lives elsewhere")
            print()
            skipped += 1
            continue
        if not (path / ".git").exists():
            print(f"== {name}")
            print(f"   FAIL: not a git repo: {path}")
            print()
            ok = False
            continue
        checked += 1
        ok = report(check(path, name, not args.no_fetch, args.timeout)) and ok

    if not ok:
        print("FAIL: fix the items above before starting or leaving a session.")
        return 1

    summary = f"OK: {checked} repo(s) clean and in sync"
    if skipped:
        summary += f"; {skipped} skipped on this machine"
    print(summary + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
