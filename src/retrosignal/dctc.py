"""Deutsch closed timelike curves (D-CTCs).

Model (Deutsch, Phys. Rev. D 44, 3197, 1991): the CTC system state ``tau``
must be a fixed point of

    tau = Tr_CR[ U (rho (x) tau) U^dagger ],

and the CR output is ``Tr_CTC[ U (rho (x) tau) U^dagger ]``. Fixed points
always exist but need not be unique. We take the Cesaro (time-averaged)
limit of the iteration started from the maximally mixed state. This is *not*
in general the maximum-entropy fixed point Deutsch proposed, but whenever the
loop channel is unital (as for every controlled unitary, including the
grandfather family used here) the maximally mixed state is itself a fixed
point, the iteration never leaves it, and the two prescriptions coincide.

Unlike P-CTCs, D-CTCs never post-select, so they assign probability one to
every run. The two models make different predictions for the same circuit,
which is the point of ``figures/fig1_pctc_vs_dctc``.
"""

from __future__ import annotations

import numpy as np

from .linalg import trace_out_first, trace_out_second


def _loop_channel(u: np.ndarray, rho: np.ndarray, tau: np.ndarray) -> np.ndarray:
    joint = u @ np.kron(rho, tau) @ u.conj().T
    return trace_out_first(joint, (rho.shape[0], tau.shape[0]))


def fixed_point(
    u: np.ndarray,
    rho: np.ndarray,
    d_ctc: int = 2,
    iterations: int = 4000,
) -> np.ndarray:
    """Cesaro-averaged fixed point of the D-CTC consistency map."""
    tau = np.eye(d_ctc, dtype=complex) / d_ctc
    acc = np.zeros_like(tau)
    for _ in range(iterations):
        acc += tau
        tau = _loop_channel(u, rho, tau)
    tau_star = acc / iterations
    return (tau_star + tau_star.conj().T) / 2


def apply(u: np.ndarray, rho: np.ndarray, d_ctc: int = 2) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(rho_out, tau)`` for CR input ``rho``."""
    tau = fixed_point(u, rho, d_ctc)
    joint = u @ np.kron(rho, tau) @ u.conj().T
    return trace_out_second(joint, (rho.shape[0], d_ctc)), tau


def consistency_residual(u: np.ndarray, rho: np.ndarray, tau: np.ndarray) -> float:
    """Frobenius norm of ``loop(tau) - tau``; ~0 for a valid solution."""
    return float(np.linalg.norm(_loop_channel(u, rho, tau) - tau))
