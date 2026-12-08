#!/usr/bin/env python3
"""Check that relative Markdown links resolve to existing paths.

Only relative links are checked; http(s)/mailto/data and anchor-only links are
skipped. Fenced code blocks are ignored. Exit code 1 when a link is broken.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", ".agents", "work", "node_modules"}
LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^)\s]+))")
FENCE_RE = re.compile(r"^\s*(```|~~~)")


def markdown_files():
    for path in ROOT.rglob("*.md"):
        rel = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        yield path


def links(text: str):
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), 1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in LINK_RE.finditer(line):
            yield lineno, match.group(1) or match.group(2)


def is_external(target: str) -> bool:
    return target.startswith(("#", "http://", "https://", "mailto:", "data:"))


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    checked = 0
    broken: list[tuple[Path, int, str]] = []
    for md in markdown_files():
        text = md.read_text(encoding="utf-8", errors="replace")
        for lineno, target in links(text):
            if is_external(target):
                continue
            target = unquote(target.split("#", 1)[0])
            if not target:
                continue
            checked += 1
            if not (md.parent / target).resolve().exists():
                broken.append((md.relative_to(ROOT), lineno, target))

    for rel, lineno, target in broken:
        print(f"{rel}:{lineno}: broken link: {target}")

    if broken:
        print(f"FAIL: {len(broken)} broken link(s) of {checked} checked.")
        return 1

    print(f"OK: {checked} relative link(s) checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
