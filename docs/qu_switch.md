# No-signalling checks on the published quantum-switch data of Qu et al. — pre-registration

**Status: frozen on 4 December 2026.** This file, `scripts/qu_switch.py`,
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
