#!/usr/bin/env python3
"""Check both repos are clean and exactly in sync with origin/main.

Run at session start and end. Exit code 1 on any drift.

Usage:
    python tools/sync_check.py
    python tools/sync_check.py --project /path/to/Project-Elyms --prism /path/to/ElymsPrism
    python tools/sync_check.py --no-fetch

Defaults: ~/项目/Project-Elyms and ~/项目/ElymsPrism.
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
    ahead: int
    behind: int
    dirty: list[str]
    fetch_error: str | None
    compare_error: str | None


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


def check(repo: Path, name: str, fetch: bool, timeout: int) -> RepoState:
    if not (repo / ".git").exists():
        raise SystemExit(f"{name}: not a git repo: {repo}")

    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    head = git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
    dirty = [
        line
        for line in git(repo, "status", "--porcelain").stdout.splitlines()
        if line.strip()
    ]

    fetch_error = None
    if fetch:
        try:
            proc = git(repo, "fetch", "--quiet", "origin", timeout=timeout)
            if proc.returncode != 0:
                fetch_error = (proc.stderr or proc.stdout).strip() or (
                    f"git fetch exited {proc.returncode}"
                )
        except subprocess.TimeoutExpired:
            fetch_error = f"git fetch timed out after {timeout}s"

    compare_error = None
    ahead = -1
    behind = -1
    ahead_proc = git(repo, "rev-list", "--count", "origin/main..HEAD")
    behind_proc = git(repo, "rev-list", "--count", "HEAD..origin/main")
    if ahead_proc.returncode == 0 and behind_proc.returncode == 0:
        ahead = int(ahead_proc.stdout.strip() or "0")
        behind = int(behind_proc.stdout.strip() or "0")
    else:
        compare_error = "cannot compare to origin/main; fetch may have failed"

    return RepoState(
        name=name,
        path=repo,
        branch=branch,
        head=head,
        ahead=ahead,
        behind=behind,
        dirty=dirty,
        fetch_error=fetch_error,
        compare_error=compare_error,
    )


def main() -> int:
    home = Path.home()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project",
        type=Path,
        default=home / "项目" / "Project-Elyms",
        help="Project-Elyms 路径",
    )
    parser.add_argument(
        "--prism",
        type=Path,
        default=home / "项目" / "ElymsPrism",
        help="ElymsPrism 路径",
    )
    parser.add_argument("--no-fetch", action="store_true", help="跳过 git fetch")
    parser.add_argument("--timeout", type=int, default=60, help="fetch 超时秒数")
    args = parser.parse_args()

    machine = os.environ.get("ELYMS_MACHINE", platform.node())
    print(f"machine: {machine} ({platform.system()})")
    print()

    states = [
        check(args.project.expanduser(), "Project-Elyms", not args.no_fetch, args.timeout),
        check(args.prism.expanduser(), "ElymsPrism", not args.no_fetch, args.timeout),
    ]

    ok = True
    for state in states:
        print(f"== {state.name}")
        print(f"   path:   {state.path}")
        print(f"   branch: {state.branch}")
        print(f"   head:   {state.head}")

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
            print("   status: clean")

        if state.fetch_error:
            print(f"   FAIL: fetch: {state.fetch_error}")
            ok = False

        if state.compare_error:
            print(f"   FAIL: {state.compare_error}")
            ok = False
        elif state.ahead != 0 or state.behind != 0:
            print(f"   FAIL: ahead {state.ahead} / behind {state.behind}")
            if state.ahead:
                print(f"     push: git -C {state.path} push origin main")
            if state.behind:
                print(f"     pull: git -C {state.path} pull --ff-only")
            ok = False
        else:
            print("   sync:   0 ahead / 0 behind")

        print()

    if not ok:
        print("FAIL: fix the items above before starting or leaving a session.")
        return 1

    print("OK: both repos clean and in sync with origin/main.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
