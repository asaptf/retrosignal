"""Profile likelihood of a primordial large-scale deficit (Phase 3).

    python scripts/phase3_profile.py --model jump --data tt
    python scripts/phase3_profile.py --model atan1 --data tt

For each 1/kc on a log grid, minimises -2 ln L over the free parameters and
reports Gamma(kc) = chi2_min(no deficit) - chi2_min(deficit). The background
cosmology (ombh2, omch2, H0) is fixed at the Planck 2018 best fit; As, ns and
tau are refitted, and so is beta for the jump model.

``--data tt`` uses only temperature: Planck 2018 low-ell TT (Commander,
2 <= l <= 29) and high-ell plik-lite TT. It does not read the low-ell EE
likelihood, which is reserved for the pre-registered test (docs/phase3.md).

Output: results/phase3/<model>_<data>.json
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
from cobaya.model import get_model
from scipy.optimize import minimize

from retrosignal.cosmo import DeficitPrimordialPk

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = str(Path.home() / "cobaya_packages")
FIXED = {"ombh2": 0.02237, "omch2": 0.1200, "H0": 67.36, "A_planck": 1.0}
DATA = {
    "tt": ["planck_2018_lowl.TT", "planck_2018_highl_plik.TT_lite_native"],
    "ttee": [
        "planck_2018_lowl.TT",
        "planck_2018_lowl.EE",
        "planck_2018_highl_plik.TTTEEE_lite_native",
    ],
}
START = {"logA": 3.044, "ns": 0.9649, "tau": 0.0544, "beta": 0.8}
BOUNDS = {"logA": (2.8, 3.3), "ns": (0.9, 1.03), "tau": (0.01, 0.15), "beta": (0.0, 1.0)}


def build(model: str, data: str):
    params = dict(FIXED)
    sampled = ["logA", "ns", "tau"]
    theory_model, extra = model, {}
    if model == "jump":
        sampled.append("beta")
    elif model == "atan1":
        theory_model, extra = "atan", {"alpha": 1.0, "lam": 1.0}
        params["beta"] = 0.0
    elif model == "none":
        theory_model = "none"
        params["beta"] = 1.0
    for name in sampled:
        params[name] = {"prior": {"min": BOUNDS[name][0], "max": BOUNDS[name][1]}}
    params["logA"]["drop"] = True
    params["As"] = {"value": "lambda logA: 1e-10 * np.exp(logA)"}
    params["kc_inv"] = {"prior": {"min": 1.0, "max": 1e6}}
    info = {
        "likelihood": {name: None for name in DATA[data]},
        "theory": {
            "camb": {"external_primordial_pk": True},
            "pk": {"external": DeficitPrimordialPk, "model": theory_model, **extra},
        },
        "params": params,
        "packages_path": PACKAGES,
        "debug": False,
    }
    return get_model(info), sampled


def chi2_min(model, sampled, kc_inv, starts):
    """Best of several Nelder-Mead runs, each restarted once from its optimum."""

    def f(x):
        point = dict(zip(sampled, x, strict=True))
        for name, val in point.items():
            lo, hi = BOUNDS[name]
            if not lo <= val <= hi:
                return 1e10
        point["kc_inv"] = kc_inv
        val = -2 * float(np.sum(model.loglikes(point, as_dict=False)[0]))
        return val if np.isfinite(val) else 1e10  # spectra the likelihood rejects

    best_val, best_x = np.inf, None
    for st in starts:
        x0 = [st[n] for n in sampled]
        for _ in range(2):  # restart Nelder-Mead from its own optimum once
            res = minimize(
                f, x0, method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-3, "maxfev": 400}
            )
            x0 = list(res.x)
        if res.fun < best_val:
            best_val, best_x = float(res.fun), res.x
    return best_val, dict(zip(sampled, map(float, best_x), strict=True))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=["jump", "atan1"], required=True)
    ap.add_argument("--data", choices=list(DATA), default="tt")
    ap.add_argument("--n", type=int, default=24)
    ap.add_argument("--kmin-inv", type=float, default=50.0, help="smallest 1/kc, Mpc")
    ap.add_argument("--kmax-inv", type=float, default=2e4, help="largest 1/kc, Mpc")
    args = ap.parse_args()

    t0 = time.time()
    base, base_sampled = build("none", args.data)
    chi2_base, best_base = chi2_min(
        base, base_sampled, 360.0, [START, dict(START, tau=0.09, logA=3.12)]
    )
    print(f"no deficit: chi2 = {chi2_base:.3f} {best_base}", flush=True)

    model, sampled = build(args.model, args.data)
    grid = np.logspace(np.log10(args.kmin_inv), np.log10(args.kmax_inv), args.n)
    rows, prev = [], None
    for kc_inv in grid:
        # Starts: the no-deficit optimum (with beta = 1 the jump model is
        # exactly the null, so Gamma >= 0 up to tolerance), a generic deficit,
        # and the optimum at the previous grid point.
        starts = [dict(START, **best_base, beta=1.0), dict(START, **best_base, beta=0.8)]
        if prev is not None:
            starts.append(dict(START, **prev))
        chi2, best = chi2_min(model, sampled, float(kc_inv), starts)
        prev = best
        if chi2 >= 1e9:  # every start rejected: an excluded configuration
            rows.append(
                {"kc_inv_Mpc": float(kc_inv), "chi2": None, "gamma": None, "excluded": True}
            )
            continue
        rows.append({"kc_inv_Mpc": float(kc_inv), "chi2": chi2, "gamma": chi2_base - chi2, **best})
        print(f"1/kc = {kc_inv:9.1f} Mpc  Gamma = {chi2_base - chi2:6.2f}  {best}", flush=True)

    best_row = max((r for r in rows if r["gamma"] is not None), key=lambda r: r["gamma"])
    out = {
        "model": args.model,
        "data": DATA[args.data],
        "fixed": FIXED,
        "chi2_no_deficit": chi2_base,
        "best_no_deficit": best_base,
        "profile": rows,
        "best": best_row,
        "seconds": round(time.time() - t0, 1),
    }
    path = ROOT / "results" / "phase3" / f"{args.model}_{args.data}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2) + "\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
