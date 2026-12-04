"""Post-hoc analyses of the Qu et al. tables, run after the pre-registered checks.

Not pre-registered (see the result section of docs/qu_switch.md).

    python scripts/qu_switch_posthoc.py
"""

from __future__ import annotations

import itertools
import json
from pathlib import Path

import numpy as np

from retrosignal import qu_switch as qs

R = (0, 1)


def main() -> None:
    p, sd = qs.load(Path("data/qu_switch"))
    c, n = qs.counts(p, sd)

    rare, main_cells, shifts = [], [], []
    for x1, x2, z in itertools.product(R, repeat=3):
        k = np.array([c[x1, x2, y, z].sum(axis=2).ravel() for y in R])
        tot = k.sum(1)
        f = k / tot[:, None]
        pooled = k.sum(0) / tot.sum()
        se = np.sqrt(pooled * (1 - pooled) * (1 / tot[0] + 1 / tot[1]))
        for zz, q in zip((f[1] - f[0]) / se, pooled, strict=True):
            (rare if q < 0.02 else main_cells).append(float(zz))
        for name, axes in (("a1", (1, 2, 3)), ("a2", (0, 2, 3)), ("c", (0, 1, 2))):
            m = np.array([c[x1, x2, y, z].sum(axis=axes)[1] for y in R]) / tot
            q = (m * tot).sum() / tot.sum()
            s = np.sqrt(q * (1 - q) * (1 / tot[0] + 1 / tot[1]))
            shifts.append(
                {
                    "x1x2z": f"{x1}{x2}{z}",
                    "party": name,
                    "diff": float(m[1] - m[0]),
                    "z": float((m[1] - m[0]) / s),
                }
            )

    eps, vbc_min, near = qs.nearest_no_signalling(p)

    # Calibration: the nearest no-signalling table, resampled at the inferred N.
    rng = np.random.default_rng(20261204)
    null_eps = []
    for _ in range(50):
        obs = np.zeros_like(p)
        for s in qs.BITS:
            k = int(round(n[s]))
            q = near[s].ravel() / near[s].sum()
            obs[s] = rng.multinomial(k, q).reshape(2, 2, 2, 2) / k
        null_eps.append(qs.nearest_no_signalling(obs)[0])

    out = {
        "note": "post hoc, not pre-registered",
        "cell_z_sd": {
            "rare_cells_p_lt_0.02": [len(rare), float(np.std(rare))],
            "main_cells": [len(main_cells), float(np.std(main_cells))],
        },
        "single_party_shifts_with_y": shifts,
        "max_abs_single_party_z": max(abs(s["z"]) for s in shifts),
        "nearest_no_signalling": {
            "eps_total_variation": eps,
            "min_vbc_within_eps": vbc_min,
            "vbc_observed": float(qs.vbc_weights() @ p.ravel()),
        },
        "null_eps": {
            "median": float(np.median(null_eps)),
            "p95": float(np.quantile(null_eps, 0.95)),
            "max": float(np.max(null_eps)),
            "runs": len(null_eps),
        },
    }
    path = Path("results/qu_switch/posthoc.json")
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "single_party_shifts_with_y"}, indent=2))


if __name__ == "__main__":
    main()
