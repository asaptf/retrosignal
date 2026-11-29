"""Qiskit circuits for the P-CTC and no-signalling experiments.

The numerical modules (``pctc``, ``nosignal``) give exact predictions. The
circuits here are what one would submit to hardware; we run them on Aer,
either noiseless or with the calibrated noise model of a 127-qubit IBM Eagle
snapshot (``FakeSherbrooke``) shipped with ``qiskit-ibm-runtime``.
"""

from __future__ import annotations

from dataclasses import dataclass

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, transpile
from qiskit_aer import AerSimulator


def pctc_circuit(theta: float, phi: float) -> QuantumCircuit:
    """Grandfather-family P-CTC via post-selected teleportation.

    Qubits: ``cr`` (chronology-respecting coin), ``ctc`` (the bit that goes
    back in time) and ``anc`` (its Bell partner). Success = both Bell
    measurement bits read 0.
    """
    cr = QuantumRegister(1, "cr")
    ctc = QuantumRegister(1, "ctc")
    anc = QuantumRegister(1, "anc")
    c_cr = ClassicalRegister(1, "out")
    c_bell = ClassicalRegister(2, "bell")
    qc = QuantumCircuit(cr, ctc, anc, c_cr, c_bell, name=f"pctc_t{theta:.2f}_p{phi:.2f}")
    qc.ry(theta, cr[0])
    qc.h(ctc[0])
    qc.cx(ctc[0], anc[0])
    qc.barrier(label="loop opens")
    qc.crx(phi, cr[0], ctc[0])
    qc.barrier(label="loop closes")
    qc.cx(ctc[0], anc[0])
    qc.h(ctc[0])
    qc.measure(ctc[0], c_bell[0])
    qc.measure(anc[0], c_bell[1])
    qc.measure(cr[0], c_cr[0])
    return qc


def nosignal_circuit(setting: int) -> QuantumCircuit:
    """Bell pair; Alice measures Z (setting 0) or X (setting 1); Bob measures Z."""
    a = QuantumRegister(1, "alice")
    b = QuantumRegister(1, "bob")
    ca = ClassicalRegister(1, "ca")
    cb = ClassicalRegister(1, "cb")
    qc = QuantumCircuit(a, b, ca, cb, name=f"nosignal_a{setting}")
    qc.h(a[0])
    qc.cx(a[0], b[0])
    qc.barrier()
    if setting == 1:
        qc.h(a[0])
    qc.measure(a[0], ca[0])
    qc.measure(b[0], cb[0])
    return qc


def nosignal_chain_circuit(setting: int, hops: int) -> QuantumCircuit:
    """Bell pair whose halves end ``hops`` positions apart on a line.

    The pair is made on positions 0 and 1, then Bob's half is moved along the
    line with nearest-neighbour SWAPs. Mapped onto a shortest path of physical
    qubits (``initial_layout=path``), every two-qubit gate is native, so the
    transpiler has nothing to route and Alice and Bob are measured at the two
    ends of the path. Callers should still verify the measured qubits.
    """
    if hops < 1:
        raise ValueError("hops must be >= 1")
    q = QuantumRegister(hops + 1, "line")
    ca = ClassicalRegister(1, "ca")
    cb = ClassicalRegister(1, "cb")
    qc = QuantumCircuit(q, ca, cb, name=f"nosignal_chain{hops}_a{setting}")
    qc.h(q[0])
    qc.cx(q[0], q[1])
    for k in range(1, hops):
        qc.swap(q[k], q[k + 1])
    qc.barrier()
    if setting == 1:
        qc.h(q[0])
    qc.measure(q[0], ca[0])
    qc.measure(q[hops], cb[0])
    return qc


def simulator(noisy: bool, seed: int) -> AerSimulator:
    if not noisy:
        return AerSimulator(seed_simulator=seed)
    from qiskit_ibm_runtime.fake_provider import FakeSherbrooke

    return AerSimulator.from_backend(FakeSherbrooke(), seed_simulator=seed)


def run(qc: QuantumCircuit, shots: int, noisy: bool, seed: int) -> dict[str, int]:
    sim = simulator(noisy, seed)
    tqc = transpile(qc, sim, optimization_level=1, seed_transpiler=seed)
    return sim.run(tqc, shots=shots).result().get_counts()


@dataclass(frozen=True)
class PCTCCounts:
    shots: int
    successes: int
    ones: int
    """Runs where the Bell bits were 00, and of those, runs with ``out = 1``."""

    @property
    def p_success(self) -> float:
        return self.successes / self.shots

    @property
    def p1(self) -> float:
        return self.ones / self.successes if self.successes else float("nan")


def parse_pctc(counts: dict[str, int]) -> PCTCCounts:
    """Qiskit keys read ``'bell out'`` with bits little-endian per register."""
    shots = sum(counts.values())
    succ = ones = 0
    for key, n in counts.items():
        bell, out = key.split()
        if bell == "00":
            succ += n
            ones += n * int(out)
    return PCTCCounts(shots, succ, ones)


def parse_nosignal(counts: dict[str, int]) -> tuple[int, int]:
    """Return ``(shots, Bob ones)``; keys read ``'cb ca'``."""
    shots = sum(counts.values())
    ones = sum(n for key, n in counts.items() if key.split()[0] == "1")
    return shots, ones
