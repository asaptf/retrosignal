# Phase 1: how wide is the gap? A map of experimental bounds

Route A of the paper asks whether quantum theory itself could allow
signalling: through nonlinear evolution, a violation of the Born rule, or
quantum non-equilibrium. A related family of models explains Bell
correlations by a finite-speed influence in a preferred frame. This page
collects the experimental bounds on each, as of November 2026, and applies the
stop rule of the project plan: *close the route if the bounds leave no gap we
can measure*.

Every entry was checked against an abstract or full text on a primary or
official page (journal, arXiv, INSPIRE, Crossref, Europe PMC). Where only part
of a claim could be checked, the entry says so. Numbers are quoted as the
sources state them; conversions are marked. Figure:
[`figures/fig7_bounds.png`](../figures/fig7_bounds.png), produced by
`scripts/plot_bounds.py`.

![Bounds](../figures/fig7_bounds.png)

## 1. Nonlinear quantum mechanics

Nonlinear evolution of the Weinberg type allows superluminal signalling
through entanglement (Gisin 1990; Polchinski 1991). Two families of bounds
exist, and their numbers **cannot be compared**: they bound different
quantities in different models.

**Weinberg's parametrisation** (Weinberg, PRL 62, 485 (1989); Ann. Phys. 194,
336 (1989)): a nonlinear energy term, quoted as a fraction of the binding
energy per nucleon.

| Experiment | System | Bound as stated |
|---|---|---|
| Bollinger et al., PRL 63, 1031 (1989) | ⁹Be⁺ hyperfine, Penning trap | < 4×10⁻²⁷ of the binding energy per nucleon |
| Chupp & Hoare, PRL 64, 2261 (1990) | ²¹Ne free precession | < 1.6×10⁻²⁶ of the binding energy per nucleon |
| Walsworth et al., PRL 64, 2599 (1990) | H maser | ≤ 3.7×10⁻²⁰ eV (8.9 μHz) |
| Majumder et al., PRL 65, 2931 (1990) | ²⁰¹Hg free precession | ‖ε‖/2πħ < 3.8 μHz, i.e. < 2.0×10⁻²⁷ of the binding energy per nucleon |

**Kaplan–Rajendran's framework** (PRD 105, 055002 (2022)): state-dependent
terms built from retarded expectation values, which the authors argue are
causal and probability-preserving. That causality claim has been questioned
(S. D. H. Hsu, arXiv:2511.15935) and defended (L. Diósi, arXiv:2602.06845).
The experiments bound dimensionless coefficients of the electromagnetic sector.

| Experiment | System | Bound as stated |
|---|---|---|
| Polkovnikov et al., PRL 130, 040202 (2023) | readout of a classical EM field | \|ε_γ\| < 4.7×10⁻¹¹ (90% C.L.) |
| Broz et al., PRL 130, 200201 (2023) | Ramsey interferometry, trapped ion | \|ε̃_γ\| < 5.4×10⁻¹² |
| Melnychuk et al., PRD 112, 012020 (2025) | switched RF circuit with cryogenic amplifier readout (Fermilab SQMS) | electromagnetic coefficient \|ε\| ≲ 1.15×10⁻¹² (90% C.L.) |

Not verified here: the Hz values of the Bollinger and Chupp–Hoare bounds, the
content of the Chupp–Hoare erratum (PRL 66, 120 (1991)), and the exact
normalisation of ε in the 2023–25 papers.

## 2. Born rule: third-order interference

Standard quantum mechanics predicts no interference beyond second order. The
Sorkin parameter κ = ε/δ compares the third-order term with the sum of the magnitudes of the
two-path terms, δ = |I_AB| + |I_AC| + |I_BC| (Sorkin, Mod. Phys. Lett. A 9, 3119 (1994)).

| Experiment | System | Result as stated |
|---|---|---|
| Sinha et al., Science 329, 418 (2010) | photons, triple slit | κ = 0.0064 ± 0.0119 (heralded single photons); 0.0073 ± 0.0018 (laser, power meter) |
| Söllner et al., Found. Phys. 42, 742 (2012) | optical 3-path | \|κ\| < 0.0015 ± 0.0029 |
| Park, Moussa, Laflamme, NJP 14, 113025 (2012) | liquid-state NMR | 10⁻³ ± 10⁻³ (abstract); raw 0.007 ± 0.003, attributed to systematics |
| Jin et al., PRA 95, 012107 (2017) | single NV spin | κ = 0.0017 ± 0.0045 |
| Kauten et al., NJP 19, 033017 (2017) | optical 5-path | classical light κ̃₃ = (0.0 ± 3.1)×10⁻⁵; single photons (0.0 ± 1.6)×10⁻³ — **tightest bound** |
| Cotter et al., Sci. Adv. 3, e1602478 (2017) | molecules, triple slit | \|κ\|² ≤ 10⁻² with a different normalisation (ε / molecules detected) |
| Vogl et al., PRR 3, 013296 (2021) | hBN single-photon emitter | κ = 3.96(523)×10⁻⁴ — tightest single-photon result |
| Conlon et al., NJP 26, 053003 (2024) | coherent states, homodyne | κ = 0.002 ± 0.004 |
| Sadana, Maccone, Sinha, arXiv:2111.02136 | Rigetti Aspen-9 | "compatible with κ₃ = 0"; no numerical bound |

Normalisations and uncertainty conventions differ between papers. In the
figure, panel (c) shows |κ| + 2σ from the estimates as stated, as a rough 95%
upper limit; it is a comparison aid, not a recomputed bound.

Standard quantum mechanics itself predicts a small nonzero term: for Sinha's
slit geometry, Sawant et al. (PRL 113, 120406 (2014)) predict a central-fringe
contribution of order 10⁻⁶, normalised to the all-open central intensity
rather than to the two-path terms; such non-classical paths were observed by
Magaña-Loaiza et al. (Nat. Commun. 7, 13987 (2016)). Nonlinear media give large κ (Namdar et al., PRA 107, 032211
(2023)); that is a loophole, not a violation. Turning a Born-rule violation
into signalling needs a model for composite systems (Joshi, Srikanth, Sinha,
IJQI 14, 1650024 (2016)).

## 3. Quantum non-equilibrium

In de Broglie–Bohm theory the Born rule is an equilibrium; out of equilibrium,
entanglement would allow signalling (Valentini, Phys. Lett. A 156, 5 and 158,
1 (1991); the content of these two papers was checked on secondary pages only).

| Work | Claim type | What is claimed |
|---|---|---|
| Valentini, PRD 82, 063513 (2010) | approximate bound | \|S_hv(k)\| ≲ 10⁻² near k ≈ 0.002 Mpc⁻¹ from the spectral tilt; called illustrative |
| Colin & Valentini, PRD 92, 043520 (2015) | model | can produce a low-ℓ power deficit of roughly the observed size; no fit |
| Vitenti, Peter, Valentini, PRD 100, 043506 (2019) | hint | Planck 2015: a 2–3σ preference for a power deficit at wavelengths above ~2,200 Mpc (k⁻¹ ≈ 350 Mpc); "statistically inconclusive" |
| Underwood & Valentini, PRD 92, 063531 (2015); PRD 101, 043004 (2020) | predictions | anomalous spectra from relic particles; no bound |

No detection has been claimed, and no exclusion limit from spectral-line or
dark-matter searches was found.

## 4. Finite-speed influences in a preferred frame

| Experiment | Lower bound on v as stated | Frame assumption |
|---|---|---|
| Salart et al., Nature 454, 861 (2008) | ≳ 10⁴ c | Earth's speed in the frame < 10⁻³ c |
| Cocciaro, Faetti, Fronzoni, Phys. Lett. A 375, 379 (2011) | ~0.6×10⁴ c | frame speed < 0.1 c |
| Yin et al., PRL 110, 260407 (2013) | ≥ 1.38×10⁴ c | β = 10⁻³ (CMB-like) |
| Cocciaro, Faetti, Fronzoni, PRA 97, 052124 (2018) | ≈ 5×10⁶ c | β ≈ 10⁻³, frame velocity at 18°–162° to Earth's rotation axis; locality, freedom-of-choice and detection loopholes not addressed |
| Santamaria Amato et al., Sci. Rep. 13, 8201 (2023) | more than twice the 16 km bound of Yin et al. (exact value not checked here) | CMB frame; tabletop, minutes-long run; disputed by Cocciaro et al., arXiv:2405.05869 |

Bancal et al., Nature Phys. 8, 867 (2012), showed that finite-v
hidden-influence models that reproduce the quantum predictions for
v-connected measurements permit operational superluminal signalling, in a
four-party configuration. These bounds therefore constrain models that would
signal. If every leg of a relay respects one preferred time ordering, as for
instantaneous pilot-wave influences along a leaf of the foliation, no relay
reaches the sender's timelike past.

## 4a. Prediction of a later quantum random bit (this project)

Not a bound on a mechanism but on the operational question itself. In the
NIST 2015 loophole-free Bell data (1.03 × 10⁹ trials, six runs), a detector
click at trial n does not predict the QRNG setting at trial n + 1, 10 µs
later, at either station: for each station pair the 95 % interval of the
pooled adjusted click-probability difference lies within ±4 × 10⁻⁶, about
1 % of the click probability of ~4.4 × 10⁻⁴ per trial, or roughly 0.2
percentage points in the next-setting probability among trials with a click
(balanced settings). Pre-registered in `docs/nist.md`; because the setting is
in the timelike future of the click, the intervals constrain the net
association including any net forward influence.

## 5. Verdict under the stop rule

* **No route is closed by a theorem.** Each is bounded, none is excluded.
* **Nothing has been detected.** The only positive hint (§3) is called
  inconclusive by its own authors.
* **The remaining gaps are measurable, but not by us.** The live frontiers are
  RF-circuit and trapped-ion experiments on nonlinearity (10⁻¹² and improving), multi-path
  optics on the Born rule (|κ| + 2σ ≈ 6×10⁻⁵ with classical light, about
  1.4×10⁻³ with single photons), and cosmological data on non-equilibrium
  (limited by cosmic variance). We have no demonstrated cloud-processor
  protocol with the sensitivity and control of systematic errors needed to
  improve on the published optical measurements: the only superconducting
  test we found (Sadana, Maccone, Sinha, arXiv:2111.02136) states no
  numerical bound.
* **Even a positive result would not by itself be a message from the
  future.** The tested nonlinear framework is argued to be causal (a claim
  under debate); a preferred-frame signal runs forward in that frame;
  non-equilibrium signalling in pilot-wave theory is instantaneous along its
  preferred foliation.

**Decision.** Under the plan's rule, Route A is *closed for this project*:
its gaps are real, and the experiments that can reach them are dedicated
precision laboratories (plan phase 2), not a cloud processor we can show to be
competitive. We do not run a Sorkin test on a cloud processor.
The useful next actions are to follow those groups' results and, if one of
them reports a nonzero effect, to apply the protocol of `docs/protocol.md` to
the claim.
