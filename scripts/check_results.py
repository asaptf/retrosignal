"""Compare a freshly generated results.json with the committed one.

    python scripts/check_results.py committed.json results/results.json

Seeded simulations are bit-identical on one platform but may differ in the
last digits across BLAS builds or Qiskit versions, so numbers are compared
with a tolerance rather than byte for byte.
"""

from __future__ import annotations

import json
import math
import sys


def walk(a, b, path="") -> list[str]:
    if isinstance(a, dict):
        if set(a) != set(b):
            return [f"{path}: keys differ"]
        return [e for k in a for e in walk(a[k], b[k], f"{path}.{k}")]
    if isinstance(a, list):
        if len(a) != len(b):
            return [f"{path}: lengths differ"]
        return [
            e for i, (x, y) in enumerate(zip(a, b, strict=True)) for e in walk(x, y, f"{path}[{i}]")
        ]
    if isinstance(a, float | int) and not isinstance(a, bool):
        if not math.isclose(a, b, rel_tol=0.02, abs_tol=0.005):
            return [f"{path}: {a} != {b}"]
        return []
    return [] if a == b else [f"{path}: {a!r} != {b!r}"]


if __name__ == "__main__":
    old, new = (json.load(open(p)) for p in sys.argv[1:3])
    errors = walk(old, new)
    for e in errors:
        print("MISMATCH", e)
    print("results match" if not errors else f"{len(errors)} mismatches")
    sys.exit(1 if errors else 0)
