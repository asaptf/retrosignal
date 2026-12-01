# Phase 3: the one positive hint on Route A, checked on Planck 2018

The bounds map (`docs/bounds.md`) found a single positive hint on Route A: a
deficit of primordial power on the largest scales that Vitenti, Peter and
Valentini (VPV; PRD 100, 043506 (2019)) fitted to Planck 2015 data with
spectra motivated by quantum non-equilibrium. This page checks that hint on
Planck 2018 data and asks whether low-ℓ polarisation could test it.

Reproduce:

```bash
pip install -e ".[cosmo]"   # camb, cobaya
cobaya-install planck_2018_lowl.TT planck_2018_lowl.EE \
  planck_2018_highl_plik.TT_lite_native planck_2018_highl_plik.TTTEEE_lite_native \
  -p ~/cobaya_packages
python scripts/phase3_profile.py --model jump  --data tt
python scripts/phase3_profile.py --model atan1 --data tt
python scripts/phase3_forecast.py
python scripts/phase3_profile.py --model jump  --data ttee
python scripts/phase3_profile.py --model atan1 --data ttee
```

Output in `results/phase3/`; the spectra are in `src/retrosignal/cosmo.py`.

## Models

P(k) = ξ(k)·A_s (k/k*)^(n_s−1), k* = 0.05 Mpc⁻¹, with ξ from VPV:

* **jump**: ξ = β below k_c and 1 above (a logistic step of width 0.02 in
  ln k);
* **atan1**: VPV's Eq. 8 with λ = 1, α = 1, β = 0, the one-parameter form of
  the quantum-relaxation spectrum.

## Method and its limits

For each 1/k_c on a log grid (50 Mpc to 20 Gpc, 24 points) we minimise
−2 ln L over ln(10¹⁰A_s), n_s, τ and, for the jump, β. Γ =
χ²_min(no deficit) − χ²_min(deficit). Each minimisation is the best of
several Nelder–Mead runs (from the no-deficit optimum, from a generic deficit
and from the previous grid point), each restarted once from its own optimum;
for the jump, which contains the null exactly at β = 1, all grid values come
out with Γ ≥ 0. We report the best grid values; they are not refined between
grid points. For atan1 at small 1/k_c the deficit covers almost all scales
and the likelihood rejects the spectrum outright; those grid points are
excluded configurations, not optimiser failures.

Likelihoods (Planck 2018, native Python versions in Cobaya):

* **TT**: low-ℓ Commander TT (ℓ = 2–29) + high-ℓ plik-lite TT;
* **TT+EE**: low-ℓ TT + low-ℓ SimAll EE + high-ℓ plik-lite TTTEEE.

Simplifications a cosmologist would note: the background (ω_b, ω_c, H₀) and
the Planck calibration are fixed at the Planck 2018 best fit, so every Γ is
conditional on them (VPV sampled all parameters); plik-lite is a
foreground-marginalised compression; Planck 2018 has no low-ℓ TE likelihood.
The statistical significance of Γ has **not** been calibrated: the jump's
null sits at the boundary β = 1 where k_c is undefined, atan1 approaches its
null only as k_c → 0, and a scan over k_c is a look-elsewhere search, so the
usual χ² conversions do not apply. Calibrating it would require repeating
the scan on simulated skies. Planck 2018 also observes the same large-scale
sky as Planck 2015, so the two data releases are not independent tests.

## 1. The hint reproduces on Planck 2018 temperature

| Model | Planck 2018 TT (this work) | Planck 2015 TT (VPV) |
|---|---|---|
| jump | Γ = 5.7 at 1/k_c ≈ 310 Mpc, β = 0.82 | Γ = 6.8 at 360 Mpc, β = 0.78 |
| atan1 | Γ = 4.1 at 1/k_c ≈ 5.4 Gpc | Γ = 5.5 at 3.6 Gpc |

In temperature-only fits τ moves to about 0.12 (0.10 even without a
deficit), well above the polarisation value of about 0.05: without
polarisation, τ and the amplitude are poorly fixed.

## 2. Could low-ℓ polarisation tell a deficit from a shift in τ?

The reionisation bump in EE comes from the same large scales as the deficit
and grows roughly as τ²·P(k), so a deficit looks much like a smaller τ. We
quantified this on noiseless mock data before using any real EE likelihood
(`scripts/phase3_forecast.py`). For each model we took one fiducial "truth"
(the temperature-only best fit, with τ chosen so that the summed EE power over
ℓ = 2–9 equals that of a no-deficit spectrum with τ = 0.054), computed its
expected EE spectrum for ℓ = 2–29, and fitted a no-deficit spectrum to it with
τ free and A_s tied to τ through a fixed A_s e^{−2τ} (an assumption that
imports high-ℓ information). The figure of merit is the minimum quadratic
distance Δ = Σ_ℓ (C_ℓ^truth − C_ℓ^fit)² / var_ℓ with Gaussian band-power
variance var_ℓ = 2(C_ℓ + N)²/((2ℓ+1) f_sky) and white noise N. This is a
measure of shape sensitivity under these assumptions, not a likelihood.

| Mock experiment | jump | atan1 |
|---|---|---|
| Planck-lowE-like (N tuned so a Fisher σ(τ) = 0.0086, f_sky = 0.5) | Δ = 0.03 | Δ = 0.29 |
| Cosmic-variance-limited, LiteBIRD-like (N = 0, f_sky = 0.7; σ(τ) = 0.0023) | Δ = 5.1 | Δ = 1.7 |

Under these assumptions the expected discrimination from Planck's low-ℓ EE
is weak, so we did not register an EE test: no outcome could have changed the
conclusion. The calculation omits low-ℓ TE, ℓ > 29 and any marginalisation
over A_s beyond the fixed A_s e^{−2τ}.

## 3. What the combined Planck 2018 data give (descriptive)

| Model | Γ, TT only | Γ, TT + EE |
|---|---|---|
| jump | 5.7 | 3.3 at 1/k_c ≈ 400 Mpc, β = 0.85, τ = 0.058 |
| atan1 | 4.1 | 1.1 at 1/k_c ≈ 12 Gpc, τ = 0.058 |

Adding low-ℓ EE and high-ℓ TE/EE together lowers both the fitted τ and Γ;
these fits do not separate how much each likelihood contributes. The likely
reading is that, without polarisation, the freedom in τ and the amplitude
carried part of the temperature improvement.

## 4. Verdict

* The hint is present in Planck 2018 temperature at a level similar to
  Planck 2015 and weakens when polarisation is added; its significance is
  uncalibrated, and it is consistent with a statistical fluctuation and with
  other explanations of the low-ℓ deficit.
* Under our simplified forecast, Planck's low-ℓ polarisation cannot test it
  further.
* Even if real, quantum non-equilibrium in pilot-wave theory would give
  signalling along the preferred foliation, not a message to the past.

Under the project's stop rule, Phase 3 closes as *not testable with current
data*.

## 5. A forecast recorded for LiteBIRD

For one fiducial point, 1/k_c = 310 Mpc, β = 0.820 and true τ = 0.0610, our
zero-noise, 70%-sky EE mock (ℓ = 2–29, A_s e^{−2τ} fixed) gives a minimum
quadratic distance of 5.1 for a no-deficit fit, and that fit returns
τ = 0.0563, below the true value. If a deficit of this kind is primordial, a
cosmic-variance-limited EE measurement would therefore show a modest shape
preference for it, and τ inferred from EE under a no-deficit spectrum would be
biased low by about 0.005. Testing that bias needs an independent optical-depth
estimate with sufficient precision and controlled systematics. This forecast
is recorded in the public repository (commit `2ff5180`, 30 November 2026)
and archived on Zenodo with release 0.3.0,
[doi:10.5281/zenodo.24707410](https://doi.org/10.5281/zenodo.24707410), before any
LiteBIRD data exist.
