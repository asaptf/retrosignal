"""Post-selected closed timelike curves (P-CTCs).

Model (Lloyd et al., PRL 106, 040403, 2011): a chronology-respecting (CR)
system interacts through a unitary ``U`` with a system that travels back in
time. The loop is realised by a Bell pair between the CTC system ``B`` and an
ancilla ``A``; after ``U`` acts on CR (x) B, the pair (B, A) is projected back
onto the Bell state. The (unnormalised) map on CR is

    rho  ->  C rho C^dagger,      C = Tr_B[U] / d_B,

and the projection succeeds with probability ``p = Tr[C rho C^dagger]``.
Histories that would be inconsistent carry zero amplitude: for a qubit that
negates itself (``U = X`` on B) one gets ``Tr X = 0`` and ``p = 0``.

Throughout, the CR system is the first tensor factor and B the second.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .linalg import KET0, controlled, density, rx, ry, trace_out_second


def effective_operator(u: np.ndarray, d_ctc: int = 2) -> np.ndarray:
    """C = Tr_CTC[U] / d_CTC, the Kraus operator P-CTC induces on CR."""
    d_cr = u.shape[0] // d_ctc
    return trace_out_second(u, (d_cr, d_ctc)) / d_ctc


@dataclass(frozen=True)
class PCTCResult:
    rho_out: np.ndarray | None
    """Normalised CR output state, or ``None`` when ``p_success == 0``."""
    p_success: float
    """Probability that the Bell-state post-selection succeeds."""


def apply(u: np.ndarray, rho: np.ndarray, d_ctc: int = 2) -> PCTCResult:
    """Run the P-CTC map on CR state ``rho``."""
    c = effective_operator(u, d_ctc)
    unnorm = c @ rho @ c.conj().T
    p = float(np.real(np.trace(unnorm)))
    if p < 1e-15:
        return PCTCResult(None, 0.0)
    return PCTCResult(unnorm / p, p)


def grandfather_unitary(phi: float) -> np.ndarray:
    """Controlled-Rx(phi) from the CR qubit (control) to the CTC qubit.

    ``phi = pi`` is the full "grandfather" circuit: if the CR bit is 1, the bit
    sent back in time is flipped, which would contradict itself. Intermediate
    ``phi`` interpolates between a harmless loop (``phi = 0``) and the paradox.
    """
    return controlled(rx(phi))


def coin_state(theta: float) -> np.ndarray:
    """CR input Ry(theta)|0>; ``theta = pi/2`` is a fair quantum coin."""
    return density(ry(theta) @ KET0)


def grandfather_p1(theta: float, phi: float) -> tuple[float, float]:
    """Closed form for the grandfather family.

    Returns ``(P(CR = 1 | success), p_success)``. With
    ``C = |0><0| + cos(phi/2) |1><1|`` and input amplitudes
    ``(cos(theta/2), sin(theta/2))``:

        p_success = cos^2(theta/2) + cos^2(phi/2) sin^2(theta/2)
        P(1)      = cos^2(phi/2) sin^2(theta/2) / p_success
    """
    c0 = np.cos(theta / 2) ** 2
    s0 = np.sin(theta / 2) ** 2
    k = np.cos(phi / 2) ** 2
    p = c0 + k * s0
    return (float(k * s0 / p) if p > 0 else float("nan"), float(p))
