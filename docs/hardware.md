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

One job is submitted, containing:

| Circuits | Purpose |
|---|---|
| 9 × P-CTC grandfather circuit, θ = π/2, φ ∈ [0, π] | compare post-selected statistics with Figure 1 |
| 2 × no-signalling circuit on an **adjacent** qubit pair | where control-line crosstalk is largest |
| 2 × no-signalling circuit on a pair **5 hops apart** | crosstalk control; the pair is chosen at random |

The two layouts are compiled in random order. The output goes to
`results/hardware/<backend>-<UTC timestamp>.json` with the backend name and
job ID, so the raw data can be retrieved from IBM later.

## 4. What to record alongside the data

- the backend's calibration snapshot at submission time
  (`backend.properties()` / `backend.target`), stored next to the JSON;
- the physical qubits used (from the transpiled circuits' layouts);
- every job submitted, including failed and abandoned ones.
  An unreported job is optional stopping at one remove (paper, §6).

## 5. Reading the no-signalling result

A significant `z` on the adjacent pair and none on the far pair points to
crosstalk, not physics. A significant `z` on both needs a careful look at the
readout chain before anything else: a symmetric readout flip is invisible at a
marginal of exactly 1/2 but not once something else has moved the marginal
(`src/retrosignal/nosignal.py`). Fix the number of shots **before** looking at
the data and do not top up a run because it came out close to a threshold.
