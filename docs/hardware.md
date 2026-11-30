# Running on IBM Quantum hardware

This page describes how to collect hardware data so that they are comparable
with the simulations. The first run is recorded in the addendum at the end.

## 1. Account

You need your own IBM Quantum account (the open plan is enough for these
circuit sizes). Store the token locally, once:

```bash
python -c "from qiskit_ibm_runtime import QiskitRuntimeService as S; S.save_account(channel='ibm_quantum_platform', token='YOUR_TOKEN')"
```

The token is written to `~/.qiskit/qiskit-ibm.json`, outside the repository.
Never commit it; `.gitignore` also excludes `.env` and `qiskit-ibm.json`.

## 2. Dry run on a noise model

```bash
python scripts/run_ibm.py --fake --shots 4000
```

This runs exactly the same job locally on the `FakeSherbrooke` noise model
through `SamplerV2`, so the parsing and analysis can be checked without
spending device time. It takes a few seconds.

## 3. Real run

```bash
python scripts/run_ibm.py --backend least_busy --shots 20000
```

Two jobs are submitted (a Sampler job needs one shot count per job):

| Circuits | Purpose |
|---|---|
| 9 × P-CTC grandfather circuit, θ = π/2, φ ∈ [0, π] | compare post-selected statistics with Figure 1 |
| no-signalling circuit, both settings, on a random **adjacent** pair | where control-line crosstalk is largest |
| no-signalling circuit, both settings, at the two ends of a random **5-hop path** | crosstalk control |

For the far pair the Bell pair is made at one end and Bob's half is moved
along the path with explicit SWAP gates, so the transpiler has nothing to
route. The script then checks which physical qubits are actually measured and
stops if they differ from the intended ends: without this check, routing once
moved a nominally distant pair's measurements onto neighbouring qubits. Both
settings of a pair use the same layout, and the shots are split into blocks
(`--blocks`, default 10) submitted in random order, so slow drifts do not
line up with the setting.

The output goes to `results/hardware/<backend>-<UTC timestamp>.json` with the
backend name, both job IDs, the measured physical qubits and the block order,
so the raw data can be retrieved from IBM later.

## 4. What to record alongside the data

- the backend's calibration snapshot at submission time
  (`backend.properties()` / `backend.target`), stored next to the JSON;
- the physical qubits used (from the transpiled circuits' layouts);
- every job submitted, including failed and abandoned ones.
  An unreported job is optional stopping at one remove (paper, §6).

## 5. What a result on the chip can and cannot mean

On one chip, Alice's and Bob's measurements are millimetres and microseconds
apart. Light covers that in picoseconds, so the two events are
timelike-separated and an ordinary physical path between them always exists:
control lines, shared readout feedlines, heating, the electronics. **No outcome
of this test is evidence of faster-than-light or retrocausal signalling.** It
measures whether the device behaves like a pair of isolated qubits. Ruling out
ordinary influence needs spacelike-separated measurements, as in
loophole-free Bell tests, which a cloud processor cannot provide.

## 6. Decision plan, fixed before the first hardware run

Publish the SHA-256 of this file (`shasum -a 256 docs/hardware.md`) together
with the planned shot count before submitting the first job, and do not edit
this section afterwards; amendments go in a dated addendum below it.

**Primary statistics** (reported by `scripts/run_ibm.py`): `z` for the setting
effect on each pair, and `layout_interaction_z` for the difference between
the pairs. Threshold: |z| ≥ 5, two-sided. Shots and blocks are fixed in
advance; a run is never topped up because it came out close to a threshold.

| Outcome | Reading | Next step |
|---|---|---|
| No pair reaches the threshold | Consistent with isolated qubits at this sample size | Report the bound on the setting-dependent shift in Bob's marginal, with its uncertainty |
| Adjacent pair significant, far pair not, interaction significant | Distance-dependent crosstalk, as expected from Murali et al. (ASPLOS 2020) | Report as crosstalk; the control worked |
| Adjacent pair significant, far pair not, interaction **not** significant | Inconclusive: the difference between pairs is not resolved | Repeat with more shots, fixed in advance |
| Both pairs significant with similar size | Device-level effect not explained by nearest-neighbour crosstalk | Run the checks below before any interpretation |
| Effect survives every check below and replicates on a second backend | A genuine device anomaly, comparable to Rybotycki et al. (2025) | Write it up as hardware physics. It is still not a signal from the future |

**Checks for an effect that does not depend on distance** (not automated by
the script; run them as separate, pre-declared jobs):

1. **Shared readout.** Look up which feedline/readout resonator group each
   measured qubit belongs to. Two qubits far apart on the coupling map can
   share a feedline, and multiplexed readout is a known source of correlated
   errors. Repeat with a far pair on different feedlines.
2. **Swap roles.** Exchange Alice and Bob. A real effect of Alice's setting
   on Bob should follow the roles, not the qubits.
3. **Measurement timing.** Add a delay between Alice's and Bob's measurements
   in both orders. An effect that tracks the order or the delay points to
   measurement-induced disturbance or readout electronics.
4. **Calibration drift.** Split the data by block and by time. An effect
   concentrated in some blocks points to drift, not to the setting.
5. **Leakage.** Check for population outside the computational subspace
   (or run leakage-sensitive variants) on the qubits involved.
6. **Second backend.** Repeat on a different processor with the same plan.

**What would be needed before speaking of anything beyond the device:**
spacelike-separated measurements for a no-signalling claim, or, for a claim
about predicting a future bit, a positive result in the commit–trigger–reveal
protocol (`docs/protocol.md`) with a content-free scheduled trigger, isolated
stations, pre-registration and independent replication.

## 7. Reading the no-signalling result

The script reports `z` for each pair and the setting-by-layout interaction
`layout_interaction_z`, the difference between the two pairs' setting effects
divided by its standard error. "Significant on the adjacent pair, not on the
far one" is not by itself evidence of a difference; the interaction is. A
setting effect that depends on the layout points to crosstalk, not physics. A significant `z` on both needs the checks of section 6, starting with the
readout chain: a symmetric readout flip is invisible at a
marginal of exactly 1/2 but not once something else has moved the marginal
(`src/retrosignal/nosignal.py`). Fix the number of shots **before** looking at
the data and do not top up a run because it came out close to a threshold.

## Addendum, 30 November 2026: first run

Plan file as committed in `5719eb2`, SHA-256
`89a79f85686f923104f1091f5cd508388ac6a1596399bbd2b9af55aa3b51a5e1`; run
parameters `--backend least_busy --shots 20000` (default `--blocks 10`).
Sections 1 to 7 above were not changed after the run; only the first
paragraph of this page and this addendum were.

- Backend `ibm_marrakesh` (156-qubit Heron), submitted 10:52 UTC. Two jobs,
  both completed: `dc6lavuq4uuc73abpva0` (P-CTC sweep, qubits 0–2) and
  `dc6lb06q4uuc73abpvbg` (no-signalling, 40 interleaved blocks). No other
  hardware jobs were submitted. Processor time 74 s.
- Measured qubits matched the plan: adjacent pair 27 → 28; far pair
  85 → 102 at the ends of the path 85–84–83–96–103–102.
- Setting effect: adjacent `z = +0.41`, far `z = +1.10`;
  `layout_interaction_z = -0.49`.
- Reading under section 6: first row, "consistent with isolated qubits at
  this sample size". Bound on the setting-dependent shift in Bob's marginal
  (95%): adjacent [−0.008, +0.012], far [−0.004, +0.015].
- Calibration for the qubits used was retrieved after the run for the
  submission time (last calibration update 10:27 UTC) and is stored next to
  the raw data as `*.calibration.json`.

Raw data: `results/hardware/ibm_marrakesh-2026-11-30T105512+0000.json`.
