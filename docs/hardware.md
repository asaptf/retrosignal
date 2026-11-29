# Running on IBM Quantum hardware

No hardware data are reported in this repository yet. This page describes how
to collect them so that they are comparable with the simulations.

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

## 5. Reading the no-signalling result

The script reports `z` for each pair and the setting-by-layout interaction
`layout_interaction_z`, the difference between the two pairs' setting effects
divided by its standard error. "Significant on the adjacent pair, not on the
far one" is not by itself evidence of a difference; the interaction is. A
setting effect that depends on the layout points to crosstalk, not physics. A significant `z` on both needs a careful look at the
readout chain before anything else: a symmetric readout flip is invisible at a
marginal of exactly 1/2 but not once something else has moved the marginal
(`src/retrosignal/nosignal.py`). Fix the number of shots **before** looking at
the data and do not top up a run because it came out close to a threshold.
