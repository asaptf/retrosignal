# Future-bit test on the NIST 2015 loophole-free Bell data — pre-registration

**Status: frozen on 1 December 2026 (commit `c4dca06`); result appended
below the line and archived with release 0.4.0,
[doi:10.5281/zenodo.24715796](https://doi.org/10.5281/zenodo.24715796).** This file, `scripts/nist_future_bit.py` and
`src/retrosignal/nist.py` are committed and pushed to the public repository
before the test mode is run. Any later change is reported as a deviation next
to the result.

## Question

Can the record of a detector click predict a quantum random bit drawn
**later**? The NIST 2015 Bell test (Shalm et al., PRL 115, 250402 (2015))
provides public, trial-by-trial data from two stations 185 m apart, each with
a quantum random number generator (QRNG) that chooses a measurement setting
for every trial, 100,000 trials per second. For an outcome recorded at trial
*n* and a setting drawn at trial *n + k* (*k* ≥ 1, i.e. at least 10 µs later),
we test whether the two are associated.

## What a result can and cannot mean

* Trials are 10 µs apart and light crosses 185 m in 0.6 µs. A setting at
  trial *n + 1* is therefore in the **timelike future** of the outcome at
  trial *n*, at the same station and at the other one. An association could
  arise from ordinary forward influence (shared electronics, the sync and
  clock distribution, electrical pickup from a detector into an RNG). As in
  `docs/protocol.md`, a positive result would first be read as such a leak,
  not as information from the future.
* A null result bounds, for this apparatus, how well earlier detector clicks
  predict later QRNG settings, whatever the mechanism.
* The same-trial (spacelike) no-signalling checks were already reported by
  NIST (120 tests) and others; we recompute them only as diagnostics. We did
  not find a published lagged or future-setting test of these data; that
  absence is not certain.

## Data and what has been seen

* Processed HDF5 files from the NIST repository, one per run (`--data`).
* Before this freeze we have: read the NIST documentation and supplement;
  reproduced Table S-II of the supplement exactly (all 16 cells) from the
  first 177,358,351 trials of the Classical XOR 3 file with laser slots 4–8
  and settings coded 1 → a/b, 2 → a′/b′; inspected per-slot click totals and
  setting frequencies; compared the counts with Gill's reanalysis table (its
  ++ counts match; its no-click counts do not match the data, consistent with
  the documented error in the "00" column of NIST's spreadsheets — not proven).
* We have **not** computed any association between an outcome and a setting
  at a different trial, nor the naive hit rate below, on real data.

## Definitions

* Outcome "+" at a station: a click in laser slots 4–8 (the 5-pulse window of
  Table S-II).
* Trials: every sync in the file, up to the shortest of the four per-sync
  arrays (in some files, e.g. 02-54, the settings arrays are longer than the
  click arrays). The published Table S-II counts include the syncs NIST
  flagged in `badSyncInfo`, so the primary analysis keeps them too. The
  layout of `badSyncInfo` differs between files and is undocumented; as a
  secondary analysis we drop every 10-s block containing a flagged sync index
  of either station. Raw setting values other than 1 or 2 (none were seen in
  Classical XOR 3) count as the first setting; their number per run is
  reported in the diagnostics.
* For an outcome station X, a setting station Y and lag *k*: the
  Cochran–Mantel–Haenszel (CMH) test of association between X's outcome at
  trial *n* and Y's setting at trial *n + k*, stratified by the current
  settings (a_n, b_n) and by time blocks of 10⁶ trials (10 s). Effect size:
  the Mantel–Haenszel risk difference RD = P(+ | setting′) − P(+ | setting),
  with its null standard error.

## Gate (computed in diagnostics mode, fixed now)

A run is used only if (i) Alice-click/Bob-click coincidences at lag 0 are at
least 20 times those at lags ±1 and ±2 (sync alignment; an off-by-one error
would turn the Bell correlation into a fake lagged signal), and (ii) each
station's outcome depends on its own same-trial setting with |z| > 5 (a
positive control that the pipeline sees real setting dependence).

## Primary test

* Runs: the six runs NIST reported (02-54, 03-43, 19-45, Classical XOR 1–3)
  that pass the gate.
* Lag *k* = 1; four pairs: Alice→Alice, Alice→Bob, Bob→Bob, Bob→Alice
  (outcome station → later setting station).
* For each pair, RD is pooled over runs by inverse-variance weighting; z =
  RD/SE. A pair is a **candidate** if |z| ≥ 5. Otherwise we report "no
  association" with the pooled RD and its 95 % interval as the bound.

## Secondary analyses (reported, not used for the decision)

* Lags 2, 3, 10, 100, 1000 and −1 (a past setting, as a diagnostic: forward
  physical memory, e.g. Pockels-cell charging, can produce it legitimately).
* Per-run results; the five other runs (01-11 with a known RNG bias, the two
  blind runs 17-04 and Blind 2, the two light-cone-shift runs 21-15 and 22-20).
* Outcome windows of 1, 3 and 7 pulses.
* The primary test repeated with flagged blocks excluded.
* A demonstration of the trap the protocol warns about: the naive hit rate
  of "next setting = current outcome bit" against 1/2, per station. With an RNG
  biased toward one setting this can be far from 1/2 with no association.

## Decision and interpretation

* No primary candidate: report the bounds; this closes the question for these
  data at their sensitivity.
* A primary candidate: no claim. Check in order the per-run consistency, the
  lag dependence, same-station versus cross-station, the secondary windows,
  and the RNG and sync documentation for a forward path; report whatever is
  found, including "unexplained".

---

## Result (added after the run, 1 December 2026)

The published table was reproduced again after the freeze with
`scripts/nist_table_s2.py` (`results/nist/table_s2.json`). The frozen
analysis was run once, at commit `c4dca06` with no code changes,
with `python scripts/nist_future_bit.py --mode test`. Output:
`results/nist/future_bit.json`. Deviations from the plan: none.

**Gate.** All six primary runs and all five secondary runs passed. Across
the 11 runs, lag-0 Alice–Bob coincidences were 373–579 times the largest
side-lag count (373–799 across individual comparisons), and the side-lag
counts (15–90 per run) match the accidental rate; the own-setting control
gives |z| = 110–210. The script enforces the gate for the primary runs; the
five secondary runs were included because their files exist, and all of them
also passed it.

**Primary test: no candidate.** 1.03 × 10⁹ trials in six runs.

| Click at trial n → setting at trial n+1 | z | RD = P(+ \| s′) − P(+ \| s) | 95 % interval |
|---|---|---|---|
| Alice → Alice | −0.01 | −1.3 × 10⁻⁸ | [−2.5, +2.5] × 10⁻⁶ |
| Alice → Bob | +1.10 | +1.4 × 10⁻⁶ | [−1.1, +3.9] × 10⁻⁶ |
| Bob → Bob | +0.01 | +1.9 × 10⁻⁸ | [−2.6, +2.6] × 10⁻⁶ |
| Bob → Alice | −0.79 | −1.1 × 10⁻⁶ | [−3.7, +1.6] × 10⁻⁶ |

For each station pair, the 95 % interval for the pooled adjusted
click-probability difference lies within ±4 × 10⁻⁶; at the observed click
rates (4.3–4.6 × 10⁻⁴ per trial) this is about 1 % in relative terms,
equivalent under balanced settings to roughly 0.2 percentage points in the
next-setting probability among trials with a click. These are pairwise,
pooled intervals, not bounds for every run or stratum.

**Secondary analyses.** Across the 308 five-pulse per-run statistics
(11 runs × 7 lags × 4 pairs) the largest |z| was 3.21 (mean 0.09, standard
deviation 0.98); across the 16 pooled checks with the 1-, 3- and 7-pulse
windows or with flagged blocks excluded, the largest |z| was 1.44.

**The naive hit rate.** Guessing the next setting as the current outcome bit
"beats" 1/2 at Alice in every run (z = 1.6 to 4.6) and by z = 167 in run
01-11, whose RNG was known to be biased; with an unbiased Bob it does not.
Alice's QRNG favoured one setting slightly (NIST reported this), and almost
every outcome bit is 0, so the guess "0" matches more than half the time
with no association at all. The stratified association test is unaffected.
This is the trap `docs/protocol.md` is designed against, on real data.

**Reading.** In the NIST 2015 data no association is seen between a
detector click and the quantum random setting drawn 10 µs later, at either
station, at the level of a few parts in 10⁶ in click probability.
Conditioning on current settings and 10-s blocks adjusts for between-block
drift; the intervals constrain the net lag-one association, including any
net contribution from forward influence, for this apparatus. It is not
evidence about retrocausality in general.
