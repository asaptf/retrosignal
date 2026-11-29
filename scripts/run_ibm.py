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


def far_pair(backend, rng: random.Random) -> list[int]:
    """A random pair of physical qubits ``FAR_HOPS`` apart on the coupling map.

    Far enough that direct control-line crosstalk is negligible, close enough
    that the SWAP chain stays short: a cross-chip chain adds more gate error
    than it removes crosstalk, and makes local noisy simulation intractable.
    """
    dist = backend.coupling_map.distance_matrix
    n = backend.num_qubits
    candidates = [(i, j) for i in range(n) for j in range(i + 1, n) if dist[i][j] == FAR_HOPS]
    i, j = rng.choice(candidates)
    return [i, j]


def bits(pub, name: str) -> list[str]:
    return getattr(pub.data, name).get_bitstrings()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="least_busy")
    ap.add_argument("--fake", action="store_true")
    ap.add_argument("--shots", type=int, default=20_000)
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
    # "adjacent": the transpiler places the Bell pair on coupled qubits, where
    # crosstalk is largest. "far": a distant pair joined by SWAPs, as a control.
    # The two layouts are compiled in random order.
    ns_isa = {}
    for layout_name in rng.sample(["adjacent", "far"], 2):
        layout = None if layout_name == "adjacent" else far_pair(backend, rng)
        for a in (0, 1):
            ns_isa[(layout_name, a)] = transpile(
                circuits.nosignal_circuit(a),
                backend,
                optimization_level=1,
                initial_layout=layout,
                seed_transpiler=args.seed,
            )

    sampler = SamplerV2(mode=backend)
    keys = list(ns_isa)
    job = sampler.run(pctc_isa + [ns_isa[k] for k in keys], shots=args.shots)
    res = job.result()

    out = {
        "backend": backend.name,
        "job_id": job.job_id() if hasattr(job, "job_id") else None,
        "utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "shots": args.shots,
        "pctc": [],
        "nosignal": {},
    }
    for phi, pub in zip(phis, res[: len(phis)], strict=True):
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
    for key, pub in zip(keys, res[len(phis) :], strict=True):
        cb = bits(pub, "cb")
        out["nosignal"].setdefault(key[0], {})[f"setting{key[1]}"] = {
            "shots": len(cb),
            "ones": sum(int(x) for x in cb),
        }
    for d in out["nosignal"].values():
        c = nosignal.Counts(
            d["setting0"]["shots"],
            d["setting0"]["ones"],
            d["setting1"]["shots"],
            d["setting1"]["ones"],
        )
        d["z"] = nosignal.signalling_z(c)

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{backend.name}-{out['utc'].replace(':', '')}.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print("wrote", path)
    for layout_name, d in out["nosignal"].items():
        print(f"no-signalling, {layout_name} pair: z = {d['z']:+.2f}")


if __name__ == "__main__":
    main()
