"""No-signalling checks on the Qu et al. quantum-switch tables (see docs/qu_switch.md).

python scripts/qu_switch.py [--data data/qu_switch] [--out results/qu_switch/no_signalling.json]
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from scipy import stats

from retrosignal import qu_switch as qs

ALPHA = 0.05
FIVE_SIGMA = 2.87e-7  # two-sided p of 5 standard deviations


def run(data: Path) -> dict:
    p, sd = qs.load(data)
    c, n = qs.counts(p, sd)
    primary = qs.t1(c) + qs.t2(c)
    threshold = ALPHA / len(primary)
    flagged = [t.name for t in primary if t.p < threshold]
    strong = [t.name for t in primary if t.p < FIVE_SIGMA]

    sensitivity = {}
    for scale in (0.5, 2.0):
        cs, _ = qs.counts(p, sd, scale=scale)
        sensitivity[f"N x {scale}"] = [asdict(t) for t in qs.t1(cs) + qs.t2(cs)]

    def fisher(tests):
        ps = [t.p for t in tests]
        return float(stats.combine_pvalues(ps, method="fisher").pvalue)

    return {
        "data": str(data),
        "events_per_setting": {qs._key(s): round(float(n[s]), 1) for s in qs.BITS},
        "table_sums": {qs._key(s): round(float(p[s].sum()), 6) for s in qs.BITS},
        "vbc_terms": qs.vbc_terms(p),
        "primary": [asdict(t) for t in primary],
        "bonferroni_threshold": threshold,
        "flagged": flagged,
        "five_sigma": strong,
        "secondary": {
            "fisher_T1": fisher(primary[:2]),
            "fisher_T2": fisher(primary[2:]),
            "sensitivity_to_N": sensitivity,
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=Path("data/qu_switch"))
    ap.add_argument("--out", type=Path, default=Path("results/qu_switch/no_signalling.json"))
    args = ap.parse_args()
    res = run(args.data)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n")
    for t in res["primary"]:
        print(
            f"{t['name']:<24} chi2={t['chi2']:7.2f} dof={t['dof']} p={t['p']:.3g} "
            f"max|d|={t['max_diff']:.4f} max z={t['max_z']:+.2f}"
        )
    print("flagged:", res["flagged"] or "none", "| 5 sigma:", res["five_sigma"] or "none")
    print(
        "VBC terms:",
        [round(x, 4) for x in res["vbc_terms"]],
        "sum",
        round(sum(res["vbc_terms"]), 4),
    )


if __name__ == "__main__":
    main()
