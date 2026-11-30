"""How well can low-ell EE polarisation tell a primordial deficit from a shift
in tau? A forecast on noiseless mock data (Phase 3, before any real EE data).

    python scripts/phase3_forecast.py

For each experiment (a Planck-lowE-like one and a cosmic-variance-limited,
LiteBIRD-like one) and each deficit model taken from the temperature-only fit
(results/phase3/*_tt.json), it builds the expected EE spectrum for l = 2..29
with the deficit present ("truth"), then fits a model WITHOUT a deficit to it,
with tau (and As at fixed As*exp(-2 tau)) free. The minimum chi^2 of that wrong
model is the expected Delta chi^2 by which EE alone would prefer the true
deficit: the discriminating power of the experiment.

Noise: Gaussian band powers, var(C_l) = 2 (C_l + N)^2 / ((2l+1) f_sky), white
N. For the Planck-like case N is set so that the same Fisher calculation gives
sigma(tau) = 0.0086, the published lowE-only uncertainty; for the LiteBIRD-like
case N = 0 and f_sky = 0.7.

The real Planck EE likelihood is not used here.
"""

from __future__ import annotations

import json
from pathlib import Path

import camb
import numpy as np
from scipy.optimize import brentq, minimize_scalar

from retrosignal.cosmo import K_MAX, K_MIN, N_K, primordial_pk

ROOT = Path(__file__).resolve().parents[1]
BG = {"ombh2": 0.02237, "omch2": 0.1200, "H0": 67.36}
LMIN, LMAX = 2, 29
ELL = np.arange(LMIN, LMAX + 1)
TAU0, LOGA0, NS0 = 0.0544, 3.044, 0.9649
AS_E2TAU = 1e-10 * np.exp(LOGA0) * np.exp(-2 * TAU0)  # fixed by high-ell data


def ee(tau: float, model: str = "none", kc_inv: float = 360.0, beta: float = 1.0, **kw):
    """EE C_l (muK^2) for l = 2..29, with As tied to tau through As e^{-2 tau}."""
    pars = camb.set_params(**BG, tau=tau, lmax=60)
    k = np.logspace(np.log10(K_MIN), np.log10(K_MAX), N_K)
    As = AS_E2TAU * np.exp(2 * tau)
    pk = primordial_pk(k, As, NS0, model, kc=1 / kc_inv, beta=beta, **kw)
    pars.set_initial_power_table(k, pk)
    pars.InitPower.effective_ns_for_nonlinear = NS0
    res = camb.get_results(pars)
    cl = res.get_cmb_power_spectra(pars, CMB_unit="muK", raw_cl=True)["total"]
    return cl[LMIN : LMAX + 1, 1]


def variance(cl, noise, fsky):
    return 2 * (cl + noise) ** 2 / ((2 * ELL + 1) * fsky)


def sigma_tau(noise, fsky, dtau=1e-3):
    d = (ee(TAU0 + dtau) - ee(TAU0 - dtau)) / (2 * dtau)
    fisher = np.sum(d**2 / variance(ee(TAU0), noise, fsky))
    return 1 / np.sqrt(fisher)


def chi2(data, model_cl, noise, fsky):
    return float(np.sum((data - model_cl) ** 2 / variance(model_cl, noise, fsky)))


def discrimination(truth_kw, noise, fsky):
    """min over tau of chi^2(no-deficit model | expected data from truth)."""
    data = ee(truth_kw.pop("tau"), **truth_kw)
    res = minimize_scalar(
        lambda t: chi2(data, ee(t), noise, fsky), bounds=(0.02, 0.15), method="bounded"
    )
    return float(res.fun), float(res.x)


def main() -> None:
    cl0 = ee(TAU0)
    planck_fsky = 0.5
    n_planck = brentq(lambda n: sigma_tau(n, planck_fsky) - 0.0086, 1e-6, 1.0)
    experiments = {
        "planck_lowE_like": {"noise": n_planck, "fsky": planck_fsky},
        "litebird_like": {"noise": 0.0, "fsky": 0.7},
    }
    for e in experiments.values():
        e["sigma_tau"] = sigma_tau(e["noise"], e["fsky"])

    truths = {}
    for name in ("jump", "atan1"):
        best = json.loads((ROOT / "results" / "phase3" / f"{name}_tt.json").read_text())["best"]
        kw = {"kc_inv": best["kc_inv_Mpc"]}
        if name == "jump":
            kw |= {"model": "jump", "beta": best["beta"]}
        else:
            kw |= {"model": "atan", "beta": 0.0, "alpha": 1.0, "lam": 1.0}
        # Truth: the deficit is real and tau is whatever makes the EE bump look
        # like Planck's lowE (the published tau of 0.054 is public knowledge).
        tau_true = brentq(lambda t, kw=kw: np.sum(ee(t, **kw)[:8]) - np.sum(cl0[:8]), 0.03, 0.2)
        truths[name] = {**kw, "tau": tau_true}

    out = {"experiments": experiments, "truths": truths, "results": {}}
    for tname, truth in truths.items():
        for ename, e in experiments.items():
            dchi2, tau_fit = discrimination(dict(truth), e["noise"], e["fsky"])
            out["results"][f"{tname}/{ename}"] = {
                "delta_chi2_EE": dchi2,
                "tau_of_wrong_fit": tau_fit,
                "tau_true": truth["tau"],
            }
            print(
                f"{tname:6s} {ename:17s} sigma_tau={e['sigma_tau']:.4f} "
                f"tau_true={truth['tau']:.4f} wrong-fit tau={tau_fit:.4f} "
                f"Delta chi2_EE={dchi2:.3f}",
                flush=True,
            )

    path = ROOT / "results" / "phase3" / "forecast.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
