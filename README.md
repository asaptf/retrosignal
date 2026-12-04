# retrosignal

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24687085.svg)](https://doi.org/10.5281/zenodo.24687085)

Simulations and a pre-registered protocol for testing claims of retrocausal signalling.

The question is whether a receiver can record a bit that predicts a bit chosen later, in the receiver's timelike future, by a quantum random number generator. Known physics says no: the no-signalling theorem, relativistic causality and the thermodynamic arrow of records each forbid it independently. This repository takes the question seriously enough to state what would have to be true for the answer to be yes, and provides the tools that would test such a claim: exact models and circuits for two quantum models of closed timelike curves, a no-signalling test that accounts for crosstalk, and a commit, trigger and reveal protocol with a fixed, pre-registered analysis. The headline result is a null one. No retrocausal effect is reported, none is expected from simulation, and the analysis pipeline has been validated against null data, an injected forward leak, matched biases of the two random sources, selectively invalidated attempts and malformed records.

The full write-up is in [paper/paper.md](paper/paper.md).

## Scope

Nothing in this repository sends information to the past, and no simulation can. The "closed timelike curve" circuits reproduce the statistics of the post-selected CTC model by discarding runs after the fact. Before post-selection the data carry no information about later choices. Almost all numbers here come from simulators; the exception is one small, pre-registered hardware run described below. A measurement on a single chip cannot test communication with the past either: its two measurements are millimetres and microseconds apart, so an ordinary physical path between them always exists.

## Key results

**Two CTC models disagree on a simple circuit.** A quantum coin controls a rotation $R_x(\varphi)$ on a qubit that is sent around the loop; at $\varphi = \pi$ this is the grandfather paradox. The construction and its post-selected statistics are known (Lloyd et al. 2011; Devin 2014); what the repository adds is a side-by-side comparison with the Deutsch model and a noisy simulation that can serve as a benchmark. The post-selected model (P-CTC, Lloyd et al. 2011) forces a nominally fair coin to read 0, at the cost of discarding half the runs. The Deutsch model (D-CTC) leaves the coin at 1/2 for every $\varphi$. A three-qubit circuit run on Qiskit Aer reproduces the P-CTC curve: at $\varphi = \pi$ the noiseless simulator gives $P(1) = 0.000$ with success probability 0.500, and the calibrated noise model of a 127-qubit IBM Eagle snapshot gives $P(1) = 0.048$ with success probability 0.476.

![P-CTC and D-CTC predictions for the grandfather family](figures/fig1_pctc_vs_dctc.png)

**A no-signalling test passes, and crosstalk could make it fail.** On a Bell pair, Bob's marginal should not depend on whether Alice measures Z or X. With 100,000 shots per setting the simulators agree ($z = 0.12$ noiseless, $z = -1.02$ with the IBM noise model). The vendor noise model has no correlated crosstalk, though, so it cannot show the artefact that matters on a real chip. With crosstalk injected as amplitude damping of strength $\gamma$ on Bob's qubit when Alice changes basis, an ordinary instrumental effect reaches 5σ after $5\times10^{5}$ runs per setting for $\gamma = 10^{-2}$ and $5\times10^{7}$ for $\gamma = 10^{-3}$.

![No-signalling test with injected crosstalk](figures/fig3_nosignal_crosstalk.png)

**The protocol's analysis behaves as designed.** The receiver commits to a guess with SHA-256, then emits a content-free trigger at a scheduled time; the sender draws the random bit only after the trigger arrives, so the draw is in the timelike future of the commitment in every frame without relying on clocks. Because the trigger is itself a path from receiver to sender, it must carry nothing about the guess. The analysis is a one-sided Fisher exact test of association between guess and bit at a pre-registered $N$ and 5σ threshold, with no interim looks: two random sources biased the same way give more than half hits with no association, which fools a plain hit-rate test but not this one. Every scheduled attempt is scored; invalid ones count as misses, placed in the way least favourable to a discovery, so discarding inconvenient attempts cannot help. A hit-rate excess of $10^{-3}$ needs about $8.5\times10^{6}$ trials for 80% power; an excess of $10^{-9}$ would take about 200 years at 1 GHz for even 50%.

**First hardware run: the curve holds, no signal.** On 30 November 2026 both experiments ran on `ibm_marrakesh`, a 156-qubit IBM Heron processor, with 20,000 shots per circuit; how the result would be read was committed publicly before the jobs were submitted. The P-CTC circuit follows the theoretical curve, with the "fair" coin reading 1 in 1.9% of kept runs at the full paradox (theory: 0). Bob's marginal does not depend on Alice's setting on either an adjacent pair ($z = +0.41$) or a pair five couplings apart ($z = +1.10$), which excludes a setting-dependent shift above roughly 1.5 percentage points. Raw data and a calibration snapshot are in [`results/hardware/`](results/hardware/).

![Hardware run on ibm_marrakesh](figures/fig6_hardware.png)

**Peeking at the data inflates false positives.** On pure noise, checking significance at 100 interim points and stopping at the first crossing turns a nominal 5% test into a 31% one, and a nominal 3σ test into one that fires about 13.6 times too often. This is why $N$ is fixed in advance.

**How wide is the gap?** For the one route that current experiments can reach, a breakdown of no-signalling inside quantum theory, [docs/bounds.md](docs/bounds.md) collects the experimental bounds on nonlinear quantum mechanics, third-order interference (the Born rule), quantum non-equilibrium and finite-speed influences, each checked against its source. Nothing has been detected; the remaining gaps are open only to dedicated precision experiments, so under the project's stop rule this route is closed for us.

![Experimental bounds](figures/fig7_bounds.png)

The one positive hint on that map, a large-scale power deficit in Planck data that has been linked to quantum non-equilibrium, is re-examined in [docs/phase3.md](docs/phase3.md): it reproduces in Planck 2018 temperature at a level similar to Planck 2015, weakens when polarisation is added, and cannot be tested further with Planck; a forecast for LiteBIRD is recorded there.

**No sign that a click predicts the next quantum random bit.** On the public data of the NIST 2015 loophole-free Bell test (1.03 × 10⁹ trials), no association is seen between a detector click and the quantum random setting drawn 10 µs later at either station (about ±1 % of the click probability, roughly ±0.2 percentage points in the next-setting probability among clicks), pre-registered in [docs/nist.md](docs/nist.md). Before registration, all 16 cells of the experiment's published outcome table were reproduced from the processed data, and a naive hit-rate test on the same data shows the false "prediction" a biased generator produces (up to 167σ).

**The published quantum-switch data: Bob's side passes, the other direction is flagged, the violation stands.** In the public tables of Qu et al.'s violation of the VBC causal inequality, Bob's statistics show no dependence on the other parties' settings. Three of eight joint switch-outcome distributions differ between Bob's two settings by more than the published uncertainties allow, mostly in rare outcomes and by a total-variation distance typical of counting noise; the tables do not identify a cause. The nearest tables that satisfy no-signalling still violate the inequality (≥ 1.784 > 7/4). Pre-registered in [docs/qu_switch.md](docs/qu_switch.md).

## Related work

Each part has a close precedent, discussed in the paper. Rybotycki et al. ([arXiv:2409.11348](https://arxiv.org/abs/2409.11348)) report significant no-signalling violations on IBM devices, which is why crosstalk is treated here as the main systematic. Huang et al. ([arXiv:2501.16335](https://arxiv.org/abs/2501.16335)) run post-selected CTC protocols on cloud hardware for a different purpose. The Transparent Psi Project ([Kekecs et al. 2023](https://doi.org/10.1098/rsos.191375)) is the closest pre-registered precedent for the protocol, which differs by fixing the causal order with a physical trigger and by testing association rather than hit rate.

## Quick start

Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[qiskit,figures,dev]"
pytest
python scripts/make_figures.py
```

The last command regenerates every figure in `figures/` and every number in `results/results.json`. All seeds are fixed, so the output is identical from run to run. The exact models need only NumPy and SciPy; the `qiskit` extra is required for the circuits and the noise model.

## Repository layout

```
src/retrosignal/
    linalg.py     small linear-algebra helpers (states, partial traces)
    pctc.py       post-selected CTC model and the grandfather family
    dctc.py       Deutsch CTC model, maximum-entropy fixed point
    nosignal.py   Bell-pair no-signalling test with a crosstalk model
    protocol.py   commit / trigger / reveal protocol, analysis, power
    switch.py     quantum switch, an illustration of indefinite causal order
    nist.py       NIST 2015 Bell data: loader, Table S-II, lagged association test
    circuits.py   Qiskit circuits and Aer runners
scripts/
    make_figures.py   regenerates figures and results
    check_results.py  compares a fresh results.json with the committed one (CI)
    run_ibm.py        submits both experiments to IBM hardware or a local noise model
    plot_hardware.py  draws figures/fig6_hardware.png from a saved hardware run
    plot_bounds.py    draws figures/fig7_bounds.png, the map of experimental bounds
figures/          the five figures used in the paper
results/          results.json (simulations) and hardware/ (raw hardware runs)
paper/            paper.md
docs/protocol.md  the protocol and a pre-registration template
docs/hardware.md  how to run the circuits on IBM hardware
docs/bounds.md    experimental bounds on route A, with sources
tests/            unit tests
```

## Running on IBM hardware

The circuits in `circuits.py` are the ones that would be submitted to a device. See [docs/hardware.md](docs/hardware.md) for account setup, qubit selection and what to record. `python scripts/run_ibm.py --fake` runs the same job locally on a noise model first. A hardware run is expected to give a null result; the point of doing it is to measure real crosstalk, which the simulators cannot.

## Paper

[paper/paper.md](paper/paper.md) contains the background, the survey of where a loophole could live, methods, results, limitations and references.

## How to cite

See [CITATION.cff](CITATION.cff).

## License

MIT.
