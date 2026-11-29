"""Run the P-CTC and no-signalling circuits on IBM Quantum hardware.

    # one-time: store your own token (never commit it)
    python -c "from qiskit_ibm_runtime import QiskitRuntimeService as S; \
               S.save_account(channel='ibm_quantum_platform', token='...')"

    python scripts/run_ibm.py --backend least_busy --shots 20000
    python scripts/run_ibm.py --fake            # local dry run on a noise model

Results go to ``results/hardware/<backend>-<UTC timestamp>.json``. The
analysis is identical to the simulated one in ``scripts/make_figures.py``.
"""

from __future__ import annotations

import argparse
import json
import random
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from qiskit import transpile
from qiskit_ibm_runtime import SamplerV2

from retrosignal import circuits, nosignal, pctc

OUT = Path(__file__).resolve().parents[1] / "results" / "hardware"


def get_backend(args):
    if args.fake:
        from qiskit_ibm_runtime.fake_provider import FakeSherbrooke

        return FakeSherbrooke()
    from qiskit_ibm_runtime import QiskitRuntimeService

    service = QiskitRuntimeService()
    if args.backend == "least_busy":
        return service.least_busy(operational=True, simulator=False)
    return service.backend(args.backend)


FAR_HOPS = 5


def far_path(backend, rng: random.Random) -> list[int]:
    """A random shortest path of physical qubits whose ends are ``FAR_HOPS`` apart.

    Far enough that direct control-line crosstalk between the ends is
    negligible, short enough that the SWAP chain adds little error and the
    local noisy dry run stays tractable.
    """
    cmap = backend.coupling_map
    dist = cmap.distance_matrix
    n = backend.num_qubits
    candidates = [(i, j) for i in range(n) for j in range(i + 1, n) if dist[i][j] == FAR_HOPS]
    i, j = rng.choice(candidates)
    return list(cmap.shortest_undirected_path(i, j))


def measured_qubits(qc) -> dict[str, int]:
    """Physical qubit read into each classical bit, after routing."""
    found = {}
    for inst in qc.data:
        if inst.operation.name == "measure":
            loc = qc.find_bit(inst.clbits[0])
            reg, idx = loc.registers[0]
            found[f"{reg.name}[{idx}]"] = qc.find_bit(inst.qubits[0]).index
    return found


def bits(pub, name: str) -> list[str]:
    return getattr(pub.data, name).get_bitstrings()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="least_busy")
    ap.add_argument("--fake", action="store_true")
    ap.add_argument("--shots", type=int, default=20_000)
    ap.add_argument("--blocks", type=int, default=10, help="interleaved blocks per circuit")
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()

    backend = get_backend(args)
    rng = random.Random(args.seed)
    theta = np.pi / 2
    phis = np.linspace(0, np.pi, 9)

    pctc_isa = [
        transpile(
            circuits.pctc_circuit(theta, p),
            backend,
            optimization_level=1,
            seed_transpiler=args.seed,
        )
        for p in phis
    ]
    # Both settings of a layout share one explicit initial layout, so setting is
    # not confounded with placement. "adjacent": a random coupled pair, where
    # control-line crosstalk is largest. "far": the ends of a random shortest
    # path FAR_HOPS long, reached by an explicit SWAP chain. The measured
    # physical qubits are checked after transpilation, because routing could
    # otherwise silently move both ends next to each other.
    # Shots are split into blocks submitted in random order (interleaving).
    layouts = {
        "adjacent": list(rng.choice(sorted(backend.coupling_map.get_edges()))),
        "far": far_path(backend, rng),
    }
    ns_isa = {}
    for name, path in layouts.items():
        for a in (0, 1):
            tqc = transpile(
                circuits.nosignal_chain_circuit(a, len(path) - 1),
                backend,
                optimization_level=1,
                initial_layout=path,
                seed_transpiler=args.seed,
            )
            got = measured_qubits(tqc)
            want = {"ca[0]": path[0], "cb[0]": path[-1]}
            if got != want:
                raise RuntimeError(f"{name}/a{a}: measured {got}, expected {want}")
            ns_isa[(name, a)] = tqc
    blocks = [k for k in ns_isa for _ in range(args.blocks)]
    rng.shuffle(blocks)
    block_shots = args.shots // args.blocks

    sampler = SamplerV2(mode=backend)
    # Sampler jobs need one shot count per job, hence two jobs.
    job_pctc = sampler.run(pctc_isa, shots=args.shots)
    job_ns = sampler.run([ns_isa[k] for k in blocks], shots=block_shots)
    res_pctc, res_ns = job_pctc.result(), job_ns.result()

    out = {
        "backend": backend.name,
        "job_ids": [j.job_id() if hasattr(j, "job_id") else None for j in (job_pctc, job_ns)],
        "utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "shots": args.shots,
        "pctc_measured_qubits": [measured_qubits(c) for c in pctc_isa],
        "pctc": [],
        "nosignal": {},
        "block_order": [f"{k[0]}/a{k[1]}" for k in blocks],
    }
    for phi, pub in zip(phis, res_pctc, strict=True):
        succ = ones = 0
        for o, b in zip(bits(pub, "out"), bits(pub, "bell"), strict=True):
            if b == "00":
                succ += 1
                ones += int(o)
        p1_th, ps_th = pctc.grandfather_p1(theta, float(phi))
        out["pctc"].append(
            {
                "phi": float(phi),
                "p_success": succ / args.shots,
                "p1": ones / succ if succ else None,
                "p1_theory": p1_th,
                "p_success_theory": ps_th,
            }
        )
    for name in layouts:
        out["nosignal"][name] = {
            "initial_layout": layouts[name],
            **{
                f"setting{a}": {
                    "measured_qubits": measured_qubits(ns_isa[(name, a)]),
                    "shots": 0,
                    "ones": 0,
                }
                for a in (0, 1)
            },
        }
    for key, pub in zip(blocks, res_ns, strict=True):
        cb = bits(pub, "cb")
        d = out["nosignal"][key[0]][f"setting{key[1]}"]
        d["shots"] += len(cb)
        d["ones"] += sum(int(x) for x in cb)
    deltas = {}
    for name, d in out["nosignal"].items():
        c = nosignal.Counts(
            d["setting0"]["shots"],
            d["setting0"]["ones"],
            d["setting1"]["shots"],
            d["setting1"]["ones"],
        )
        d["z"] = nosignal.signalling_z(c)
        p0, p1 = c.k0 / c.n0, c.k1 / c.n1
        deltas[name] = (p1 - p0, p0 * (1 - p0) / c.n0 + p1 * (1 - p1) / c.n1)
    (da, va), (df, vf) = deltas["adjacent"], deltas["far"]
    out["layout_interaction_z"] = (da - df) / np.sqrt(va + vf)

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{backend.name}-{out['utc'].replace(':', '')}.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print("wrote", path)
    for layout_name, d in out["nosignal"].items():
        print(f"no-signalling, {layout_name} pair: z = {d['z']:+.2f}")
    print(f"setting x layout interaction: z = {out['layout_interaction_z']:+.2f}")


if __name__ == "__main__":
    main()
