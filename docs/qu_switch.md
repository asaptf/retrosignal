# No-signalling checks on the published quantum-switch data of Qu et al. — pre-registration

**Status: frozen on 4 December 2026 (commit `8570a5a`); result appended
below the line and archived with release 0.5.0,
[doi:10.5281/zenodo.24818206](https://doi.org/10.5281/zenodo.24818206).** This file, `scripts/qu_switch.py`,
`src/retrosignal/qu_switch.py` and `tests/test_qu_switch.py` are committed and
pushed to the public repository before the checks are run on the published
tables. Any later change is reported as a deviation next to the result.

## Question

Qu et al. (Science Advances 12(32), 2026; arXiv:2508.04643) report a violation
of the Bell-like causal inequality of van der Lugt, Barrett and Chiribella
(VBC) in a photonic quantum switch. The inequality bounds a sum of three
probabilities by 7/4 under assumptions that include relativistic causality:
Bob, who measures a system entangled with the switch's control, is causally
separated from the switch parties Alice 1, Alice 2 and Charlie. Under that
assumption the published statistics must not signal between Bob and the rest.
We ask whether they do, at the resolution of the public data.

## What a result can and cannot mean

* The checks are consistency checks of an assumption of the inequality, not a
  test of retrocausality. A violation would most likely point to drift between
  the separately recorded settings, selection or normalisation effects in the
  post-processing, or a physical channel between Bob and the switch. Any of
  these would weaken the causal reading of the 7/4 violation; none would be
  evidence of signalling from the future.
* Passing the checks shows that the tables are consistent with no-signalling
  at their statistical resolution. It does not show that the experiment closed
  the locality loophole; that depends on the space-time layout, which the
  tables do not record.
* Only aggregated probabilities are public. Event counts are inferred (below);
  time-resolved drift inside one setting cannot be seen.

## Data and what has been seen

* Dryad doi:10.5061/dryad.8kprr4z24 (CC0), archive
  `doi_10_5061_dryad_8kprr4z24__v20260617.zip`, SHA-256
  `9a43f4f40c2ed30ec807500615654d1b420896b4b808ce42b2c44b9788d68c71`.
  The 16 CSV files and the dataset README are copied unchanged to
  `data/qu_switch/`.
* Each file `Fig4_input_setting{x1 x2 y z}_vs_probability.csv` lists the 16
  outcomes `a1 a2 b c` with probability and a photon-counting standard
  deviation (SD).
* Before this freeze we have: recomputed the three VBC terms from the tables
  (0.4846 + 0.4895 + 0.8348 = 1.8090, as an index check); checked that each
  table sums to 1 within rounding (0.99993–1.00009); and checked on three
  cells of setting 0000 that SD matches the binomial form
  sqrt(p(1 − p)/N) with N ≈ 6400. We have **not** computed any marginal or
  any comparison between settings.

## Definitions

* Counts: for each setting, N is the median of p(1 − p)/SD² over cells with
  0.02 < p < 0.98; probabilities are renormalised to sum to 1 and multiplied
  by N, then rounded.
* **T1** (Alices and Charlie → Bob), one test per y ∈ {0, 1}: Bob's outcome
  distribution P(b | x1, x2, y, z) compared across the 8 settings
  (x1, x2, z). Pearson χ² homogeneity test, 7 degrees of freedom.
* **T2** (Bob → Alices and Charlie), one test per (x1, x2, z), 8 tests: the
  joint distribution of (a1, a2, c) compared between y = 0 and y = 1. Pearson
  χ² homogeneity test, 7 degrees of freedom.
* Not tested: dependences among Alice 1, Alice 2 and Charlie. In the switch
  their order is indefinite by design and dependence there is allowed.
* Effect size for each test: the largest absolute difference between a
  setting's probability and the pooled one, and the same in units of its
  binomial standard error.

## Decision rule

* Ten primary tests, Bonferroni at family-wise α = 0.05: a test is
  **flagged** if p < 0.005, and **strong** if p < 2.9 × 10⁻⁷ (5 σ).
* No flagged test: report "consistent with no-signalling" with the largest
  differences as the resolution.
* A flagged test: no claim. Report which constraint, which settings and the
  size of the effect; check whether it survives halving N (below); compare
  the size with the margin of the VBC violation (1.8090 − 1.75 = 0.059).

## Secondary analyses (reported, not used for the decision)

* The same tests with N halved and doubled, as sensitivity to the inferred
  counts (an overdispersed source would make the binomial SD too small).
* Fisher's combination of the two T1 p-values and of the eight T2 p-values
  (each family uses disjoint data).
* The inferred N per setting and the table sums.

## Validation

`tests/test_qu_switch.py` draws tables of the published size from a
hidden-variable model that satisfies no-signalling: the p-values are close to
uniform and fewer than 2 % fall below 0.005. With Bob's marginal shifted by
±0.025 depending on x1, T1 gives p < 10⁻⁶ while T2 stays unflagged. The same
file checks that the loader reproduces the three VBC terms above.

---

## Result (added after the run, 4 December 2026)

The frozen analysis was run once, at commit `8570a5a` with no code changes,
with `python scripts/qu_switch.py`. Output: `results/qu_switch/no_signalling.json`.
Deviations from the plan: none. The inferred number of events per setting is
6159–6611, and the published SDs match the binomial form at that N within
0.2 % in every usable cell.

**T1 (switch settings → Bob): consistent.** p = 0.51 (y = 0) and 0.19
(y = 1); Bob's outcome probability varies across the eight switch settings by
at most 0.016 from the pooled value, within counting noise.

**T2 (Bob's setting → switch outcomes): three of eight tests flagged, none at
5 σ.**

| x1 x2 z | χ² (7 dof) | p |
|---|---|---|
| 000 | 34.9 | 1.2 × 10⁻⁵ |
| 001 | 17.2 | 0.016 |
| 010 | 10.3 | 0.17 |
| 011 | 14.6 | 0.042 |
| 100 | 30.9 | 6.5 × 10⁻⁵ |
| 101 | 18.5 | 0.0098 |
| 110 | 18.2 | 0.011 |
| 111 | 33.8 | 1.9 × 10⁻⁵ |

The excess is spread over the whole family (total χ² = 178 for 56 degrees of
freedom; Fisher combination p = 3 × 10⁻¹⁴), not concentrated in one setting.
As the plan requires, we checked it against the inferred counts: with N
halved no test is flagged (smallest p = 0.017); with N doubled nearly all are.
With N halved the family as a whole is still in excess (total χ² = 88.5 for
56 degrees of freedom, p = 0.0037), so the y = 0 and y = 1 tables differ by
more than the published photon-counting SDs imply, by a variance factor of
more than two. Halving N tests an assumed inflation; it does not estimate
one. The flags do not, on their own, identify a cause.

**Post hoc (not pre-registered; `scripts/qu_switch_posthoc.py`,
`results/qu_switch/posthoc.json`).**

* The excess lives in the rare outcomes. For the 36 outcome cells with
  pooled probability below 2 % (the outcomes the ideal switch suppresses),
  the y = 1 versus y = 0 differences have a standard deviation of 2.0 in
  units of their binomial standard error; for the 28 main cells it is 1.2.
* No single party's marginal follows Bob's setting: across the 24
  comparisons of P(a1), P(a2) and P(c) between y = 0 and y = 1, the largest
  |z| is 2.6.
* In total-variation distance, the tables are 0.0127 from the nearest
  no-signalling set (linear program, one distance for all 16 settings).
  Tables resampled at the same N from that nearest no-signalling table give
  0.0115 (median) and 0.0155 (95th percentile): the distance is the size of
  counting noise.
* The distance is the largest total variation over the 16 settings, to
  tables that satisfy both families of constraints (T1 and T2). Among all
  such tables at that distance, the lowest VBC value is 1.784, still above
  7/4. The resampling comparison uses 50 draws from one nearest table; it
  is descriptive, not a confidence radius for a systematic error, and larger
  setting-dependent biases are not constrained by it. The binomial standard error of the published
  value 1.809 is 0.0024, so the margin of 0.059 is 24 standard errors, and 12
  if every uncertainty is doubled.

**Reading.** Bob's statistics show no dependence on the switch settings. At
the inferred counts, three of the eight joint switch-outcome distributions
differ significantly between Bob's settings, so, as the plan requires, we
make no claim of consistency with no-signalling. The difference is larger
in rare outcomes, without a shift in any one party's marginal, and its
total-variation size is typical of counting noise. That pattern is what one expects from variation between
separately recorded settings (for example in background or accidental
coincidences), which the published SDs leave out; the tables cannot tell
this apart from other causes. It does not affect the reported violation:
every minimum-distance correction that enforces the Bob–rest constraints
leaves the VBC value at 1.784 or above. The practical point is that the
published SDs understate the setting-to-setting variability, most of all for
rare outcomes, so tests built on them should not take them at face value.
