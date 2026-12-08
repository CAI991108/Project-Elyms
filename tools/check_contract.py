#!/usr/bin/env python3
"""Golden checks for `tools/contract.py` (Contract v2 canonical bytes).

The canonical byte sequences are defined in ElymsPrism `docs/CONTRACT.md` §5;
`tools/contract.py` is the single implementation on this side of the boundary.
Each digest is re-derived here with plain hashlib and compared with the module,
plus a few frozen literal digests. When a frozen value changes, the contract
changed: update ElymsPrism `docs/CONTRACT.md` §5 in the same change.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contract  # noqa: E402

# Frozen 2026-12-08 against CONTRACT v2 §5; see module docstring.
FROZEN = {
    "sha256_bytes_empty": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "digest_pairs_a1": "6a03830a1811a4a0f43d6bf891c9461728aa0f1b49f389fcdc8b36e67e6560c2",
    "unit_digest": "cff3ac7401a64a6c727cb8cce9fe0a8ba6cdff22de98dd434bf6b28a943555f8",
    "bundle_digest": "c74c52c08acd2fa4c607c260aaf7795e7e759817766649d151776832884790fd",
}


def reference(pairs) -> str:
    """Independent re-derivation of "{name} {value}\\n" digests."""
    digest = hashlib.sha256()
    for name, value in pairs:
        digest.update(("%s %s\n" % (name, value)).encode("utf-8"))
    return digest.hexdigest()


def main() -> int:
    failures: list[str] = []

    def expect(label: str, actual: str, expected: str) -> None:
        if actual != expected:
            failures.append(f"{label}: {actual!r} != {expected!r}")

    expect("CONTRACT_VERSION", contract.CONTRACT_VERSION, "2.0")
    expect("FRAME_PATTERN % 1", contract.FRAME_PATTERN % 1, "frames/0001.ppm")
    expect("FRAME_PATTERN % 42", contract.FRAME_PATTERN % 42, "frames/0042.ppm")

    pairs = [("a", "1"), ("b", "2")]
    expect("digest_pairs", contract.digest_pairs(pairs), reference(pairs))
    reversed_pairs = list(reversed(pairs))
    expect(
        "digest_pairs keeps given order",
        contract.digest_pairs(reversed_pairs),
        reference(reversed_pairs),
    )

    frames = [("frames/0001.ppm", "b" * 64), ("frames/0000.ppm", "a" * 64)]
    expect("unit_digest sorts frames", contract.unit_digest(frames), reference(sorted(frames)))

    units = [("shot1", "2" * 64), ("shot0", "1" * 64)]
    expect("bundle_digest sorts units", contract.bundle_digest(units), reference(sorted(units)))

    empty = b""
    expect("sha256_bytes", contract.sha256_bytes(empty), hashlib.sha256(empty).hexdigest())
    here = Path(__file__)
    expect(
        "sha256_file",
        contract.sha256_file(here),
        hashlib.sha256(here.read_bytes()).hexdigest(),
    )

    expect("frozen sha256_bytes_empty", contract.sha256_bytes(empty), FROZEN["sha256_bytes_empty"])
    expect(
        "frozen digest_pairs_a1",
        contract.digest_pairs([("a", "1")]),
        FROZEN["digest_pairs_a1"],
    )
    expect("frozen unit_digest", contract.unit_digest(frames), FROZEN["unit_digest"])
    expect("frozen bundle_digest", contract.bundle_digest(units), FROZEN["bundle_digest"])

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1

    print("OK: contract v2 canonical bytes match reference and frozen digests.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
