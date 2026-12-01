"""Reproduce Table S-II of the NIST supplement from the processed data.

    python scripts/nist_table_s2.py [--data ~/data/nist-bell]

Writes results/nist/table_s2.json with the published and recomputed 4x4
tables (first 177,358,351 trials of Classical XOR 3, laser slots 4-8).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from retrosignal import nist

ROOT = Path(__file__).resolve().parents[1]
RUN = "02_31_CH_pockel_100kHz.run.ClassicalRNGXOR_3"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(Path.home() / "data" / "nist-bell"))
    args = ap.parse_args()
    run = nist.load(Path(args.data) / f"{RUN}.build.hdf5", [4, 5, 6, 7, 8])
    n = int(nist.TABLE_S2.sum())
    t = nist.table(run, slice(0, n))
    out = {
        "run": RUN,
        "trials": n,
        "slots": [4, 5, 6, 7, 8],
        "rows": ["ab", "ab'", "a'b", "a'b'"],
        "columns": ["++", "+0", "0+", "00"],
        "published": nist.TABLE_S2.tolist(),
        "recomputed": t.tolist(),
        "identical": bool((t == nist.TABLE_S2).all()),
    }
    path = ROOT / "results" / "nist" / "table_s2.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print("identical:", out["identical"], "->", path)


if __name__ == "__main__":
    main()
