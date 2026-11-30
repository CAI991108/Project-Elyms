"""Contract v2 canonical helpers shared by tools/gen and tools/funnel.

The canonical byte sequences are defined in ElymsPrism docs/CONTRACT.md §5. This
module is the single implementation on this side of the boundary; scripts import it
instead of re-deriving the serialization. Standard library only.
"""

from __future__ import annotations

import hashlib

CONTRACT_VERSION = "2.0"
FRAME_PATTERN = "frames/%04d.ppm"


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def digest_pairs(pairs):
    """sha256 of "{name} {value}\n" lines, in the order given."""
    digest = hashlib.sha256()
    for name, value in pairs:
        digest.update(("%s %s\n" % (name, value)).encode("utf-8"))
    return digest.hexdigest()


def unit_digest(frame_pairs):
    """frame_pairs: (frame filename, sha256) pairs. Sorted per CONTRACT §5."""
    return digest_pairs(sorted(frame_pairs))


def bundle_digest(unit_pairs):
    """unit_pairs: (slug, unit sha256) pairs. Sorted per CONTRACT §5."""
    return digest_pairs(sorted(unit_pairs))
